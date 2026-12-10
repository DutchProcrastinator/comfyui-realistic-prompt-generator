"""
comfyui-realistic-prompt-generator: Prompt generator nodes for Flux and Pony models in ComfyUI.

Author: DutchProcrastinator (https://github.com/DutchProcrastinator)
Repository: https://github.com/DutchProcrastinator/comfyui-realistic-prompt-generator
Built upon: https://github.com/singulainthony/Cyber-Realistic-Pony-Prompt-Generator
"""
import os
import importlib.util

# Load nodes.py from this package directory (works regardless of package context)
_this_dir = os.path.dirname(os.path.abspath(__file__))
_nodes_path = os.path.join(_this_dir, "nodes.py")
_spec = importlib.util.spec_from_file_location("comfyui_realistic_prompt_generator_nodes", _nodes_path)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

NODE_CLASS_MAPPINGS = _mod.NODE_CLASS_MAPPINGS
NODE_DISPLAY_NAME_MAPPINGS = getattr(_mod, "NODE_DISPLAY_NAME_MAPPINGS", {})
WEB_DIRECTORY = "./web"

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
