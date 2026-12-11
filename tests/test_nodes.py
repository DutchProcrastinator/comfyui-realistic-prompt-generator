import importlib.util
import os
import sys
import types
import unittest


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_init_module():
    init_path = os.path.join(REPO_ROOT, "__init__.py")
    spec = importlib.util.spec_from_file_location("rpg_init_test", init_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _FakeTensor:
    """Minimal tensor stub supporting shape, movedim, and 4D slicing."""

    def __init__(self, shape):
        self.shape = tuple(shape)

    def movedim(self, src, dst):
        dims = list(self.shape)
        val = dims.pop(src)
        if dst < 0:
            dst = len(dims) + 1 + dst
        dims.insert(dst, val)
        return _FakeTensor(dims)

    def __getitem__(self, key):
        return self


class _FakeClip:
    def __init__(self):
        self.last_tokenize = None

    def tokenize(self, text, **kwargs):
        self.last_tokenize = (text, kwargs)
        return {"text": text, "kwargs": kwargs}

    def encode_from_tokens_scheduled(self, tokens):
        return [["cond", {"tokens": tokens}]]


class _FakeVae:
    def __init__(self):
        self.encoded_shapes = []

    def encode(self, pixels):
        self.encoded_shapes.append(pixels.shape)
        return f"latent_{len(self.encoded_shapes)}"


class TestPackageAndMappings(unittest.TestCase):
    def test_init_exports(self):
        mod = _load_init_module()
        self.assertFalse(hasattr(mod, "WEB_DIRECTORY"))
        expected = {
            "RealisticPromptMaster",
            "RealisticPromptSubjectFemale",
            "RealisticPromptSubjectMale",
            "RealisticPromptReferenceEncode",
        }
        self.assertEqual(set(mod.NODE_CLASS_MAPPINGS.keys()), expected)
        self.assertEqual(set(mod.NODE_DISPLAY_NAME_MAPPINGS.keys()), expected)


class TestSubjectNodes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load_init_module()
        cls.Female = cls.mod.NODE_CLASS_MAPPINGS["RealisticPromptSubjectFemale"]
        cls.Male = cls.mod.NODE_CLASS_MAPPINGS["RealisticPromptSubjectMale"]

    def _minimal_kwargs(self, cls, **overrides):
        it = cls.INPUT_TYPES()
        kwargs = {}
        for name, spec in it.get("required", {}).items():
            default = spec[1].get("default") if len(spec) > 1 and isinstance(spec[1], dict) else None
            if default is None and isinstance(spec[0], list) and spec[0]:
                default = spec[0][0]
            kwargs[name] = default
        kwargs.update(overrides)
        return kwargs

    def test_female_flux_none_has_no_filler(self):
        node = self.Female()
        kwargs = self._minimal_kwargs(
            self.Female,
            seed=42,
            prompt_style="flux",
            age="25",
            ethnicity="Japanese",
            body_type="curvy",
        )
        (out,) = node.generate_subject(**kwargs)
        self.assertIn("25-year-old", out)
        self.assertIn("Japanese", out)
        self.assertNotIn("None", out)

    def test_female_random_is_seed_deterministic(self):
        node = self.Female()
        kwargs = self._minimal_kwargs(
            self.Female,
            seed=12345,
            prompt_style="flux",
            hair_color="Random",
            clothing="Random",
        )
        (out1,) = node.generate_subject(**kwargs)
        (out2,) = node.generate_subject(**kwargs)
        self.assertEqual(out1, out2)

    def test_male_pony_format(self):
        node = self.Male()
        kwargs = self._minimal_kwargs(
            self.Male,
            seed=7,
            prompt_style="pony",
            age="30",
            body_type="muscular",
        )
        (out,) = node.generate_subject(**kwargs)
        self.assertIn("1boy", out)
        self.assertIn("30 years old", out)


class TestMasterNode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load_init_module()
        cls.Master = cls.mod.NODE_CLASS_MAPPINGS["RealisticPromptMaster"]

    def _minimal_kwargs(self, **overrides):
        it = self.Master.INPUT_TYPES()
        kwargs = {}
        for name, spec in it.get("required", {}).items():
            default = spec[1].get("default") if len(spec) > 1 and isinstance(spec[1], dict) else None
            if default is None and isinstance(spec[0], list) and spec[0]:
                default = spec[0][0]
            kwargs[name] = default
        kwargs.update(overrides)
        return kwargs

    def test_flux_mode_outputs_and_custom_ref_override(self):
        node = self.Master()
        fake_img = _FakeTensor((1, 512, 512, 3))
        kwargs = self._minimal_kwargs(
            seed=10,
            prompt_style="flux",
            subject_1="a 25-year-old woman",
            location="cozy bedroom",
            lighting="soft natural window light",
            camera="85mm portrait lens",
            user_custom_reference=fake_img,
            custom_reference_target="subject 1",
        )
        res = node.generate_master(**kwargs)
        pos, neg, images_used, img1, img2, img3, img4, img5 = res["result"]
        self.assertIn("25-year-old woman", pos)
        self.assertEqual(neg, "")
        self.assertEqual(images_used, 1)
        self.assertIs(img1, fake_img)
        self.assertEqual(res["ui"]["active_images"], [True, False, False, False, False])
        self.assertEqual(res["ui"]["negative_active"], [False])

    def test_pony_mode_score_and_rating_tags(self):
        node = self.Master()
        kwargs = self._minimal_kwargs(
            seed=10,
            prompt_style="pony",
            subject_1="1girl, 25 years old",
            scene_intensity="explicit",
        )
        res = node.generate_master(**kwargs)
        pos, neg, images_used, *_ = res["result"]
        self.assertIn("score_9", pos)
        self.assertIn("rating_lewd", pos)
        self.assertIn("rating_explicit", pos)
        self.assertIn("score_6_up", neg)
        self.assertEqual(images_used, 0)
        self.assertEqual(res["ui"]["negative_active"], [True])


class TestReferenceEncodeNode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load_init_module()
        cls.Encoder = cls.mod.NODE_CLASS_MAPPINGS["RealisticPromptReferenceEncode"]

    def test_encode_gating_scaling_and_vae(self):
        upscale_calls = []
        set_values_calls = []

        comfy_mod = types.ModuleType("comfy")
        comfy_utils = types.ModuleType("comfy.utils")

        def fake_common_upscale(samples, width, height, method, crop):
            upscale_calls.append((samples.shape, width, height, method, crop))
            return _FakeTensor((samples.shape[0], samples.shape[1], height, width))

        comfy_utils.common_upscale = fake_common_upscale
        comfy_mod.utils = comfy_utils

        node_helpers_mod = types.ModuleType("node_helpers")

        def fake_conditioning_set_values(cond, values, append=False):
            set_values_calls.append((values, append))
            return cond

        node_helpers_mod.conditioning_set_values = fake_conditioning_set_values

        old_comfy = sys.modules.get("comfy")
        old_comfy_utils = sys.modules.get("comfy.utils")
        old_nh = sys.modules.get("node_helpers")
        sys.modules["comfy"] = comfy_mod
        sys.modules["comfy.utils"] = comfy_utils
        sys.modules["node_helpers"] = node_helpers_mod
        try:
            node = self.Encoder()
            clip = _FakeClip()
            vae = _FakeVae()
            img1 = _FakeTensor((1, 1000, 1000, 3))
            img2 = _FakeTensor((1, 800, 1200, 3))
            img3 = _FakeTensor((1, 600, 600, 3))

            res = node.encode(
                clip=clip,
                prompt="test prompt",
                vl_megapixels=0.50,
                max_images_allowed=2,
                vae=vae,
                image_1=img1,
                image_2=img2,
                image_3=img3,
            )

            self.assertEqual(res["ui"]["active_images"], [True, True, False, False, False])
            self.assertEqual(res["ui"]["encoded_count"], [2])
            self.assertEqual(len(upscale_calls), 2)
            self.assertEqual(len(vae.encoded_shapes), 2)
            self.assertEqual(len(set_values_calls), 1)
            self.assertEqual(set_values_calls[0][0]["reference_latents"], ["latent_1", "latent_2"])
            self.assertTrue(set_values_calls[0][1])
        finally:
            if old_comfy is not None:
                sys.modules["comfy"] = old_comfy
            else:
                sys.modules.pop("comfy", None)
            if old_comfy_utils is not None:
                sys.modules["comfy.utils"] = old_comfy_utils
            else:
                sys.modules.pop("comfy.utils", None)
            if old_nh is not None:
                sys.modules["node_helpers"] = old_nh
            else:
                sys.modules.pop("node_helpers", None)


class TestExampleWorkflows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load_init_module()

    def test_example_workflows_match_nodes(self):
        import json

        examples_dir = os.path.join(REPO_ROOT, "examples")
        self.assertTrue(os.path.isdir(examples_dir), "examples/ directory must exist")
        json_files = sorted(f for f in os.listdir(examples_dir) if f.endswith(".json"))
        self.assertIn("flux_workflow.json", json_files)
        self.assertIn("pony_workflow.json", json_files)

        for fname in json_files:
            path = os.path.join(examples_dir, fname)
            with open(path, "r", encoding="utf-8") as fh:
                wf = json.load(fh)

            for node in wf.get("nodes", []):
                self.assertNotIn(
                    "widgets_values_named",
                    node,
                    f"{fname}: node {node.get('id')} ({node.get('type')}) must not contain stale widgets_values_named",
                )
                node_type = node.get("type")
                if node_type not in self.mod.NODE_CLASS_MAPPINGS:
                    continue

                cls = self.mod.NODE_CLASS_MAPPINGS[node_type]
                input_types = cls.INPUT_TYPES()

                expected_widgets = []
                all_input_names = set()
                for sec in ("required", "optional"):
                    for name, spec in input_types.get(sec, {}).items():
                        all_input_names.add(name)
                        typ = spec[0]
                        opts = spec[1] if len(spec) > 1 else {}
                        if opts.get("forceInput"):
                            continue
                        if isinstance(typ, list) or typ in ("INT", "FLOAT", "STRING", "BOOLEAN"):
                            expected_widgets.append((name, typ))
                            if name == "seed" and typ == "INT":
                                expected_widgets.append(("control_after_generate", "CONTROL"))

                widgets_values = node.get("widgets_values", [])
                self.assertEqual(
                    len(widgets_values),
                    len(expected_widgets),
                    f"{fname}: node {node.get('id')} ({node_type}) widget count mismatch",
                )
                for (w_name, w_typ), val in zip(expected_widgets, widgets_values):
                    if isinstance(w_typ, list):
                        self.assertIn(
                            val,
                            w_typ,
                            f"{fname}: node {node.get('id')} ({node_type}) widget '{w_name}' value {val!r} not in options",
                        )

                expected_outputs = list(getattr(cls, "RETURN_NAMES", cls.RETURN_TYPES))
                actual_outputs = [o.get("name") for o in node.get("outputs", [])]
                self.assertEqual(
                    actual_outputs,
                    expected_outputs,
                    f"{fname}: node {node.get('id')} ({node_type}) outputs mismatch",
                )

                for inp in node.get("inputs", []):
                    self.assertIn(
                        inp.get("name"),
                        all_input_names,
                        f"{fname}: node {node.get('id')} ({node_type}) unknown input '{inp.get('name')}'",
                    )


if __name__ == "__main__":
    unittest.main()
