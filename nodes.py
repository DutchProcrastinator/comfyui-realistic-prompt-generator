"""
comfyui-realistic-prompt-generator: Prompt generator nodes for Flux and Pony models in ComfyUI.

Author: DutchProcrastinator (https://github.com/DutchProcrastinator)
Repository: https://github.com/DutchProcrastinator/comfyui-realistic-prompt-generator
Built upon: https://github.com/singulainthony/Cyber-Realistic-Pony-Prompt-Generator
"""
import math
import os
import random
import re

# --- DATA CONSTANTS (cleaned for Flux, no underscores, deduplicated) ---

GENDERS = ["female", "male", "futa", "other", "Random"]

# === CURATED LISTS FROM USER JSONS (test mode) ===
CLOTHING = [
    "Random", "None",
    "white ribbed bodysuit with high neck and chest cutout",
    "white ribbed bodysuit with cutout neckline and long sleeves",
    "see-through gray bodysuit / leotard, minimal coverage at hips",
    "grey one-piece dress, high neck choker style, sleeveless, tight fitting",
    "dark gray or black turtleneck sweater with white briefs",
    "one-piece bodysuit with lace-up front and metal eyelets, halter neck",
    "black hoodie with black thigh-high stockings",
    "grey tight t-shirt with low-cut neckline and black shorts",
    "black strappy bikini top and matching strappy bikini bottom with sheer black pantyhose",
    "metallic rose-gold / copper bodysuit, tight and reflective",
    "dark gray high-neck halter bodysuit, tight fitting with slight sheen",
    "light pink sequined / glittery strapless lingerie set",
    "pink lace bikini top and matching pink lace bikini bottoms with side ties and ruffles",
    "black strapless bralette with tie details and sheer black thigh-highs",
    "pink plastic bunny ears with ruffled pink choker",
    "bedding only (nude on sheets)",
    "nude", "completely naked"
]

FEMALE_CLOTHING = CLOTHING[:]  # share list

ALL_POSES = [
    "Random",
    "lying on stomach, knees bent, feet together near headboard, one arm extended forward",
    "lying on stomach, knees bent, one arm across chest, other arm extended, looking at viewer",
    "lying on stomach with thighs together, arms extended forward",
    "sitting on bed with legs spread wide, knees bent, hands resting on bed",
    "sitting on bed with legs spread wide, knees bent at 90 degrees, hands on the bed",
    "sitting on bed, one leg raised, wearing thigh-high garter",
    "sitting on bed, knees bent, one hand in hair, other hand on thigh",
    "sitting on bed with feet off the ground, hands placed over chest",
    "sitting on a fur rug, one leg bent near hips, other leg stretched out",
    "rear view looking back over the shoulder",
    "lying on back with legs raised high in the air",
    "lying on side, one leg stretched outward, looking at viewer",
    "standing facing the camera",
    "leaning against a wall",
    "on all fours looking back",
    "kneeling on the bed",
    "masturbating",
    "fingering herself",
    "using a dildo",
    "spreading her legs wide",
    "spreading her pussy",
    "presenting her ass"
]

_BASE_LOCATIONS = [
    "Random",
    "cozy bedroom with white tufted headboard and silver rhinestone trim, soft warm indoor lighting",
    "bedroom with cream-colored diamond-tufted headboard and decorative silver trim, warm side lighting",
    "bedroom with white tufted leather headboard, plush toys and artificial roses, soft ambient light",
    "bedroom interior with soft indoor lighting from front and above",
    "indoor bedroom with natural daylight from a window, soft shadows",
    "studio setting with soft frontal lighting and plain backdrop",
    "outdoors in a wooded area",
    "outdoor urban setting at night",
    "elevator interior with illuminated button panel",
    "indoor residential space with glass dining table and natural daylight",
    "outdoor garden area with brick wall and green bushes",
    "industrial setting with black pipes, yellow warning stripes and dramatic lighting",
    "luxury hotel room with large bed and warm lamps",
    "love hotel room with mirrored walls and pink lighting",
    "messy bedroom with rumpled sheets and soft window light",
    "photography studio with seamless white backdrop",
    "rooftop at night with city lights in the background",
    "bathroom with steam and soft vanity lighting",
    "locker room with wooden benches",
    "poolside with clear blue water and bright sunlight"
]

# === END CURATED ===


AGES = [str(a) for a in range(18, 100)]


ETHNICITIES = [
    "Caucasian", "Japanese", "Korean", "Chinese", "African American", "Nubian",
    "Latino", "Scandinavian", "Italian", "Russian", "Middle Eastern", "South Asian",
    "Native American", "Pacific Islander", "Mixed Race", "Pale-skinned", "Dark-skinned",
    "Thai", "Vietnamese", "Filipino", "Indonesian", "Persian", "Turkish", "Moroccan",
    "Nigerian", "Ethiopian", "Kenyan", "Dutch", "Irish", "Polish", "Ukrainian",
    "Colombian", "Argentinian", "Puerto Rican", "Brazilian", "Greek", "Spanish",
    "French", "German", "British", "Indian", "Pakistani", "Random"
]

SKIN_TYPES = [
    "Random", "None",
    "pale skin", "fair skin", "tan skin", "dark skin", "olive skin",
    "light skin", "brown skin", "black skin",
    "freckled skin", "textured skin with pores", "oily skin", "wet skin", "sweaty skin",
    "shiny skin", "glistening skin", "oiled skin", "goosebumps", "perfect skin", "soft skin",
    "body paint", "tattooed skin",
    "sun-kissed skin", "tan lines", "porcelain skin", "vitiligo skin", "dewy skin",
    "matte skin", "scarred skin", "blushed skin", "bronze skin", "warm-toned skin",
    "cool-toned skin", "dimpled skin", "glowing skin", "natural skin texture"
]

HAIR_COLORS = [
    "Random", "None",
    "blonde", "platinum blonde", "dirty blonde", "strawberry blonde", "honey blonde",
    "brunette", "brown hair", "ash brown", "chestnut brown", "chocolate brown",
    "black", "raven black", "red", "ginger", "auburn", "copper red",
    "burgundy", "white", "silver", "grey", "salt and pepper",
    "pastel pink", "ombre hair", "balayage hair", "two-tone hair"
]

EYE_COLORS = [
    "Random", "None",
    "blue eyes", "ice blue eyes", "sapphire blue eyes", "green eyes", "emerald eyes",
    "brown eyes", "dark brown eyes", "hazel eyes", "grey eyes", "silver-grey eyes",
    "amber eyes", "golden eyes", "black eyes", "heterochromia",
    "closed eyes", "half-closed eyes"
]

ALL_HAIRSTYLES = [
    "Random", "None",
    "straight hair", "curly hair", "wavy hair", "long straight", "long wavy",
    "messy hair", "messy bun", "bob cut", "inverted bob", "princess cut",
    "hime cut", "hair flaps", "bangs", "air bangs", "blunt bangs", "side blunt bangs",
    "centre parting bangs", "swept bangs", "asymmetric bangs", "braided bangs",
    "ponytail", "twintails", "short ponytail", "side ponytail", "high ponytail",
    "low twintails", "short twintails", "uneven twintails",
    "tied hair", "braid", "french braid", "braided ponytail", "twin braids",
    "long braid", "braided bun", "crown braid", "multiple braids", "side braid",
    "hair bun", "double bun", "single hair bun", "ballet hair bun", "doughnut hair bun",
    "heart hair bun", "triple bun", "half updo", "half up braid",
    "shag haircut", "ahoge", "sideburns", "sidelocks",
    "hair over one eye", "hair over eyes", "shaved side", "undercut", "afro",
    "spiked hair", "dreadlocks", "cornrows", "mullet", "pompadour", "quiff",
    "messy quiff", "short curly", "ringlets", "crew cut", "buzz cut", "flattop", "fade",
    "man bun", "bald", "slicked back", "side part", "hair pulled back",
    "very short hair", "very long hair", "absurdly long hair", "wolf cut",
    "mohawk", "drill hair", "twin drills", "beehive hairdo",
    "long flowing", "updo", "short textured", "shiny hair"
]

FEMALE_HAIRSTYLES = [
    "Random", "None",
    "long straight", "long wavy", "messy hair", "messy bun", "bob cut", "inverted bob",
    "princess cut", "hime cut",
    "ponytail", "twintails", "short ponytail", "side ponytail", "high ponytail",
    "low twintails", "short twintails", "uneven twintails",
    "braid", "french braid", "braided ponytail", "twin braids",
    "long braid", "braided bun", "crown braid", "multiple braids", "side braid",
    "hair bun", "double bun", "single hair bun", "ballet hair bun",
    "doughnut hair bun", "heart hair bun", "triple bun",
    "half updo", "half up braid",
    "arched bangs", "asymmetrical bangs", "choppy bangs",
    "curtained hair", "wispy bangs", "long bangs", "short bangs",
    "hair between eyes", "sidelocks", "long flowing", "updo", "short textured", "shag haircut",
    "pixie cut", "lob cut", "beach waves", "afro", "box braids", "cornrows",
    "dreadlocks", "finger waves", "sleek low bun", "chignon", "space buns",
    "feathered hair", "layered cut", "wolf cut", "bixie cut", "wet look hair",
    "tousled curls", "tight ringlets"
]

MALE_HAIRSTYLES = [
    "Random", "None",
    "short textured", "short curly", "crew cut", "buzz cut", "flattop", "fade",
    "mullet", "pompadour", "quiff", "messy quiff",
    "man bun", "bald", "slicked back", "side part",
    "undercut", "shaved side", "spiked hair",
    "french crop", "caesar cut", "high and tight", "skin fade", "taper fade",
    "afro", "dreadlocks", "cornrows", "long wavy", "long straight",
    "curtained hair", "shaggy hair", "faux hawk", "mohawk", "wolf cut",
    "comb over", "ivy league", "bro flow", "curly top"
]

# Expanded shiny / fetish / lewd clothing
FULL_OUTFITS = [
    "Random", "None",
    "nude", "lingerie", "lace underwear", "bikini", "micro bikini", "one-piece swimsuit",
    "evening gown", "cocktail dress", "gown", "wedding dress", "sundress", "summer dress",
    "sleeveless dress", "strapless dress", "backless dress", "halter dress", "frilled dress",
    "sweater dress", "pleated dress", "pencil dress", "cheongsam", "off-shoulder dress",
    "maid outfit", "miko", "school uniform", "sailor uniform", "serafuku",
    "business suit", "nurse outfit", "labcoat", "cheerleader outfit", "leotard",
    "japanese clothes", "gothic", "lolita", "gothic lolita",
    "bunny costume", "cat costume", "yukata", "hanfu", "robe", "harem outfit",
    "gym uniform", "athletic leotard", "latex bodysuit", "streetwear", "casual",
    "cyberpunk techwear", "tuxedo", "tailored suit"
]

_OLD_CLOTHING = [
    "Random", "None",
    "nude", "completely naked",
    # Lingerie & sheer
    "lingerie", "lace lingerie", "sheer lingerie", "babydoll", "sheer babydoll",
    "chemise", "silk chemise", "teddy", "lace teddy", "crotchless panties",
    "open cup bra", "shelf bra", "strappy lingerie", "harness lingerie",
    "body harness", "strappy body harness", "cage bra", "cupless bra",
    "garter belt and stockings", "suspender belt", "lace garter set",
    "fishnet bodystocking", "sheer bodystocking", "crotchless bodystocking",
    "fishnet stockings", "seamed stockings", "thigh high stockings",
    # Swim / micro
    "bikini", "micro bikini", "sling bikini", "extreme micro bikini", "one-piece swimsuit",
    "thong bikini", "slingshot swimsuit",
    # Dresses & skirts
    "evening gown", "cocktail dress", "slip dress", "satin slip dress", "silk slip",
    "mini dress", "bodycon mini dress", "bandage dress", "cutout dress",
    "deep cleavage dress", "plunging neckline dress", "keyhole dress",
    "sideboob dress", "underboob dress", "backless dress", "halter dress",
    "pencil dress", "tight dress", "wet dress", "clingy wet dress",
    "miniskirt", "micro skirt", "pencil skirt", "pleated micro skirt",
    # Latex / shiny / fetish
    "latex bodysuit", "shiny latex bodysuit", "latex catsuit", "shiny latex catsuit",
    "latex dress", "shiny latex dress", "tight latex dress", "latex minidress",
    "latex corset", "latex bustier", "latex pencil skirt",
    "wet look latex", "glossy latex", "shiny latex",
    "PVC bodysuit", "shiny PVC dress", "vinyl bodysuit", "shiny vinyl dress",
    "rubber catsuit", "oil slick bodysuit", "chrome bodysuit", "metallic dress",
    "holographic dress", "iridescent dress", "foil dress",
    "shiny satin dress", "satin evening gown", "silk nightgown", "shiny silk robe",
    "spandex leotard", "shiny spandex", "wet spandex", "unitard", "zentai", "second skin suit",
    # Tops
    "crop top", "tube top", "halter top", "bustier", "corset", "overbust corset",
    "underbust corset", "lace-up corset", "push-up bustier", "sports bra",
    "virgin killer sweater", "open shirt", "unbuttoned shirt", "see-through shirt",
    "wet shirt", "shiny wet shirt", "tied shirt", "crop sweater",
    # Bottoms
    "hot pants", "booty shorts", "micro shorts", "tight shorts",
    "yoga pants", "shiny yoga pants", "leggings", "shiny leggings", "wet leggings",
    "tight leather pants", "shiny leather pants", "PVC pants", "latex pants",
    "thong", "g-string", "lacy panties", "crotchless panties",
    # Costumes / roleplay
    "bunny suit", "sexy nurse outfit", "sexy maid outfit", "school uniform",
    "sailor uniform", "cheerleader outfit", "bunny costume", "cat costume",
    "harem outfit", "leather harness outfit",
    # General tight / sexy
    "skin tight clothes", "form-fitting clothes", "tight top", "tight pants"
]

# FEMALE_CLOTHING already set in curated block

LATEX_CLOTHING = [
    "Random", "None",
    "latex bodysuit", "shiny latex bodysuit", "latex catsuit", "shiny latex catsuit",
    "latex dress", "shiny latex dress", "tight latex dress", "latex pencil dress",
    "latex evening gown", "latex minidress", "latex cocktail dress",
    "latex one-piece swimsuit", "latex leotard", "shiny latex leotard",
    "latex unitard", "latex zentai", "latex bodystocking",
    "latex top", "shiny latex top", "latex crop top", "latex tube top",
    "latex bustier", "latex corset", "overbust latex corset",
    "latex turtleneck", "latex bra", "open cup latex bra",
    "latex skirt", "latex miniskirt", "latex pencil skirt", "latex micro skirt",
    "latex pants", "tight latex pants", "shiny latex pants",
    "latex shorts", "latex micro shorts", "latex hot pants",
    "latex leggings", "shiny latex leggings", "latex stockings", "latex thighhighs",
    "latex panties", "latex thong", "latex g-string", "crotchless latex panties",
    "black latex dress", "red latex dress", "white latex dress", "pink latex dress",
    "black latex catsuit", "red latex catsuit", "black latex bodysuit",
    "glossy latex dress", "wet look latex", "shiny latex", "oil slick latex",
    "latex gloves", "long latex gloves", "latex boots", "thigh high latex boots",
    "latex collar", "latex harness", "latex body harness",
    "latex maid outfit", "latex nurse outfit", "latex school uniform",
    "latex bunny suit", "latex cheerleader outfit",
    "PVC catsuit", "shiny PVC bodysuit", "PVC dress", "rubber catsuit",
    "chrome latex", "metallic latex bodysuit", "holographic latex",
    "transparent latex", "see-through latex", "sheer latex"
]

HEADWEAR = [
    "Random", "None",
    "helmet", "hat", "beret", "baseball cap", "sun hat", "headband",
    "hairband", "tiara", "crown", "veil", "hood", "hood up", "headphones",
    "beanie", "newsboy cap", "cowboy hat", "straw hat", "witch hat",
    "ribbon in hair", "hair ribbon", "hair ornament", "hair flower", "flower crown",
    "nurse cap", "maid headdress", "military hat", "police hat",
    "cat ears headband", "bunny ears headband", "animal ears",
    "fedora", "bucket hat", "visor", "snapback", "turban", "bandana",
    "silk headscarf", "bridal veil", "fascinator", "sailor cap",
    "flat cap", "ushanka", "graduation cap", "devil horns headband",
    "halo headband", "chef hat", "hard hat"
]

FOOTWEAR = [
    "Random", "None",
    "barefoot", "sandals", "flip flops", "sneakers", "running shoes", "boots",
    "thigh boots", "knee high boots", "ankle boots", "loafers", "high heels",
    "stilettos", "platform shoes", "mary janes", "combat boots", "lace up boots",
    "thighhigh boots", "wedge heels", "platform boots",
    "open toe sandals", "ankle strap heels", "knee socks", "thighhigh socks",
    "mismatched socks", "striped socks", "latex boots", "shiny boots",
    "kitten heels", "pumps", "strappy heels", "peep toe heels", "ballet flats",
    "espadrilles", "mules", "clogs", "chelsea boots", "cowboy boots",
    "hiking boots", "dress shoes", "oxfords", "brogues", "slippers",
    "fuzzy slippers", "roller skates", "fishnet socks", "sheer socks"
]

ACCESSORIES = [
    "Random", "None",
    "fishnets", "thighhighs", "stockings", "pantyhose", "garter belt",
    "arm warmers", "fingerless gloves", "gloves", "scarf", "necktie", "bowtie",
    "choker", "necklace", "bracelet", "ring", "earrings", "sunglasses",
    "goggles", "backpack", "belt", "harness", "rigging",
    "waist apron", "maid apron", "clothes around waist", "jacket around waist",
    "towel", "apron", "suspenders", "locket", "pierced ears", "nose ring",
    "belly chain", "anklet", "armlet", "wristband", "watch", "hairclip",
    "collar", "leash", "handcuffs", "wrist cuffs", "ankle cuffs",
    "blindfold", "ball gag", "ring gag", "rope bondage", "shibari",
    "bandage", "eyepatch", "mask", "face mask", "ear cuffs", "toe ring",
    "nipple clamps", "nipple rings", "body chain", "waist chain",
    "hoop earrings", "dangle earrings", "pearl necklace", "gold chain",
    "reading glasses", "aviator sunglasses", "cat-eye glasses", "opera gloves",
    "lace gloves", "leather gloves", "silk scarf", "pashmina", "fanny pack",
    "clutch bag", "handbag", "tote bag", "tongue piercing", "navel piercing",
    "septum ring", "lip ring", "eyebrow piercing", "thigh garter", "leg harness"
]

# Body types - added obese / overweight, cleaned
ALL_BODY_TYPES = [
    "Random",
    "slim body", "curvy body", "voluptuous body", "hourglass figure",
    "athletic body", "fit body", "petite body", "tall body",
    "plus size body", "overweight body", "obese body", "chubby body", "plump body",
    "thick thighs", "wide hips", "soft body", "pregnant",
    "muscular body", "lean body", "broad shoulders",
    "dad bod", "slim fit", "bodybuilder", "average build",
    "hairy chest", "abs", "bear", "medium build", "skinny", "stocky",
    "toned", "pear shaped body", "apple shaped body", "thicc",
    "lean muscular", "soft thick", "petite curvy", "slim thick", "curvy thick",
    "flat figured", "skinny fat", "hourglass waist", "broad hips", "narrow waist"
]

FEMALE_BODY_TYPES = [
    "Random", "None",
    "slim body", "curvy body", "voluptuous body", "hourglass figure",
    "athletic body", "petite body", "plus size body", "overweight body", "obese body",
    "chubby body", "plump body", "thick thighs", "wide hips", "soft body", "pregnant",
    "medium build", "skinny", "toned", "thicc", "soft thick", "petite curvy",
    "curvy thick", "hourglass waist", "broad hips", "narrow waist", "slim thick",
    "pear-shaped body", "tall and slender", "fit and toned", "busty slim",
    "compact athletic", "soft curves", "full-figured", "lithe body",
    "dancer's build", "runner's build"
]

MALE_BODY_TYPES = [
    "Random",
    "athletic body", "muscular body", "lean body", "broad shoulders",
    "dad bod", "slim fit", "bodybuilder", "average build",
    "hairy chest", "abs", "bear",
    "medium build", "skinny", "stocky", "obese body", "overweight body",
    "chubby body", "toned", "muscular",
    "swimmer's build", "runner's build", "lanky", "tall and lean",
    "rugged build", "powerlifter build", "v-taper torso", "husky build",
    "ottermode", "defined abs", "broad-chested"
]

# Expanded poses with more flair / explicit options
_OLD_ALL_POSES = [
    "Random",
    # Standing / leaning (common solo photo)
    "standing facing the camera", "standing with weight on one leg", "standing with hands on hips",
    "leaning against a wall", "leaning back against a wall with arched back", "pressed against glass",
    "standing on tiptoes", "standing with one leg raised", "S-curve standing pose",
    "looking back over her shoulder", "looking back seductively while standing",
    "hands behind head while standing", "arms above head", "hands running through hair",
    # Sitting
    "sitting on the edge of the bed", "sitting with legs spread", "sitting with legs crossed",
    "sitting on a chair with legs open", "straddling a chair", "sitting on heels",
    "sitting with one knee up", "sitting cross-legged", "perched on the edge of furniture",
    # Kneeling / on all fours
    "kneeling on the bed", "kneeling with legs apart", "kneeling and leaning forward",
    "on all fours", "on all fours looking back", "doggy style pose alone",
    "on knees presenting", "kneeling with back arched",
    # Lying on back
    "lying on her back", "lying on back with arched back", "lying on back with knees bent",
    "lying on back with legs spread", "lying on back with legs up", "legs over shoulders pose",
    "happy baby pose", "lying on back with one leg raised high",
    "lying on back, chest pushed up", "floor arch pose",
    # Lying on stomach / side
    "lying on her stomach", "lying on stomach with ass up", "lying on stomach propped on elbows",
    "lying on her side", "reclining on her side", "side-lying curve pose",
    "lying on side with top leg bent", "face down ass up",
    # Explicit solo presentation
    "spreading her legs wide", "spreading her pussy", "spreading her ass",
    "presenting her pussy", "presenting her ass", "bent over presenting",
    "bent over with hands on knees", "bent over grabbing her ankles",
    "ass up face down", "hips thrust back", "arching her back hard",
    "back arched, chest out", "hips thrust forward",
    # Hand / self-touch poses
    "grabbing her own breasts", "squeezing her breasts", "cupping her breasts",
    "pushing her breasts together", "hands on her inner thighs",
    "one hand between her legs", "touching herself", "hand on her crotch",
    "rubbing her clit", "fingering herself", "playing with her nipples",
    # Legs focused
    "legs behind her head", "ankles behind her head", "legs up in the air",
    "one leg up against the wall", "doing the splits", "wide stance",
    "thigh gap pose", "legs together on tiptoes",
    # Classic boudoir / pinup
    "pinup pose", "classic boudoir recline", "lounging back on pillows",
    "wall squat", "low squat with legs apart", "squatting with legs spread",
    "from behind looking back", "profile view with arched back",
    # Action / solo NSFW
    "masturbating", "using a dildo", "riding a dildo", "sitting on a dildo",
    "anal insertion", "using a vibrator", "vibrator on her clit",
    "using a butt plug", "on a fucking machine",
    # Sex positions (kept for multi-subject use)
    "missionary position", "doggy style", "cowgirl", "reverse cowgirl",
    "mating press", "prone bone", "standing sex", "against the wall",
    "facesitting", "full nelson", "legs up missionary", "spooning"
]

BREAST_SIZES = [
    "Random", "None",
    # small → large (natural progression Flux understands well)
    "flat chest", "tiny breasts", "petite breasts", "small breasts",
    "medium breasts", "large breasts", "big breasts", "huge breasts",
    "massive breasts", "enormous breasts", "gigantic breasts", "colossal breasts",
    # extreme / hyper (Flux responds best to natural-language size + relative anchors)
    "hyper breasts", "hyper gigantic breasts",
    "breasts larger than her head",
    "breasts twice as large as her head",
    "breasts so large they rest on her thighs when standing",
    "impossibly large breasts",
    "extreme hyper breasts",
]

# Canonical Danbooru / e621 / Pony Diffusion V6 XL tags for breast sizes
# (Pony uses flat -> small -> medium -> large -> huge -> gigantic -> hyper, not prose phrases)
BREAST_SIZE_PONY = {
    "flat chest": "flat chest",
    "tiny breasts": "flat chest, small breasts",
    "petite breasts": "small breasts",
    "small breasts": "small breasts",
    "medium breasts": "medium breasts",
    "large breasts": "large breasts",
    "big breasts": "large breasts",
    "huge breasts": "huge breasts",
    "massive breasts": "huge breasts, gigantic breasts",
    "enormous breasts": "gigantic breasts",
    "gigantic breasts": "gigantic breasts",
    "colossal breasts": "gigantic breasts, hyper breasts",
    "hyper breasts": "hyper breasts",
    "hyper gigantic breasts": "gigantic breasts, hyper breasts",
    "breasts larger than her head": "gigantic breasts, breasts bigger than head",
    "breasts twice as large as her head": "gigantic breasts, hyper breasts, oversized breasts",
    "breasts so large they rest on her thighs when standing": "hyper breasts, gigantic breasts, heavy breasts, sagging breasts",
    "impossibly large breasts": "hyper breasts, gigantic breasts, oversized breasts",
    "extreme hyper breasts": "hyper breasts, gigantic breasts, oversized breasts, heavy breasts",
}

BREAST_SHAPE_PONY = {
    "saggy breasts": "sagging breasts",
    "bouncy breasts": "bouncing breasts",
    "hanging breasts": "hanging breasts, sagging breasts",
}

BODY_TYPE_PONY = {
    "slim body": "slim",
    "curvy body": "curvy",
    "voluptuous body": "curvy, voluptuous",
    "hourglass figure": "hourglass figure, narrow waist, wide hips",
    "athletic body": "athletic, toned",
    "fit body": "athletic, fit",
    "petite body": "petite",
    "tall body": "tall",
    "plus size body": "plump, chubby",
    "overweight body": "chubby, plump, wide hips",
    "obese body": "bbw, obese, plump",
    "chubby body": "chubby, plump",
    "plump body": "plump",
    "soft body": "plump, soft",
    "muscular body": "muscular",
    "lean body": "lean, slim",
    "pear shaped body": "wide hips, thick thighs",
    "apple shaped body": "plump, chubby",
    "thicc": "thick thighs, wide hips, curvy",
    "soft thick": "plump, thick thighs, curvy",
    "petite curvy": "petite, curvy",
    "slim thick": "narrow waist, wide hips, thick thighs",
    "curvy thick": "curvy, thick thighs, wide hips",
    "flat figured": "slim, slender",
}

BUTT_FEATURE_PONY = {
    "big ass": "huge ass",
    "bubble butt": "bubble butt, huge ass",
    "plump butt": "huge ass, wide hips",
    "round butt": "round ass",
    "tight butt": "firm ass",
    "perky butt": "perky ass",
    "butt up": "ass up",
    "booty focus": "ass focus",
}

SOLO_NSFW_PONY = {
    "masturbating": "masturbation",
    "fingering herself": "female masturbation, fingering",
    "fingering himself": "male masturbation, anal fingering",
    "rubbing clit": "clitoris stimulation, masturbation",
    "stroking cock": "male masturbation, handjob",
    "touching herself": "female masturbation",
    "touching himself": "male masturbation",
    "using a dildo": "dildo, object insertion",
    "riding a dildo": "dildo riding, dildo",
    "using a vibrator": "vibrator, masturbation",
    "using butt plug": "butt plug, anal object insertion",
    "sitting on dildo": "dildo riding, dildo",
    "spreading pussy": "spread pussy",
    "spreading ass": "spread ass",
    "self groping": "groping own breasts",
    "squeezing own breasts": "grabbing own breasts",
    "playing with nipples": "nipple tweak",
    "panties wedged between pussy, looking over her shoulder": "wedgie, panties aside, looking back, from behind",
    "peeing while squatted": "peeing, squatting, spread legs",
    "standing pee": "peeing, standing",
    "spread legs pee": "peeing, spread legs",
    "ahegao from pleasure": "ahegao",
}

# Body-category → forced body_type + breast_size when using random subject folders
# (thin / fit / chubby / obese sub-dirs under images/random_girl/ and images/random_man/)
BODY_CATEGORY_OPTIONS = ["None", "Random", "thin", "fit", "chubby", "obese"]
BODY_CATEGORY_MAP = {
    "thin":   ("slim body", "small breasts"),
    "fit":    ("athletic body", "medium breasts"),
    "chubby": ("chubby body", "large breasts"),
    "obese":  ("obese body", "impossibly large breasts"),  # largest in BREAST_SIZES
}

BREAST_SHAPES = [
    "Random", "None",
    "natural breasts", "perky breasts", "saggy breasts", "asymmetrical breasts",
    "perfect breasts", "heavy breasts", "round breasts", "teardrop breasts",
    "firm breasts", "bouncy breasts", "hanging breasts",
    "bell-shaped breasts", "east-west breasts", "side-set breasts", "close-set breasts",
    "full upper pole", "natural sag"
]

# New: Nipples options
NIPPLES = [
    "Random", "None",
    "hard nipples", "soft nipples", "erect nipples",
    "dark nipples", "light nipples", "pink nipples", "brown nipples",
    "big nipples", "small nipples", "long nipples", "puffy nipples",
    "inverted nipples", "pierced nipples", "nipple rings",
    "detailed nipples", "visible nipples", "nipples through clothes",
    "ghost nipples", "asymmetrical nipples", "pale areolas", "large areolas",
    "small areolas"
]

LEG_FEATURES = [
    "Random", "None",
    "long legs", "thick thighs", "slim legs", "muscular legs", "crossed legs",
    "legs together", "legs apart", "one leg up", "thigh gap",
    "spread legs", "bare legs", "closed legs", "bent legs",
    "leg lift", "knees up", "leg wrap", "leg lock",
    "toned calves", "shapely legs", "smooth legs", "cellulite",
    "hip dips", "stretch marks", "athletic thighs", "soft thighs"
]

BUTT_FEATURES = [
    "Random", "None",
    "bubble butt", "big ass", "round butt", "tight butt", "wide hips", "plump butt",
    "perky butt", "ass focus", "ass cheeks", "butt up", "hips out",
    "booty focus", "ass grab",
    "heart-shaped butt", "toned glutes", "soft butt", "hip dips",
    "dimpled butt", "cellulite", "lifted butt", "peach-shaped butt"
]

PUBIC_HAIR = [
    "Random", "None",
    "shaved", "bald pussy", "hairless", "smooth",
    "trimmed", "neatly trimmed", "landing strip", "brazilian",
    "triangle", "heart shaped", "bush", "full bush", "hairy",
    "thick pubic hair", "messy pubic hair", "curly pubic hair",
    "dark pubic hair", "stubble", "light pubic hair", "sparse",
    "natural pubic hair", "bikini line", "fine pubic hair", "ginger pubic hair"
]

FACE_SHAPES = [
    "Random", "None",
    "round face", "oval face", "heart-shaped face", "square jaw", "sharp jawline",
    "soft features", "diamond face", "oblong face", "chiseled face", "high cheekbones"
]

EXPRESSIONS = [
    "Random", "None",
    "neutral expression", "gentle smile", "big smile", "smirk", "serious",
    "blushing", "shy", "seductive smile", "open mouth", "tongue out",
    "ahegao", "half-lidded eyes", "closed eyes", "crying", "pouting",
    "wink", "smug", "embarrassed", "teary eyes", "biting lip",
    "bedroom eyes", "sleepy", "surprised", "angry",
    "orgasm face", "ecstatic", "grin", "evil grin", "nervous smile",
    "flustered", "scared", "terrified", "bored", "disgusted",
    "determined", "focused", "daydreaming", "pleasure face", "moaning",
    "parted lips", "dreamy gaze", "dazed expression", "intense stare", "laughing",
    "giggling", "playful smirk", "coy look", "yearning look", "breathless",
    "heavy breathing", "rolling eyes", "biting lower lip", "licking lips", "lip bite",
    "soft pout", "warm smile", "relaxed expression", "serene expression", "sultry gaze",
    "naughty grin", "submissive look", "confident gaze", "teasing smile"
]

POSITIVE_EXPRESSIONS = [
    "gentle smile", "big smile", "smirk", "seductive smile", "wink", "smug",
    "grin", "nervous smile", "happy", "joyful expression", "pleased",
    "content", "loving look", "playful expression", "confident smile"
]

NEGATIVE_EXPRESSIONS = [
    "serious", "crying", "pouting", "embarrassed", "teary eyes",
    "scared", "terrified", "bored", "disgusted", "angry",
    "sad", "worried", "anxious", "pain expression", "distressed"
]

HAIR_LENGTHS = [
    "Random", "None",
    "buzzcut", "very short hair", "short hair", "chin-length hair",
    "shoulder-length hair", "medium hair", "mid-back hair", "long hair",
    "very long hair", "absurdly long hair"
]

# New: Colors (for clothing / accents)
COLORS = [
    "Random", "None",
    "black", "white", "red", "blue", "green", "yellow", "pink", "purple",
    "orange", "brown", "grey", "navy", "teal", "cyan", "magenta",
    "gold", "silver", "bronze", "copper", "chrome", "metallic gold", "metallic silver",
    "rose gold", "iridescent", "holographic", "neon pink", "neon blue", "neon green",
    "transparent", "clear", "see-through",
    "burgundy", "emerald", "champagne", "coral", "lilac", "charcoal",
    "olive", "ivory", "crimson", "cobalt blue", "baby pink", "pastel blue",
    "lavender", "mint green", "peach", "maroon", "beige", "tan"
]

# New: Cum options
CUM_OPTIONS = [
    "Random", "None",
    "cum in mouth", "cum on tongue", "cum dripping down chin", "cum on face",
    "cum on hair", "cum on breasts", "cum on stomach", "cum on thighs",
    "cum on ass", "cum on back", "cum everywhere", "facial",
    "creampie", "cum dripping from pussy", "cum dripping from ass",
    "cum in pussy", "cum in ass", "cum on body", "messy cum",
    "multiple cumshots", "cum puddle", "cum string", "thick cum",
    "fresh cum", "glowing cum", "excessive cum",
    "cum on lips", "cum on chest", "cum on cleavage", "cum on nipples",
    "cum on buttocks", "cum on feet", "cum on hands", "cum on glasses",
    "cum on clothes", "overflowing creampie", "bukkake", "swallowing cum"
]

# New: Solo NSFW actions
SOLO_NSFW = [
    "Random", "None",
    "masturbating", "fingering", "fingering herself", "fingering himself",
    "rubbing clit", "stroking cock", "touching herself", "touching himself",
    "using a dildo", "riding a dildo", "dildo in pussy", "dildo in ass",
    "anal insertion", "using a vibrator", "vibrator on clit", "vibrator in pussy",
    "using butt plug", "anal beads", "sitting on dildo",
    "spreading pussy", "spreading ass", "showing off", "posing provocatively",
    "self groping", "squeezing own breasts", "playing with nipples",
    "panties wedged between pussy, looking over her shoulder",
    "peeing while squatted", "standing pee", "spread legs pee",
    "orgasm", "squirting", "cumming", "ahegao from pleasure",
    "teasing pussy", "pulling panties aside", "lifting skirt to flash",
    "pinching own nipples", "grinding on pillow", "humping pillow",
    "sucking own fingers", "licking dildo", "inserting two fingers",
    "double penetration with toys", "riding sybian", "using wand vibrator",
    "clitoral stimulation", "wet pussy close-up", "glistening arousal"
]

_OLD_BASE_LOCATIONS = [
    "Random",
    "simple white background", "white background", "simple black background", "black background",
    "grey background", "blue background", "gradient background", "simple background",
    "photography studio", "bustling city street", "cyberpunk city at night", "luxury penthouse",
    "cozy bedroom", "bedroom", "messy bedroom", "luxury bedroom", "master bedroom",
    "modern kitchen", "kitchen", "kitchen counter", "bathroom", "shower stall", "bathtub",
    "luxury bathroom", "steam filled bathroom", "locker room", "locker room shower",
    "neon-lit club", "bar counter", "library", "cafe terrace", "classroom",
    "office cubicle", "office", "hospital room", "garage", "dungeon", "bdsm dungeon",
    "gym", "gymnasium", "yoga studio",
    "sci-fi spaceship interior", "space station corridor",
    "beach", "beach sunset", "private beach", "rocky beach", "dense forest",
    "forest", "flower garden", "garden", "abandoned warehouse", "rainy street", "street",
    "snowy mountain", "mountain", "desert dunes", "desert", "tropical jungle", "meadow with flowers",
    "onsen", "hot spring", "in a pool", "pool", "rooftop pool", "rooftop", "rooftop at night",
    "balcony", "autumn park", "cherry blossom grove", "love hotel", "tatami room",
    "public train", "subway car", "train platform", "outdoors", "indoors",
    "castle", "temple", "church", "dojo", "cave", "underwater", "stadium", "concert",
    "bar", "club", "nightclub", "strip club",
    "hotel room", "luxury hotel room", "motel room", "penthouse suite",
    "sauna", "jacuzzi", "hot tub",
    "night cityscape", "alleyway", "parking garage", "abandoned building", "bridge over river",
    "city at night", "city skyline", "tokyo street", "shibuya crossing",
    "amusement park", "ferris wheel", "changing room", "fitting room",
    "mirror selfie in bedroom", "in front of a large mirror", "window ledge",
    "car interior", "backseat of a car", "tent", "campsite"
]

LIGHTING = [
    "Random",
    "cinematic lighting", "soft lighting", "dramatic lighting", "studio lighting",
    "natural lighting", "golden hour", "blue hour", "neon lighting", "moody lighting",
    "rim lighting", "backlighting", "side lighting", "volumetric lighting",
    "god rays", "soft shadows", "hard shadows", "high contrast", "low key lighting",
    "high key lighting", "candlelight", "moonlight", "sunlight", "overcast",
    "warm lighting", "cool lighting", "colorful lighting", "pink lighting",
    "purple lighting", "red lighting", "green neon", "blue neon",
    "venetian blind shadows", "ring light", "firelight", "fluorescent lighting",
    "underwater caustics", "spotlight", "chiaroscuro", "sunset backlight",
    "window light", "dappled sunlight", "overhead lighting", "underlighting",
    "warm lamp light", "fairy lights", "streetlamp glow", "flash photography",
    "direct sunlight", "diffused daylight", "silhouette lighting", "bioluminescent glow",
    "amber glow", "cyberpunk neon", "softbox lighting", "bounce light"
]

CAMERAS = [
    "Random",
    "85mm portrait lens", "50mm lens", "35mm lens", "24mm wide angle",
    "100mm macro", "telephoto lens", "fisheye lens",
    "shot on film", "35mm film", "medium format", "large format",
    "shallow depth of field", "deep depth of field", "bokeh",
    "anamorphic lens", "vintage lens", "cinema camera",
    "28mm lens", "135mm portrait lens", "200mm telephoto", "polaroid instant film",
    "disposable camera", "smartphone candid", "kodak portra 400", "cinestill 800t",
    "tilt-shift lens", "helios 44-2 swirly bokeh", "leica rangefinder", "polaroid sx-70",
    "grainy 16mm film", "super 8 film", "digital mirrorless"
]

CAMERA_ANGLES = [
    "Random", "None",
    "eye level", "low angle", "high angle", "dutch angle", "bird's eye view",
    "worm's eye view", "from above", "from below", "over the shoulder",
    "pov", "first person view", "side view", "three-quarter view", "front view",
    "rear view", "profile view",
    "ground level", "hip level", "chest level", "mirror reflection",
    "doorway peeking", "angled from the side", "top-down flat lay", "tilted low angle"
]

SHOT_FRAMING = [
    "Random", "None",
    "close-up", "extreme close-up", "medium shot", "medium close-up",
    "cowboy shot", "full body", "wide shot", "extreme wide shot",
    "portrait", "headshot", "upper body", "lower body", "feet focus",
    "hands focus", "detail shot",
    "extreme long shot", "three-quarter shot", "chest-up", "waist-up",
    "thigh-up", "knee-up", "over-the-shoulder close-up"
]

COMPOSITIONS = [
    "Random", "None",
    "rule of thirds", "centered composition", "symmetrical", "leading lines",
    "frame within frame", "negative space", "dynamic composition",
    "static composition", "diagonal composition", "triangular composition",
    "golden ratio", "off-center composition", "foreground framing", "depth layering",
    "radial composition", "minimalist composition", "tightly framed", "silhouette composition",
    "candid off-guard framing", "panoramic framing", "asymmetrical balance"
]

# ---------------------------------------------------------------------------
# SEX ACTS, split by category (one dropdown each on the Master node).
# Short labels first, then detailed plain-language descriptions (Flux follows
# these far better than one-word acts). Detailed entries are
# (description, pony tags used instead in pony mode).
# ---------------------------------------------------------------------------

_K_NEUTRAL = ("two people are kissing passionately, tongues touching, bodies pressed together",
              "kissing, french kiss, tongue")
_K_NECK = ("one is kissing the other's neck while embracing from behind",
           "neck kissing, hug from behind")

# ----- lesbian -----
SEX_ACT_LESBIAN_SHORT = [
    "kissing", "lesbian kissing", "french kissing", "making out", "neck kissing", "kissing and groping",
    "cunnilingus", "oral sex", "sixty-nine", "fingering", "scissoring", "tribadism",
    "strap-on", "sex with dildo", "double-ended dildo", "using vibrator", "riding dildo",
    "mutual masturbation", "grinding", "groping breasts", "groping butt", "nipple sucking",
    "facesitting", "rimming", "spanking", "hair pulling", "teasing", "squirting", "orgasm",
    "bath sex", "public sex", "foot worship", "armpit licking", "navel licking",
    "nipple pinching", "breast smother", "thighjob", "pussy spreading", "oiled body slide",
    "afterglow",
]
SEX_ACT_LESBIAN_DETAILED = [
    _K_NEUTRAL, _K_NECK,
    ("two women are making out, kissing deeply with their hands in each other's hair",
     "yuri, kissing, french kiss"),
    ("two women are making out and groping each other's breasts and ass",
     "yuri, kissing, groping, grabbing another's breast, grabbing another's ass"),
    ("one woman is sucking on the other woman's nipple while squeezing her breast",
     "yuri, nipple sucking, breast sucking"),
    ("one woman is licking the other woman's nipples while fingering her",
     "yuri, nipple licking, fingering"),
    ("a woman is licking another woman's pussy, her face between her thighs",
     "cunnilingus, yuri, oral"),
    ("one woman is eating the other woman's pussy while the other woman holds her head against her",
     "cunnilingus, yuri, hand on head"),
    ("two women are in a sixty-nine position, faces between each other's thighs",
     "69, yuri, cunnilingus"),
    ("a woman is fingering another woman's pussy, two fingers inside her",
     "fingering, yuri, pussy"),
    ("one woman is rubbing the other woman's clit with her fingers while kissing her neck",
     "yuri, clitoral stimulation, neck kissing"),
    ("one woman is fingering the other woman from behind while holding her in her arms",
     "yuri, fingering, hug from behind"),
    ("two women are touching each other's pussies at the same time, lying side by side, kissing",
     "yuri, mutual masturbation, kissing"),
    ("two women are scissoring, their pussies pressed together, legs interlocked",
     "scissoring, yuri, tribadism"),
    ("one woman is grinding her pussy against the other woman's thigh, hands on her hips",
     "yuri, grinding, thigh straddling"),
    ("two women are sharing a double-ended dildo, facing each other with their legs spread and interlocked",
     "yuri, double dildo, spread legs"),
    ("a woman is using a strap-on to fuck another woman from behind",
     "strap-on, yuri, doggystyle"),
    ("one woman wearing a strap-on is fucking the other woman missionary style, the other woman's legs wrapped around her waist",
     "strap-on, yuri, missionary"),
    ("one woman is sitting on the other woman's face, facing her feet, while the other woman licks her pussy",
     "yuri, facesitting, cunnilingus"),
    ("one woman is spanking the other woman's ass while the other lies across her lap",
     "yuri, spanking, over lap"),
    ("one woman is massaging the other woman's breasts from behind while kissing her neck",
     "yuri, breast grab from behind, neck kissing"),
    ("two women are showering together, washing each other's bodies and kissing under the water",
     "yuri, shower, kissing, wet"),
]

# ----- gay (male/male) -----
SEX_ACT_GAY_SHORT = [
    "kissing", "french kissing", "deep kissing", "making out", "neck kissing", "kissing and groping",
    "fellatio", "blowjob", "deepthroat", "face fucking", "anal sex", "rimming", "sixty-nine",
    "handjob", "mutual masturbation", "frottage", "thigh job", "footjob", "creampie", "facial",
    "groping butt", "spanking", "hair pulling", "choking", "teasing", "public sex", "bath sex",
    "orgasm", "sex", "oral sex",
]
SEX_ACT_GAY_DETAILED = [
    _K_NEUTRAL, _K_NECK,
    ("two men are making out, kissing deeply while one holds the other's face",
     "yaoi, 2boys, kissing, french kiss"),
    ("two men are making out and groping each other's chest and ass",
     "yaoi, 2boys, kissing, groping"),
    ("one man is kneeling in front of the other man, sucking his cock, his lips wrapped around the shaft",
     "yaoi, fellatio, kneeling, oral"),
    ("one man is deepthroating the other man's cock, his nose pressed against his abdomen",
     "yaoi, deepthroat, fellatio"),
    ("one man is licking the shaft of the other man's cock while looking up at him",
     "yaoi, fellatio, licking penis, looking up"),
    ("two men are in a sixty-nine position, each with his face between the other's thighs",
     "yaoi, 69, fellatio"),
    ("one man is thrusting his cock into the other man's mouth, holding his head with both hands",
     "yaoi, irrumatio, face fucking, hand on head"),
    ("one man is fucking the other man from behind, gripping his hips, his cock deep inside his ass",
     "yaoi, anal, doggystyle, sex from behind"),
    ("one man is fucking the other man missionary style, the bottom man's legs over the top man's shoulders",
     "yaoi, anal, missionary, legs over shoulders"),
    ("one man is lying on his back while the other man rides his cock, hands on his chest",
     "yaoi, anal, cowgirl position, straddling"),
    ("two men are lying on their sides, one behind the other, holding him in his arms, his cock inside him",
     "yaoi, anal, spooning, hug from behind"),
    ("one man is licking the other man's asshole, his tongue pressed against it",
     "yaoi, anilingus, rimming"),
    ("two men are jerking off together, side by side, each stroking his own cock",
     "yaoi, masturbation, mutual masturbation"),
    ("one man is stroking the other man's cock with both hands, looking at it",
     "yaoi, handjob, penis"),
    ("two men are pressing their cocks together, rubbing against each other with their bodies pressed close",
     "yaoi, frottage, penis rubbing"),
    ("one man is cumming on the other man's chest, cum dripping down his skin",
     "yaoi, cum on chest, cum"),
    ("one man is cumming inside the other man's ass, cum dripping out of him",
     "yaoi, creampie, cum in ass, cum"),
    ("one man is spanking the other man's ass, leaving a red handprint on his skin",
     "yaoi, spanking, handprint"),
]

# ----- straight (man/woman) -----
SEX_ACT_STRAIGHT_SHORT = [
    "kissing", "french kissing", "deep kissing", "tongue kissing", "making out", "passionate kissing",
    "neck kissing", "kissing and groping", "kissing during sex",
    "sex", "vaginal sex", "anal sex", "oral sex", "fellatio", "blowjob", "cunnilingus", "sixty-nine",
    "deepthroat", "face fucking", "handjob", "paizuri", "titfuck", "titjob", "footjob", "thigh job",
    "frottage", "rimming", "fingering", "creampie", "facial", "teasing", "groping breasts",
    "groping butt", "public sex", "bath sex", "hair pulling", "choking", "spanking", "orgasm",
    "squirting", "sex with dildo", "using vibrator", "butt plug", "anal beads", "riding dildo",
    "fucking machine",
]
SEX_ACT_STRAIGHT_DETAILED = [
    _K_NEUTRAL, _K_NECK,
    ("a man and a woman are making out, kissing deeply while he holds her waist",
     "kissing, french kiss, hetero"),
    ("they are making out and groping each other's breasts and ass",
     "kissing, groping, grabbing another's breast, grabbing another's ass"),
    ("one is sucking on the other's nipple while squeezing her breast",
     "nipple sucking, breast sucking"),
    ("a man is going down on a woman, licking her pussy while she spreads her legs",
     "cunnilingus, oral, spread legs"),
    ("a woman is sucking a man's cock, her lips wrapped around the shaft",
     "fellatio, oral, penis"),
    ("a woman is deepthroating a man's cock, her nose pressed against his abdomen",
     "deepthroat, fellatio"),
    ("a woman is licking the shaft of a man's cock while looking up at him",
     "fellatio, licking penis, looking at viewer"),
    ("a woman is licking and sucking a man's balls while stroking his cock",
     "licking testicles, handjob, fellatio"),
    ("a woman and a man are in a sixty-nine position, each with their face between the other's thighs",
     "69, cunnilingus, fellatio"),
    ("a woman is sitting on a man's face while he licks her pussy",
     "facesitting, cunnilingus"),
    ("a man is licking a woman's asshole, his tongue pressed against it",
     "anilingus, rimming"),
    ("a man is thrusting his cock into a woman's mouth, her lips stretched around it",
     "irrumatio, face fucking, fellatio"),
    ("a man is penetrating a woman's pussy, his cock sliding in and out of her",
     "vaginal, penis, sex, penetration"),
    ("a man is fucking a woman from behind, gripping her hips, his cock deep inside her pussy",
     "doggystyle, sex from behind, vaginal"),
    ("a woman is riding a man's cock, hands on his chest, his cock inside her pussy",
     "cowgirl position, vaginal, girl on top"),
    ("a woman is riding a man in reverse with her back to him, his cock inside her",
     "reverse cowgirl position, vaginal"),
    ("a man is fucking a woman missionary style, her legs wrapped around his waist",
     "missionary, vaginal, legs around waist"),
    ("a man is penetrating a woman's asshole with his cock, her hands gripping the sheets",
     "anal, penis, sex"),
    ("a woman is stroking a man's cock with both hands, looking at it",
     "handjob, penis"),
    ("a woman is pressing her breasts around a man's cock and sliding them up and down",
     "paizuri, penis, breasts"),
    ("a man is cumming on a woman's face, cum dripping down her cheeks",
     "facial, cum on face, cum"),
    ("a man is cumming inside a woman's pussy, cum dripping out of her",
     "creampie, cum in pussy, cum"),
    ("a man is spanking a woman's ass, leaving a red handprint on her skin",
     "spanking, handprint, ass"),
]

# ----- threesome -----
SEX_ACT_THREESOME_SHORT = [
    "threesome", "ffm threesome", "mmf threesome", "fff threesome", "mmm threesome",
    "double penetration", "spitroast", "double blowjob", "double handjob", "sandwich position",
    "three-way kissing", "kissing and groping",
]
SEX_ACT_THREESOME_DETAILED = [
    ("two women are licking and sucking one man's cock together, tongues on either side of the shaft",
     "double fellatio, threesome, ffm"),
    ("a woman is being fucked by two men at once, one in her pussy and one in her asshole",
     "double penetration, threesome, mmf"),
    ("a woman is sucking one man's cock while another man fucks her from behind",
     "spitroast, fellatio, doggystyle, mmf"),
    ("a woman is kissing another woman while a man fucks one of them from behind",
     "threesome, ffm, kissing, doggystyle"),
    ("a man is lying on his back while one woman rides his cock and the other woman sits on his face",
     "threesome, ffm, cowgirl position, facesitting"),
    ("a man is fucking a woman missionary style while she licks the pussy of a second woman sitting over her face",
     "threesome, ffm, missionary, cunnilingus"),
    ("a woman is kneeling between two men, stroking both of their cocks, sucking one and then the other",
     "threesome, mmf, double handjob, fellatio"),
    ("a woman is kissing one man while stroking the cock of another man, both men pressed against her sides",
     "threesome, mmf, kissing, handjob"),
    ("a woman is sandwiched between two men, one fucking her from behind while the other holds her from the front and kisses her",
     "threesome, mmf, sandwich position, kissing"),
    ("three women are kissing and touching each other, their hands on each other's breasts and thighs",
     "threesome, fff, kissing, groping, yuri"),
    ("two women are licking a third woman's pussy and nipples at the same time while she lies on her back",
     "threesome, fff, cunnilingus, nipple licking, yuri"),
]

# ----- foursome -----
SEX_ACT_FOURSOME_SHORT = [
    "foursome", "ffmm foursome", "fffm foursome", "mmmf foursome", "orgy", "group sex",
    "gangbang", "bukkake", "daisy chain", "couples swapping", "four-way kissing",
]
SEX_ACT_FOURSOME_DETAILED = [
    ("two women are kneeling side by side sucking two men's cocks, the men standing in front of them",
     "foursome, ffmm, double fellatio, kneeling"),
    ("two couples are having sex side by side on the same bed, one woman riding her partner while the other woman is fucked from behind",
     "foursome, ffmm, cowgirl position, doggystyle"),
    ("a woman is being fucked from behind by one man while sucking another man's cock, and a second woman is kissing her and rubbing her clit",
     "foursome, mmff, spitroast, kissing, fingering"),
    ("three men are surrounding one woman, one fucking her pussy, one fucking her mouth, and one stroking his cock over her",
     "gangbang, mmmf, spitroast, handjob"),
    ("a woman is being double penetrated by two men while a second woman kisses her and plays with her breasts",
     "foursome, mmff, double penetration, kissing"),
    ("two men and two women are in a daisy chain, each person's face between another person's thighs in a circle",
     "foursome, daisy chain, oral, cunnilingus, fellatio"),
    ("four people are kissing and touching each other in a circle, hands on each other's bodies",
     "foursome, group, kissing, groping"),
    ("two women are licking each other in a sixty-nine position while two men fuck them from behind",
     "foursome, ffmm, 69, yuri, doggystyle"),
]

# ----- solo (single subject) -----
SEX_ACT_SOLO_SHORT = [
    "masturbation", "using vibrator", "riding dildo", "sex with dildo", "butt plug", "anal beads",
    "teasing", "squirting", "orgasm", "groping breasts",
    "peeing while squatted", "standing pee", "spread legs pee",
    "panties wedged between pussy, looking over her shoulder",
    "pussy spreading", "nipple pinching", "clit rubbing", "anal fingering", "afterglow",
]
SEX_ACT_SOLO_DETAILED = [
    ("a woman is masturbating, rubbing her clit with her fingers",
     "masturbation, female masturbation, fingering"),
    ("a woman is fingering herself with two fingers inside her pussy, legs spread",
     "fingering self, masturbation, spread legs"),
    ("a woman is pressing a vibrator against her clit, back arched",
     "vibrator, masturbation, arched back"),
    ("a woman looking back over her shoulder with panties wedged between her pussy lips",
     "panties, cameltoe, looking back, over shoulder"),
    ("a woman squatting low with her knees spread wide and peeing onto the floor, stream of urine clearly visible",
     "peeing, squatting, spread legs, puddle"),
    ("a woman standing with her legs parted and peeing, stream of urine flowing down between her thighs",
     "peeing, standing, puddle"),
    ("a woman lying back with her legs spread wide open and peeing, stream of urine flowing between her thighs",
     "peeing, spread legs, lying on back"),
]


def _act_dropdown(short, detailed):
    return ["None", "Random"] + list(short) + [d for d, _ in detailed]


SEX_ACTS_LESBIAN = _act_dropdown(SEX_ACT_LESBIAN_SHORT, SEX_ACT_LESBIAN_DETAILED)
SEX_ACTS_GAY = _act_dropdown(SEX_ACT_GAY_SHORT, SEX_ACT_GAY_DETAILED)
SEX_ACTS_STRAIGHT = _act_dropdown(SEX_ACT_STRAIGHT_SHORT, SEX_ACT_STRAIGHT_DETAILED)
SEX_ACTS_THREESOME = _act_dropdown(SEX_ACT_THREESOME_SHORT, SEX_ACT_THREESOME_DETAILED)
SEX_ACTS_FOURSOME = _act_dropdown(SEX_ACT_FOURSOME_SHORT, SEX_ACT_FOURSOME_DETAILED)
SEX_ACTS_SOLO = _act_dropdown(SEX_ACT_SOLO_SHORT, SEX_ACT_SOLO_DETAILED)

DETAILED_SEX_ACTS = []
for _grp in (SEX_ACT_LESBIAN_DETAILED, SEX_ACT_GAY_DETAILED, SEX_ACT_STRAIGHT_DETAILED,
             SEX_ACT_THREESOME_DETAILED, SEX_ACT_FOURSOME_DETAILED, SEX_ACT_SOLO_DETAILED):
    for _d in _grp:
        if _d[0] not in {x[0] for x in DETAILED_SEX_ACTS}:
            DETAILED_SEX_ACTS.append(_d)
DETAILED_SEX_ACT_NAMES = {d for d, _ in DETAILED_SEX_ACTS}
DETAILED_SEX_ACTS_PONY = {d: t for d, t in DETAILED_SEX_ACTS}
DETAILED_SEX_ACTS_PONY.update({
    "panties wedged between pussy, looking over her shoulder": "wedgie, panties aside, looking back, from behind",
    "peeing while squatted": "peeing, squatting, spread legs",
    "standing pee": "peeing, standing",
    "spread legs pee": "peeing, spread legs",
})

SEX_POSITIONS = [
    "None", "Random",
    "missionary", "doggy style", "cowgirl", "reverse cowgirl",
    "mating press", "standing sex", "spooning", "piledriver", "amazon position",
    "carried sex", "against wall", "facesitting", "prone bone",
    "legs over shoulders", "lotus position", "bridge position", "bent over",
    "standing doggy", "table edge sex", "side-by-side position",
    "full nelson", "folded", "legs up missionary", "sex from behind",
    "girl on top", "man on top", "pov sex", "pov cowgirl", "pov doggy",
    "lifting sex", "wall sex", "desk sex", "chair sex", "sofa sex", "bed sex",
    "against glass", "all fours sex", "ass up", "face down ass up"
]

# Detailed position descriptions: explicit about who is where, which way each body
# faces and what touches what (Flux follows this far better than one-word labels).
# Each entry: (description, pony tags used instead in pony mode).
DETAILED_SEX_POSITIONS = [
    # --- two women ---
    ("they are on a bed, two women positioned horizontally along the mattress, one lying on top of the other. The bottom woman is lying flat on her back, her entire back resting against the mattress, torso completely horizontal, shoulders flat against the bed, head resting on the pillow, face looking straight up toward the ceiling, chest facing upward, legs extended naturally along the mattress. The top woman is lying face down directly on top of her, her torso resting against the bottom woman's torso, chest-to-chest with their breasts pressed together, her hips resting on the bottom woman's hips, her legs extended along the bottom woman's legs, her head turned to one side and resting beside the bottom woman's head. The bottom woman's arms are wrapped around the top woman's back, the top woman's arms resting on the mattress on either side of the bottom woman's shoulders. Overhead camera angle, both bodies fully visible.",
     'yuri, lying on person, girl on top, chest to chest'),
    ("they are on a bed in a head-to-toe arrangement, two women with their bodies aligned in opposite directions. The bottom woman is lying flat on her back, her entire back resting against the mattress, shoulders flat against the bed, head on the pillow, face looking toward the ceiling, knees bent and legs spread apart. The top woman is on her hands and knees directly above her, facing the opposite direction, her knees on either side of the bottom woman's head and her hands planted on the mattress beside the bottom woman's hips. The top woman's face is lowered between the bottom woman's thighs, just above her pussy, while the bottom woman's face is directly beneath the top woman's pussy, so each woman's face is at the other's pussy. Side view, both bodies fully visible.",
     'yuri, 69, girl on top'),
    ("they are lying on their sides on a bed in a head-to-toe arrangement, two women with their bodies aligned in opposite directions. Each woman lies on her side, her back slightly curved, her head resting against the other woman's inner thigh, her face between the other woman's thighs, directly at her pussy. The upper leg of each woman is raised and bent, opening her thighs, while the lower leg stays extended along the mattress and her head rests on it. Each woman's arms are wrapped around the other woman's hips and thighs, holding her close. Side view, both bodies fully visible on the bed.",
     'yuri, 69, side-lying'),
    ("they are lying on their sides on a bed, two women, one lying directly behind the other, both facing the same direction. The front woman lies on her side with her back toward the other woman, her head on the pillow, her knees slightly bent, her top arm resting in front of her. The woman behind her lies on her side pressed against the front woman's back, her chest against the front woman's back, her hips against the front woman's ass, her knees bent in the same curve as the front woman's legs. She is holding the front woman in her arms, one arm under the front woman's neck and the other wrapped around her waist, her face resting against the front woman's shoulder. Side view, both bodies fully visible.",
     'yuri, spooning, hug from behind'),
    ("they are lying on their sides facing each other on a bed, two women, their bodies forming a mirrored pose. Each woman lies on her side with her torso upright against the mattress, her head resting on the pillow, her face turned toward the other woman, their breasts almost touching. Their legs are interlocked: the top leg of each woman is lifted and bent, passing over the other woman's lower leg, so their hips are pressed close together and their pussies are touching. Each woman has one arm wrapped around the other woman's back and the other arm resting along her side. Side view, both bodies fully visible.",
     'yuri, scissoring, tribadism'),
    ("they are lying face to face on a bed in a close embrace, two women lying on their sides. Each woman's head rests on the pillow, her forehead touching the other woman's forehead, her face tilted slightly toward the other woman. Their arms are wrapped around each other's backs, their chests pressed together with their breasts touching, their stomachs and hips against each other. Their legs are intertwined, each woman's thigh resting between the other woman's thighs, their feet crossed near the end of the bed. Side view, both bodies fully visible.",
     'yuri, hug, symmetrical docking, legs entwined'),
    ("they are on a bed, two women. The first woman is lying flat on her back, her entire back resting against the mattress, shoulders flat against the bed, head resting on the pillow, face turned toward the ceiling, her knees bent and her legs spread wide apart, her feet flat on the mattress. The second woman is kneeling on the mattress between her thighs, her upper body leaning forward, her hands resting on the first woman's inner thighs and holding them apart, her face lowered between the first woman's legs at her pussy. The first woman's chest faces upward and her arms rest on the pillow beside her head. Front camera angle at bed level, both bodies fully visible.",
     'yuri, cunnilingus, spread legs'),
    ("they are on a bed, two women. The bottom woman is lying flat on her back, her entire back resting against the mattress, shoulders flat against the bed, head resting on the pillow, face looking straight up toward the ceiling, her legs extended along the mattress. The second woman is kneeling above the bottom woman's face, facing forward toward the headboard, her knees on the mattress on either side of the bottom woman's head, her thighs framing the bottom woman's face, her pussy directly above the bottom woman's mouth. The top woman's hands are gripping the headboard to hold her balance, her back slightly arched. The bottom woman's hands rest on the top woman's thighs. Front view, both bodies fully visible.",
     'yuri, facesitting'),
    ("they are on a bed, two women. The first woman is on her hands and knees, her back arched, her ass raised, her palms flat on the mattress below her shoulders, her knees under her hips, her head lowered and turned slightly to look back over her shoulder. The second woman is kneeling directly behind her, upright, facing the first woman's back, her knees on either side of the first woman's legs, both of her hands gripping the first woman's hips. Her hips are pressed against the first woman's ass. Side view, both bodies fully visible.",
     'yuri, doggystyle, kneeling behind'),
    ("they are sitting facing each other on a bed, two women. The first woman sits upright on the mattress with her legs extended or crossed in front of her, her back straight, her hands resting on the second woman's waist. The second woman sits in her lap facing her, her knees on the mattress on either side of the first woman's hips, her thighs resting on the first woman's thighs, her torso upright. Their chests are pressed together, their arms wrapped around each other's necks and shoulders, their faces close together. Side view, both bodies fully visible.",
     'yuri, straddling, sitting on lap, face to face'),
    ("they are standing facing each other, two women, in a bedroom. The first woman stands with her back flat against the wall, her shoulders and hips touching the wall, her head tilted back slightly, one leg straight and the other knee bent, her foot against the wall. The second woman stands facing her, her body pressed against the first woman's body, her chest against the first woman's chest, one hand holding the first woman's waist and the other holding her thigh. Their faces are close together. Full body view from the front, both bodies fully visible.",
     'yuri, standing, against wall, thigh grab'),
    # --- woman and man ---
    ("they are on a bed, a woman and a man. The woman is lying flat on her back, her entire back resting against the mattress, shoulders flat against the bed, head resting on the pillow, face looking upward, her knees bent and her legs spread and wrapped around the man's waist. The man is lying on top of her facing her, supported on his straight arms with his hands planted on the mattress on either side of her shoulders, his chest above her chest, his hips between her thighs, his head lowered toward her face. Her arms are wrapped around his back. Side view, both bodies fully visible.",
     'missionary, legs around waist'),
    ('they are on a bed, a woman and a man. The woman is on her hands and knees, her back arched, her ass raised, her palms flat on the mattress below her shoulders, her knees under her hips, her head turned slightly to look back over her shoulder. The man is kneeling directly behind her, upright, facing her back, his knees on either side of her legs, both hands gripping her hips, his hips pressed against her ass. Side view, both bodies fully visible.',
     'doggystyle, from behind'),
    ('they are on a bed, a man and a woman. The man is lying flat on his back, his entire back resting against the mattress, shoulders flat against the bed, head on the pillow, face looking toward the ceiling, his legs extended along the mattress. The woman is straddling his hips, facing him, her knees on the mattress on either side of his waist, her torso upright or leaning slightly forward, her hands resting on his chest, her head tilted down toward his face. His hands are holding her hips. Side view, both bodies fully visible.',
     'cowgirl position, girl on top'),
    ('they are on a bed, a man and a woman. The man is lying flat on his back, his entire back resting against the mattress, shoulders flat against the bed, head on the pillow, face looking toward the ceiling, his legs extended along the mattress. The woman is straddling his hips with her back to him, facing his feet, her knees on the mattress on either side of his waist, her back arched, her ass toward his chest, her hands resting on his thighs, her head turned slightly back over her shoulder. His hands are gripping her hips. Side view, both bodies fully visible.',
     'reverse cowgirl position, girl on top'),
    ('they are lying on their sides on a bed, a man and a woman, both facing the same direction. The woman lies on her side with her back toward the man, her head on the pillow, her knees slightly bent. The man lies directly behind her on his side, his chest against her back, his hips against her ass, his knees bent in the same curve as hers. He is holding her in his arms, one arm under her neck and the other wrapped around her waist, his face resting against her shoulder. Side view, both bodies fully visible.',
     'spooning, hug from behind'),
    ("they are standing in a bedroom, a man and a woman. The woman stands with her back flat against the wall, her shoulders and hips touching the wall, her head tilted back slightly, one leg standing on the floor and the other leg lifted and wrapped around the man's waist. The man stands facing her, his body pressed against hers, his chest against her chest, one hand holding her raised thigh and the other hand on the wall beside her head. Their faces are close together. Full body view from the front, both bodies fully visible.",
     'standing sex, against wall, leg lift'),
    ("they are on a bed in a head-to-toe arrangement, a man and a woman with their bodies aligned in opposite directions. The man is lying flat on his back, his entire back resting against the mattress, shoulders flat against the bed, head on the pillow, his legs extended along the mattress. The woman is on her hands and knees directly above him, facing his feet, her knees on either side of his head and her hands on the mattress beside his hips. Her face is lowered above his cock while his face is directly beneath her pussy, so each is at the other's genitals. Side view, both bodies fully visible.",
     '69, girl on top'),
    ('they are on a bed, a man and a woman positioned horizontally along the mattress, the woman lying on top of the man. The man is lying flat on his back, his entire back resting against the mattress, torso completely horizontal, shoulders flat against the bed, head on the pillow, face looking straight up toward the ceiling, legs extended naturally along the mattress. The woman is lying face down directly on top of him, her torso resting against his torso, chest-to-chest, her hips on his hips, her legs extended along his legs, her head turned to one side and resting beside his neck. His arms are wrapped around her back. Overhead camera angle, both bodies fully visible.',
     'lying on person, girl on top, hug, chest to chest'),
]
DETAILED_SEX_POSITION_NAMES = {d for d, _ in DETAILED_SEX_POSITIONS}
DETAILED_SEX_POSITIONS_PONY = {d: t for d, t in DETAILED_SEX_POSITIONS}
SEX_POSITIONS += [d for d, _ in DETAILED_SEX_POSITIONS]

NSFW_MODIFIERS = [
    "nude", "naked", "topless", "bottomless", "nipples", "areolae", "pussy juice",
    "sweat", "tears", "blush", "ahegao", "rolling eyes", "tongue out", "drooling",
    "hard nipples", "detailed genitals", "uncensored",
    "messy hair", "heavy breathing",
    "wet skin", "oil on skin", "body glitter", "thigh squeeze",
    "visible panty line", "cameltoe", "underboob", "sideboob", "nip slip",
    "saliva", "string of saliva", "glistening skin", "sweaty skin",
    "spread pussy", "gaping", "pussy juice trail", "handprint on ass", "red marks on skin"
]

# Location groups (simplified)
LOCATION_GROUPS = {
    "indoor": [
        "cozy bedroom", "messy bedroom", "hotel room", "love hotel", "luxury penthouse",
        "bathroom", "shower stall", "luxury bathroom", "sauna", "locker room",
        "kitchen", "office", "classroom", "library", "dungeon", "gym"
    ],
    "outdoor": [
        "beach", "beach sunset", "forest", "dense forest", "garden", "flower garden",
        "city street", "rainy street", "rooftop", "balcony", "park", "mountain"
    ],
    "urban": [
        "cyberpunk city at night", "neon-lit club", "bar counter", "alleyway",
        "parking garage", "train platform", "subway car", "tokyo street", "shibuya crossing"
    ],
    "nature": [
        "beach", "forest", "dense forest", "flower garden", "meadow with flowers",
        "snowy mountain", "desert dunes", "tropical jungle", "cherry blossom grove"
    ]
}

LOCATION_POOL_OPTIONS = ["all"] + list(LOCATION_GROUPS.keys())

def _norm_tag(t):
    return t.strip().lower().replace("_", " ")

def _build_locations(base, groups):
    seen = set()
    result = []
    for item in base:
        key = _norm_tag(item)
        if key not in seen:
            seen.add(key)
            result.append(item)
    for group_items in groups.values():
        for item in group_items:
            key = _norm_tag(item)
            if key not in seen:
                seen.add(key)
                result.append(item)
    return result

LOCATIONS = _build_locations(_BASE_LOCATIONS, LOCATION_GROUPS)


# =============================================================================
# RESTORE FULL LISTS (curated JSON lists kept as _CURATED_* for the test node)
# =============================================================================
_CURATED_CLOTHING = [
    "Random", "None",
    "white ribbed bodysuit with high neck and chest cutout",
    "white ribbed bodysuit with cutout neckline and long sleeves",
    "see-through gray bodysuit / leotard, minimal coverage at hips",
    "grey one-piece dress, high neck choker style, sleeveless, tight fitting",
    "dark gray or black turtleneck sweater with white briefs",
    "one-piece bodysuit with lace-up front and metal eyelets, halter neck",
    "black hoodie with black thigh-high stockings",
    "grey tight t-shirt with low-cut neckline and black shorts",
    "black strappy bikini top and matching strappy bikini bottom with sheer black pantyhose",
    "metallic rose-gold / copper bodysuit, tight and reflective",
    "dark gray high-neck halter bodysuit, tight fitting with slight sheen",
    "light pink sequined / glittery strapless lingerie set",
    "pink lace bikini top and matching pink lace bikini bottoms with side ties and ruffles",
    "black strapless bralette with tie details and sheer black thigh-highs",
    "pink plastic bunny ears with ruffled pink choker",
    "bedding only (nude on sheets)",
    "nude", "completely naked"
]

_CURATED_POSES = [
    "Random", "None",
    "lying on stomach, knees bent, feet together near headboard, one arm extended forward",
    "lying on stomach, knees bent, one arm across chest, other arm extended, looking at viewer",
    "lying on stomach with thighs together, arms extended forward",
    "sitting on bed with legs spread wide, knees bent, hands resting on bed",
    "sitting on bed with legs spread wide, knees bent at 90 degrees, hands on the bed",
    "sitting on bed, one leg raised, wearing thigh-high garter",
    "sitting on bed, knees bent, one hand in hair, other hand on thigh",
    "sitting on bed with feet off the ground, hands placed over chest",
    "sitting on a fur rug, one leg bent near hips, other leg stretched out",
    "rear view looking back over the shoulder",
    "lying on back with legs raised high in the air",
    "lying on side, one leg stretched outward, looking at viewer",
    "standing facing the camera",
    "leaning against a wall",
    "on all fours looking back",
    "kneeling on the bed",
    "masturbating",
    "fingering herself",
    "using a dildo",
    "spreading her legs wide",
    "spreading her pussy",
    "presenting her ass"
]

_CURATED_LOCATIONS = [
    "Random", "None",
    "cozy bedroom with white tufted headboard and silver rhinestone trim, soft warm indoor lighting",
    "bedroom with cream-colored diamond-tufted headboard and decorative silver trim, warm side lighting",
    "bedroom with white tufted leather headboard, plush toys and artificial roses, soft ambient light",
    "bedroom interior with soft indoor lighting from front and above",
    "indoor bedroom with natural daylight from a window, soft shadows",
    "studio setting with soft frontal lighting and plain backdrop",
    "outdoors in a wooded area",
    "outdoor urban setting at night",
    "elevator interior with illuminated button panel",
    "indoor residential space with glass dining table and natural daylight",
    "outdoor garden area with brick wall and green bushes",
    "industrial setting with black pipes, yellow warning stripes and dramatic lighting",
    "luxury hotel room with large bed and warm lamps",
    "love hotel room with mirrored walls and pink lighting",
    "messy bedroom with rumpled sheets and soft window light",
    "photography studio with seamless white backdrop",
    "rooftop at night with city lights in the background",
    "bathroom with steam and soft vanity lighting",
    "locker room with wooden benches",
    "poolside with clear blue water and bright sunlight"
]

# Restore the full original lists for the main nodes
CLOTHING = _OLD_CLOTHING
FEMALE_CLOTHING = CLOTHING[:]
_POSE_ACT_BLOCKLIST = (
    "masturbat", "dildo", "finger", "vibrator", "butt plug", "fucking machine",
    "spreading her pussy", "spreading her ass", "presenting her pussy", "presenting her ass",
    "rubbing her clit", "riding a dildo", "sitting on a dildo", "anal insertion",
    "standing sex", "missionary", "doggy style", "cowgirl", "facesitting", "full nelson",
    "prone bone", "mating press", "on a fucking machine", "using a",
)
ALL_POSES = ["Random", "None"] + [
    p for p in _OLD_ALL_POSES
    if p not in ("Random", "None")
    and not any(b in p.lower() for b in _POSE_ACT_BLOCKLIST)
]

_BASE_LOCATIONS = _OLD_BASE_LOCATIONS
LOCATIONS = _build_locations(_BASE_LOCATIONS, LOCATION_GROUPS)

# Empty lists for the Female Test node (only Random + None)
TEST_CLOTHING = [
    'Random',
    'None',
    'Animal print bikini top, animal print bikini bottom, sun hat, necklace',
    'Animal print bikini top, bikini bottom',
    'Animal-themed, patterned top, patterned bikini bottom with paw prints, thigh-high socks with paw prints',
    'Beanie and a jacket',
    'Bikini',
    'Bikini and a matching dress',
    'Bikini and a wig',
    'Bikini and olive shorts',
    'Bikini and stockings',
    'Bikini and thigh-high boots',
    'Bikini and thigh-high socks',
    'Bikini and underwear',
    'Bikini bottom with bows',
    'Bikini bottoms with polka dots',
    'Bikini has thin straps and a drawstring at the bottom',
    'Bikini top and a choker necklace',
    'Bikini top and a frilly skirt',
    'Bikini top and bikini bottom',
    'Bikini top and bikini bottoms',
    'Bikini top and bottoms',
    'Bikini top and colorful shorts',
    'Bikini top and floral underwear',
    'Bikini top and high-heeled boots',
    'Bikini top and lace',
    'Bikini top and lace panties',
    'Bikini top and lace underwear',
    'Bikini top and leopard print bikini bottoms',
    'Bikini top and matching bikini bottoms',
    'Bikini top and matching bottoms',
    'Bikini top and matching shorts',
    'Bikini top and pants',
    'Bikini top and plaid shorts',
    'Bikini top and shorts',
    'Bikini top and shorts with stripes',
    'Bikini top and skirt',
    'Bikini top and stockings',
    'Bikini top and striped thigh-high socks',
    'Bikini top and thigh-high socks',
    'Bikini top and underwear',
    'Bikini top with a heart-shaped pendant necklace',
    'Bikini top with a knot design, bikini bottom, Leopard print headband, Bracelet on right wrist',
    'Bikini top with a studded belt and high-waisted jeans',
    'Bikini top with a tie at the front, bikini bottom with a high waist',
    'Bikini top with accents and a choker around her neck',
    'Bikini top with crosses',
    'Bikini top with heart patterns and shorts',
    'Bikini top with paw prints, a bikini bottom with paw prints',
    'Bikini top with polka dots and crosses',
    'Bikini top with thin straps',
    'Bikini top, a bikini bottom',
    'Bikini top, and floral patterned bikini bottom',
    'Bikini top, and striped bikini bottom',
    'Bikini top, bikini bottom',
    'Bikini top, bikini bottom, earrings, watch',
    'Bikini top, bikini bottom, hat, baseball cap, necklace, necklace with pendant',
    'Bikini top, bikini bottom, necklace, necklace, earrings, earrings, bracelet, bracelet',
    'Bikini top, bikini bottom, necklace, necklace, sunglasses, sunglasses, headband, headband',
    'Bikini top, necklace with pendant, braided hair accessory',
    'Bikini top, stripes bikini bottom',
    'Bikini with a bell necklace',
    'Bikini with a camouflage baseball cap',
    'Bikini with a lace bra',
    'Bikini with a plunging neckline and high-cut bottoms',
    'Bikini with devil wings and a cute',
    'Bikini with patterns is',
    'Bikini with paw print design, thigh-high stockings',
    'Bikini with thin straps and a unique design that resembles a fork',
    'Bikini with trim',
    'Blouse and lace lingerie with accents',
    'Blouse with a leopard print pattern',
    'Blouse with puffed sleeves and a corset',
    'Blouse with puffed sleeves and a hat with a pom-pom',
    'Body suit, lace thigh-highs',
    'Bodycon top, holes and lace-up design',
    'Bodysuit',
    'Bodysuit and a jacket',
    'Bodysuit and boots',
    'Bodysuit and high heels',
    'Bodysuit and stockings',
    'Bodysuit with a butterfly design',
    'Bodysuit with a cape',
    'Bodysuit with a cape and emblem',
    'Bodysuit with a cape and gloves',
    'Bodysuit with a cape and medallion',
    'Bodysuit with a choker and a necklace',
    'Bodysuit with a circular emblem on the chest',
    'Bodysuit with a cut-out design',
    'Bodysuit with a futuristic design',
    'Bodysuit with a medallion and cape',
    'Bodysuit with a plunging neckline',
    'Bodysuit with a shoulder piece and tassels',
    'Bodysuit with a zipper, leggings with large paw prints',
    'Bodysuit with accents',
    'Bodysuit with accents and a cape',
    'Bodysuit with accents and a hat',
    'Bodysuit with accents and a matching hat',
    'Bodysuit with arm sleeves',
    'Bodysuit with cape and accents',
    'Bodysuit with corset',
    'Bodysuit with cut-out details',
    'Bodysuit with emblem',
    'Bodysuit with gloves and a cape',
    'Bodysuit with gloves and a chain',
    'Bodysuit with gloves and arm bands',
    'Bodysuit with lace trim',
    'Bodysuit with long sleeves and accents',
    'Bodysuit with shorts and gloves',
    'Bodysuit with trim',
    'Bodysuit, stockings, headpiece, bunny ears, necklace, choker',
    'Bodysuit, tights, bracelet, bracelet, sandals, sandals with wooden soles',
    'Bra and bikini bottom with straps',
    'Bra and lace underwear',
    'Bra and thigh-high socks',
    'Bra and underwear',
    'Bra with intricate lace detailing and a matching thong with fringe and panels',
    'Bra with lace trim and pants',
    'Bra with patterned bikini bottom',
    'Bra with straps and buckles',
    'Bra, lace thong',
    'Braided hair wearing bunny ears and a bikini stands outdoors on a blank',
    'Brant bikini with a floral pattern',
    'Brant bikini with floral designs',
    'Brant color contrast between the bra and the dress',
    'Brant colors and patterns of the bikini',
    'Brant colors of her bikini and the mural',
    'Brant hair wearing an and heart-patterned bikini',
    'Button-down shirt top, bikini',
    'Button-up bodysuit and jeans',
    'Cat-themed outfit with stockings',
    'Choker around her neck and is wearing stockings',
    'Choker necklace and a bikini bottom',
    'Corset and gloves with a cat-like mask and a tail',
    'Corset and lace underwear',
    'Corset and matching fuzzy boots',
    'Corset and stockings',
    'Corset with a colorful',
    'Corset with accents',
    'Corset with and patterns',
    'Corset with and stripes',
    'Corset with buttons',
    'Corset with intricate lace detailing',
    'Corset with lace detailing',
    'Corset with laces',
    'Corset with pattern featuring police boxes',
    'Corset-style dress with lace details and a bow at the neckline',
    'Cow print bikini top and a choker necklace',
    'Cow print bikini, high-waisted',
    'Crochet bikini top, bikini bottom',
    'Crochet bralette, bikini bottom',
    'Crop top and a jacket over a dress',
    'Crop top and shorts',
    'Crop top and stockings',
    "Crop top and underwear with the text 'Eat Pussy It's Good For You' on th",
    'Crop top with a heart cutout',
    'Crop top with lace detailing',
    'Crop top with lace-up details and jeans',
    'Crop top with sleeves and stockings',
    'Crop top with thin straps, a matching skirt with a ruched waist, a small necklace, a bracelet on the left wrist',
    'Crop top, jeans, lace-up boots',
    'Crop top, leggings',
    'Crop top, mini skirt',
    'Crop top, pants, thigh-high boots',
    'Crop top, shorts, choker with multiple chains, tattoo on left arm',
    'Crop top, string bikini bottom',
    'Cropped hoodie, pants, thigh-high boots',
    'Cropped jacket, pants, boots',
    'Crossed over bikini top, SassyPanties embroidered logo',
    'Deep lace lingerie set',
    'Deep lace lingerie set with delicate floral embroidery and cups',
    'Dress and a heart-shaped pendant necklace',
    'Dress and polka dot tights',
    'Dress and stockings',
    'Dress and thigh-high stockings',
    'Dress with a choker necklace',
    'Dress with a corset-style top and a flared skirt',
    'Dress with a deep neckline and a overlay',
    'Dress with delicate lace details',
    "Dress with polka dots and X's on her chest",
    'Dress, necklace, bracelet, ring, earring',
    'Dress, shorts, lace thigh-high socks',
    'Dress, stockings with bows, high heels',
    'Dressed in a corset top with lace trim',
    'Feathered bodice and hem, tights stockings, shoes',
    'Floral bikini top, and floral bikini bottom, thigh-high stockings',
    'Floral lace top, lace bottom, lace stockings',
    'Form-fitting bodysuit with accents and star designs, Matching form-fitting pants with star designs',
    'Form-fitting, high-cut bodysuit with studded details, thigh-high stockings',
    'Form-fitting, strapless dress, stockings',
    'Form-fitting, with zipper details, thigh-high stockings with and accents',
    'Halter bikini top with thin straps and a delicate lace trim, bracelet on the left wrist, necklace with a small pendant',
    'Halter dress with a lace waistband',
    'Halter neck bikini top, high-waisted bikini bottom',
    'Halter top and platform high heels',
    'Halter top with a plaid skirt and thigh-high stockings',
    'Halter top with lace-up details and high-waisted pants',
    'Harness and stockings',
    'Harness with accents, stockings',
    'Heart-shaped bra and stockings',
    'Heart-shaped, stockings',
    'Heels and stockings',
    "Her lingerie with the word 'Cutie' on it",
    'High-neck top and pants with a chain necklace',
    'Hoodie and lace lingerie',
    'Hoodie with long sleeves, a bikini with floral patterns',
    'Jacket and bikini bottoms',
    'Jacket and leggings',
    'Jacket and the softness of the bedding',
    'Jacket with a hood, pants, boots',
    'Jacket with a lace bra peeking out from the front pocket',
    'Jacket with a zipper',
    'Jacket with fringes, pants, thigh-high boots',
    'Jacket with long sleeves, pants, thigh-high boots with high heels',
    'Jacket, boots',
    'Jacket, leggings, flat shoes',
    'Jacket, pants',
    'Jacket, pants, boots',
    'Jacket, pants, high-heeled boots',
    'Jacket, pants, knee-high boots',
    'Jacket, pants, thigh-high boots',
    'Jeans and a necklace',
    'Lace bikini top',
    'Lace bodysuit',
    'Lace bodysuit and matching panties',
    'Lace bodysuit and stockings',
    'Lace bodysuit and thigh-high stockings',
    'Lace bodysuit with a deep v-neck',
    'Lace bodysuit with accents',
    'Lace bodysuit with cut-out',
    'Lace bodysuit with cut-out details',
    'Lace bodysuit with floral patterns',
    'Lace bodysuit with intricate cut-out patterns and thin straps',
    'Lace bodysuit with short sleeves and a low neckline, lace stockings with thin straps, high-heeled shoes with ankle straps',
    'Lace bodysuit with sleeves',
    'Lace bodysuit with thin straps',
    'Lace bodysuit with thin straps and a low back',
    'Lace bodysuit with thin straps and a thong bottom',
    'Lace bodysuit, lace tights',
    'Lace bodysuit, thigh-high boots',
    'Lace bra and matching stockings',
    'Lace bra and stockings',
    'Lace bra and striped underwear',
    'Lace bra and tights',
    'Lace bra with bow details',
    'Lace bra with panels and intricate lace detailing',
    'Lace bra with thin straps, lace thong with panels',
    'Lace bra, a lace lingerie set',
    'Lace bra, chain, hoop, stone',
    'Lace bra, lace panties',
    'Lace bra, lace panties, thigh-high stockings',
    'Lace bra, lace shorts',
    'Lace bra, lace underwear',
    'Lace bralette, pleated shorts, heels, bracelet',
    'Lace corset and a necklace',
    'Lace corset and high heels',
    'Lace corset and stockings',
    'Lace corset and thigh-high boots',
    'Lace corset and underwear',
    'Lace corset with leopard print details',
    'Lace crop top and high-waisted shorts',
    'Lace crop top, with buttons and a bow',
    'Lace dress with a low-cut neckline and sleeves',
    'Lace dress with sleeves',
    'Lace garter belt and stockings',
    'Lace halter neck bodysuit',
    'Lace halter top, tank top',
    'Lace lingerie',
    'Lace lingerie and panties',
    'Lace lingerie and panties set',
    'Lace lingerie and stockings',
    'Lace lingerie laid out on a wooden floor',
    'Lace lingerie photography',
    'Lace lingerie set',
    'Lace lingerie set and panties set',
    'Lace lingerie set with',
    'Lace lingerie set with accents',
    'Lace lingerie set with delicate floral embroidery and cups',
    'Lace lingerie set with intricate lace trim',
    'Lace lingerie set with intricate lace trim and a soft',
    'Lace lingerie set with lace trim',
    'Lace lingerie set with lace trim and',
    'Lace lingerie set with skirt',
    'Lace lingerie set with straps',
    'Lace lingerie set with thin straps',
    'Lace lingerie set with thin straps and a delicate heart design on the back',
    'Lace lingerie with',
    'Lace lingerie with a bow',
    'Lace lingerie with a choker',
    'Lace lingerie with accents',
    'Lace lingerie with daisy pattern',
    'Lace lingerie with delicate floral embroidery',
    'Lace lingerie with delicate floral patterns',
    'Lace lingerie with fabric',
    'Lace lingerie with lace trim',
    'Lace lingerie with lace trim and',
    'Lace lingerie with thin straps, lace panties with thin straps, high-heeled shoes',
    'Lace lingerie, lace feminine',
    'Lace stockings and a small',
    'Lace stockings and has a playful',
    'Lace tank top, lace bottoms',
    'Lace thigh-high stockings',
    'Lace thigh-high stockings with thin straps',
    'Lace top and leggings',
    'Lace top and stockings with bows',
    'Lace top with accents and a choker',
    'Lace top, lace panties',
    'Lace top, pants',
    'Lace trim at the hem, stockings',
    'Lace underwear, shorts',
    'Lace-up bodysuit with cat ears and tail',
    'Leggings, purse, chain strap',
    'Leopard bikini top, leopard bikini bottom',
    'Leopard print bikini top, leopard print bikini bottom',
    'Leopard print bikini top, leopard print bikini bottom, sun hat, beach towel',
    'Leopard print bikini with a lace bra',
    'Leopard print strappy bikini, solid bikini',
    'Leopard print tank top with thin straps bikini top, low-rise bikini bottom',
    'Lingerie',
    'Lingerie and stockings',
    'Lingerie and the subtle textures of the skirt',
    'Lingerie and thigh-high boots',
    'Lingerie and thigh-high stockings',
    'Lingerie and wristbands',
    'Lingerie classic design with a fitted waistband and a soft',
    'Lingerie set',
    'Lingerie set and high heels',
    'Lingerie set with a halter neck and ruffled hem',
    'Lingerie set with a plunging neckline',
    'Lingerie set with cut-out details and suspenders',
    'Lingerie set with heart-shaped cutouts',
    'Lingerie set with lace trim',
    'Lingerie set with stockings',
    'Lingerie with floral lace details',
    'Lingerie with heart patterns',
    'Lingerie with lace and a bow',
    'Lingerie, skirt, thigh-high boots',
    'Long-sleeve shirt, pants, knee-high boots',
    'Long-sleeve top and leggings is shopping',
    'Long-sleeve top and pants stepping out of a car',
    'Long-sleeve top and stockings',
    'Long-sleeve top with a zipper, stockings',
    'Long-sleeve top, flared pants',
    'Long-sleeve top, jeans, belt, belt with buckle, necklace, necklace, watch, watch',
    'Long-sleeve top, shorts',
    'Long-sleeve top, tight pants, sneaker shoes, metal bracelet',
    'Long-sleeve, jeans, sandals',
    'Long-sleeved shirt, lace underwear',
    'Long-sleeved top, bikini bottom',
    'Long-sleeved, form-fitting top, necklace, simple, thin',
    'Mini dress, high heels, shoulder bag',
    'Multi-colored stripes bikini top, multi-colored stripes bikini bottom',
    'Off-the-shoulder long, puffed square, skirt',
    'Off-the-shoulder, lace trim, tight-fitting, high-waisted, belt, open-toe platform heels shoes',
    'One piece bikini top, one piece bikini bottom, chain, baseball cap',
    'One piece tank top, bikini bottom',
    'One-shoulder bikini top, bikini bottom',
    'One-shoulder with ruffled sleeves bikini style, flared',
    'Open back, cut-out design, shorts with cut-out design, thigh-high stockings with garters',
    'Outfit with a heart-shaped cutout',
    'Outfit with a high ponytail',
    'Panties feature intricate lace detailing on the waistband and sides',
    'Patterned bikini top, a patterned bikini bottom',
    'Patterned bikini top, patterned bikini bottom, thigh-high stockings',
    'Paw prints bikini top, paw prints bikini bottom',
    'Plaid bikini top, bikini bottom',
    'Polka dot blouse with a high neckline',
    'Polka dot top and shorts',
    'Possibly, form-fitting top, possibly tight, form-fitting bottom',
    'Ruffled sleeves, bikini bottoms',
    'Short sleeves, deep V-neck, thong, ankle boots, simple necklace',
    'Short-sleeve dress top, thigh-high stockings',
    'Short-sleeved t-shirt, leggings',
    'Short-sleeved, graphic design on the back, lace bottom',
    'Short-sleeved, textured dress, thigh-high boots',
    'Shorts applying a to her inner thigh',
    'Skirt and a matching top with lace details',
    'Skirt stands in a cluttered room with computer equipment and wires',
    'Skirt top, purse',
    'Skirt with thigh-high slit',
    'Sleeveless top with a ruffled neckline and a necklace',
    'Small floral lace top, small floral lace bottom',
    'Snake print halter neck bikini, snake print tied at sides bikini',
    'Spotted wrap dress, necklace, watch',
    'Stockings',
    'Stockings and',
    'Stockings and a choker necklace',
    'Stockings and a delicate necklace',
    'Stockings and a dress',
    'Stockings and a polka dot top',
    'Stockings and has a bracelet on her wrist',
    'Stockings and high heels',
    'Stockings and the overall aesthetic',
    'Stockings and underwear',
    'Stockings with trim',
    'Strapless bikini top, and striped bikini bottom',
    'Strapless bikini top, bikini bottom',
    'Strapless bikini top, bikini bottom with thin straps',
    'Strapless bikini top, stripes bottom',
    'Strapless bikini, abstract bikini',
    'Strapless bodysuit with a sweetheart neckline and a small bow on the left side, thigh-high stockings',
    'Strapless top and high-waisted shorts',
    'Strapless top, ruffled shorts, thigh-high stockings, high-heeled shoes',
    'Strapless top, shorts bottom',
    'Strappy bikini top and stockings',
    'Strappy bikini top, strappy bikini bottom',
    'Strappy lingerie set with stockings',
    'Striped dress helps another woman in a wedding dress adjust her corset',
    'Striped dress with a belt and stockings',
    'Striped jacket, leggings, sneakers with soles',
    'Striped v-neck top, jeans, sneakers',
    'Stripes baseball jersey, tight-fitting pants',
    'Stripes bikini top, stripes bikini bottom',
    'Sweater and stockings',
    'T-shirt with a cartoon character design and lace',
    'Tank top and a bright towel wrapped around her waist',
    'Tank top and a cap with a skull and crossbones design',
    'Tank top and a choker necklace',
    'Tank top and a delicate necklace',
    'Tank top and a delicate necklace with a pendant',
    'Tank top and a necklace',
    'Tank top and bikini bottom',
    'Tank top and jeans stands in a school locker room',
    'Tank top and lace shorts',
    'Tank top and pants',
    'Tank top and shorts',
    'Tank top with a heart-shaped pendant necklace',
    'Tank top with a lace panel',
    "Tank top with a Star Wars-themed graphic design featuring Darth Vader's helmet",
    'Tank top with and geometric patterns and shorts',
    'Tank top with colorful geometric shapes and underwear',
    'Tank top with lace trim',
    'Tank top with lace-up details top, simple chain',
    'Tank top, beaded necklace, dog tag necklace, bandana',
    'Tank top, mini skirt, crossbody bag',
    'Tank top, short skirt',
    'Tank top, skirt, lace ankle socks',
    'Tank top, thong underwear',
    'Thigh-high boots and a necklace',
    'Thigh-high stockings',
    'Thigh-high stockings and a choker necklace',
    'Thigh-high stockings and has a playful',
    'Thigh-high stockings is',
    'Thigh-high stockings with a diamond pattern',
    'Thong and stockings',
    'Thong bikini bottom with delicate lace trim',
    'Thong features delicate lace trim and a subtle floral design',
    'Thong features intricate lace detailing and a subtle floral pattern',
    'Thong lace overlay with delicate floral designs',
    'Thong underwear and stockings',
    'Tie front tie front bikini top, tie front tie front bikini bottom',
    'Tie-dye bikini top, bikini bottom',
    'Tie-dye one-piece swimsuit, bikini bottom',
    'Tied at the front with a strap, stripes bikini',
    'Top and a bikini bottom',
    'Top and a necklace',
    'Top and bikini bottoms',
    'Top and jeans',
    'Top and lace lingerie',
    'Top and lace thong',
    'Top and stockings',
    'Top with a key pendant necklace and handcuffs',
    'Top with a plaid skirt and thigh-high stockings',
    'Top with a subtle pattern and a floral skirt with and flowers',
    'Top with paint splatters and a skirt',
    'Top with pins and badges',
    'Top with studded shoulder straps',
    'Top, bottom',
    'Top, bottom, stockings, necklace',
    'Top, thong, thigh-high boots',
    'Triangle bikini top, triangle bikini bottom',
    'Turtleneck, mini dress',
    'Tutu and stockings',
    'Zip-up jacket, thigh-high, with straps, with accents',
    'Zipper, sleeves, bottom',
]

TEST_POSES = [
    'Random',
    'None',
    "one person is lying on top of the other, with their head resting on the other person's shoulder and their hand gently touching the other person's face",
    'lying on the sofa, propping up their head with one hand and resting their other hand on their chest, with their feet resting on the back of the sofa',
    'lying down with their head tilted back, and their mouth is open, revealing their tongue and teeth. A hand is holding a penis in front of their face',
    'sitting in the back seat of a car, wearing a white quilted tank top and a gold necklace, with a silver bracelet on her wrist, looking at the camera',
    'lying down, with their head tilted back and their mouth open, allowing a hand with red nail polish to insert a white object into their mouth',
    'sitting on the edge of a surface, with one arm resting on the surface and the other arm raised, showing the back of the head and shoulders',
    'sitting or lying down, with one arm raised and the other resting on their lap. They are wearing gold bracelets and have red nail polish',
    'posing with one arm raised, holding a bottle of sunscreen, wearing a navy blue baseball cap with a green frog graphic and yellow text',
    'standing, facing the camera, with one hand holding a stuffed animal with dog ears and a choker, and the other hand resting on the hip',
    'lying down on a towel, with one arm raised above their head and the other arm resting on the towel, wearing sunglasses on their head',
    'standing with their arms raised above their head, wearing the flannel shirt open and the top unbuttoned, revealing the midriff',
    'lying on their back with their head resting on the back of the chair, their arm raised to shield their face from the sun',
    'person lying on their side with one arm resting on their cheek and the other arm bent at the elbow, hand on their chin',
    'standing next to a person, both facing the camera, with the person in the foreground posing with one hand on their hip',
    'lying on a towel, propped up on one elbow, with one hand resting on the towel and the other hand resting on the beach',
    'sitting on the floor with their legs spread wide, hands resting on their thighs, and feet positioned in front of them',
    'standing with one arm raised, holding the hem of the dress, and the other arm bent at the elbow, resting on the table',
    'standing and facing the camera, with a slight smile on their face. They have their hair down and are wearing glasses',
    "a hand with gold nail polish is holding the person's lips, with the word 'bodyliketeen' tattooed on the ring finger",
    'posing with one arm resting on a wooden post and the other arm holding onto the chain, looking slightly to the side',
    'taking a selfie, standing by the water, with one arm raised and hand on the head, wearing sunglasses and a necklace',
    'lying on their stomach on a white, fluffy surface, with their legs bent and feet raised, wearing high-heeled shoes',
    'person lying down with their head tilted back, mouth open, and hands holding a glass or container near their mouth',
    'sitting on the sand with one leg bent and the other extended, hands on the head, and a beer bottle in front of her',
    'person lying on bed with one arm raised and hand on head, wearing black leather top and bottom with chain details',
    'standing with their back to the camera, holding their hand up to their chest, showing their white manicured nails',
    'lying down with their head resting on a white towel, and their mouth is open as if they are about to take a bite',
    'lying down, with their head tilted back and eyes closed, and their mouth slightly open, allowing a hand to enter',
    'standing with one arm extended to the side and the other arm bent at the elbow, with the hand resting on the hip',
    'lying on their back with their legs bent and arms resting on the bed, one hand holding a small, decorative item',
    'sitting in a chair with one arm resting on the armrest and the other arm bent with the hand resting on the knee',
    'standing with one arm raised, holding a stuffed animal, and the other arm bent at the elbow, resting on the hip',
    'person leaning against a wall, partially obscured by a plant, with one arm raised and hand resting on the wall',
    'posing in front of the mirror, holding the edge of the door with one hand and touching her face with the other',
    'sitting on the sand with one knee bent and the other leg extended in front of her, hands resting on her thighs',
    'standing with one arm raised, holding a plush toy, and the other arm bent at the elbow, holding a small object',
    'kneeling on the floor, with one knee bent and the other leg extended, and their hands resting on their thighs',
    'lying down, topless, with their arms raised above their head, showing their upper body and part of their legs',
    'standing, posing with one hand on the wall, one arm bent at the elbow, and the other arm extended to the side',
    'sitting in a lawn chair, leaning back with one arm resting on the chair and the other arm raised to the head',
    'leaning on the wooden fence with one arm extended and the other resting on the fence, smiling at the camera',
    'sitting on the floor with one leg bent and the other leg extended, holding the top of the bra with one hand',
    'standing in front of a mirror, holding the top of their dress with one hand, looking directly at the camera',
    'person standing with one hand on a wooden post and the other hand chained to the post, looking to the side',
    'person lying down, hands resting on the abdomen, wearing lingerie and black underwear with a diamond ring',
    'person1 is kissing person2 on the cheek, both are standing with their legs spread wide, facing each other',
    'sitting on the bed, leaning forward with one arm resting on the bed, and the other arm holding the camera',
    'sitting on the couch, with their arms resting on their lap, and their body is slightly turned to the side',
    'lying down with their legs bent and hands resting on their thighs, with one hand placed on their stomach',
    'posing with one hand on hip and the other arm draped over the shoulder of the cape, legs slightly apart',
    'sitting on the bed with their legs spread, leaning slightly forward, and looking directly at the camera',
    'lying on their back in the pool, with their legs slightly bent and their arms resting on the pool edge',
    'posing on the edge of a fountain, leaning back with one arm extended and the other resting on the edge',
    'sitting on a brown leather couch with white fur cushions, hands resting on thighs, knees slightly bent',
    'standing with one hand on their hip and the other hand slightly raised, looking directly at the camera',
    'squatting with one knee on the floor and the other leg bent, leaning forward with hands on the floor',
    'lying down on a towel, shielding their eyes with one hand, with braided hair and a necklace visible',
    'lying on their back with their legs slightly bent and their hands clasped together in front of them',
    'sitting on a lounge chair, resting one arm on the back of the chair, and looking towards the camera',
    'standing with one arm extended forward and the other bent at the elbow, facing slightly to the left',
    'standing with one arm on a wooden post, chain linked to the other arm, looking slightly to the side',
    'posing with one hand on the hip and the other arm extended, wearing a blue bandana around the neck',
    'standing, facing away from the camera, with one hand on the shoulder and the other hand on the hip',
    'lying down with their legs bent and their body slightly turned to the side, showcasing the outfit',
    'sitting on the edge of a couch, resting her chin on her hand, with one leg crossed over the other',
    'holding a pink, heart-shaped object in front of their face with both hands, covering their mouth',
    'lying down with their arms resting on their legs, and their hands are positioned on their thighs',
    'lying on a checkered blanket, with their back facing the camera and their legs bent at the knees',
    'sitting on a wooden bench, one leg bent and hand resting on the bench, looking over the shoulder',
    'standing in shallow water with one hand raised and the other arm bent, wearing large white wings',
    'standing next to each other, smiling, and one of them is holding a rope or strap around her neck',
    'lying down with their head resting on a towel, and their body is partially covered by the towel',
    'lying on their back with their legs slightly bent and the pink object placed between their legs',
    'sitting on the bed with one leg bent and the other extended, holding a small object in her hand',
    'sitting with their legs spread, holding a cotton swab in their hand, and their feet are visible',
    'sitting, with one hand on the thigh and the other hand resting on the knee, tongue sticking out',
    'standing with one hand on the hip and the other holding a rifle with a scope, facing the camera',
    'standing with one hand on their shoulder and the other hand on their hip, posing for the camera',
    'kneeling with one knee on the floor and the other leg bent, hands reaching towards the cabinet',
    'posing with one hand on the ground and the other hand holding the skirt, smiling at the camera',
    'posing with one hand raised and the other extended, wearing gloves and a costume with cat ears',
    "sitting in the driver's seat, with their back against the seat and their legs extended forward",
    'sitting on the ground with one leg bent and the other leg extended, arms raised above the head',
    'sitting on a wooden bench, leaning on the backrest, smiling, and resting one arm on the bench',
    'sitting on the edge of the chair, hands resting on the armrests, looking slightly to the side',
    'sitting on the floor with one leg bent and the other extended, holding the hair with one hand',
    'standing in a doorway, one arm raised above the head, the other arm resting on the door frame',
    "standing side by side, one person has their arm around the other's shoulder, both are smiling",
    'standing with their arms outstretched, one arm above their head and the other arm to the side',
    "the person's legs are crossed and resting on the blanket, with their feet touching each other",
    'lying down with their head resting on their hand and their other hand resting on their chest',
    'standing in a bathroom, facing away from the camera, with their arms raised above their head',
    'standing with one hand on the hip and the other hand resting on the hip, legs slightly apart',
    'standing with their back to the camera, leaning on a wooden post with a chain attached to it',
    'posing with one hand on the wall and the other hand on the hip, facing away from the camera',
    'person lying on their back with their legs raised in the air, arms resting on their thighs',
    'posing for a selfie, holding the camera with one hand and adjusting the top with the other',
    'sitting on a stack of water bottles, leaning back with one arm resting on the bottle stack',
    'sitting on a wooden stool with one hand resting on the stool and the other hand on her hip',
    'sitting on the blanket with one leg crossed over the other, looking directly at the camera',
    'sitting with one leg bent and the other leg stretched out, holding a Hello Kitty plush toy',
    'standing, facing the camera, with one hand on the face and the other arm bent at the elbow',
    'lying on their back with their legs slightly bent and their hand resting on their stomach',
    'person lying down with one arm raised, hand resting on the other arm, sticking out tongue',
    'posing with one arm bent and hand resting on the shoulder, looking directly at the camera',
    'standing in a relaxed pose, facing the camera directly, with a slight smile on their face',
    'standing in front of a mirror, facing away from the camera, with their back to the viewer',
    'standing on bed, leaning forward with one hand on the bed, looking directly at the camera',
    'standing with back to the camera, legs slightly apart, wearing high heels with pink soles',
    'posing with one arm raised and the other arm bent at the elbow, leaning against the wall',
    'standing in front of a mirror, taking a selfie, wearing a leopard print bikini, barefoot',
    'lying down with one arm resting on their stomach and the other arm extended to the side',
    'sitting on the floor with legs spread, hands resting on the floor, and head tilted back',
    'standing with one arm raised, holding their hair up, and looking directly at the camera',
    'sitting at a table with a glass of water, hands clasped together in front of her chest',
    'sitting on a toilet, hands on the back of the head, feet visible with blue nail polish',
    'standing with their arms raised above their head, showcasing their upper body and back',
    'leaning slightly to the side, with their hand holding a small object near their mouth',
    'sitting in the shallow water with one leg bent and the other foot resting on the sand',
    'sitting on the bed, leaning back with one leg bent and the other leg extended forward',
    'sitting on the bed, one arm raised above the head, showing off the outfit and tattoos',
    'sitting with one leg crossed over the other, smiling, and resting her arm on her knee',
    'standing, posing with one hand on the hip and the other arm raised, touching the hair',
    'lying down, with their legs spread wide, and one hand is resting on their lower back',
    'lying on her side, arms resting on her stomach, head tilted to the side, eyes closed',
    'lying on their side, with their head resting on the bed and their body slightly bent',
    'sitting on a stool, one leg bent, hand touching hair, other hand resting on the knee',
    'sitting on the floor, one leg bent, the other extended, arm raised to touch the hair',
    'standing, facing the camera, with one hand on the hip and the other holding the knee',
    'leaning back on the couch, smiling, and holding the top of their head with one hand',
    'posing with one hand holding their chin and the other hand holding their tongue out',
    'standing in front of a mirror, leaning slightly forward, arms resting on the mirror',
    'standing with one hand on hip and the other arm raised, facing away from the camera',
    'leaning on a stone wall with one hand on the wall and the other resting on her hip',
    'person leaning on a wooden post, hands bound behind their back, looking distressed',
    'sitting on a couch, one arm resting on the armrest, the other arm extended outward',
    'sitting on the floor with their legs extended, holding a knife in their right hand',
    "standing side by side, facing the camera, with one arm around the other's shoulder",
    'standing with their back to the camera, wearing cat ears and a cat-themed swimsuit',
    "standing, leaning on a counter, showing the back of the person's legs and buttocks",
    'Standing in front of a sink',
    'Sitting at a desk',
    'Standing',
    'Sitting in front of a computer monitor',
    'Lying on their back',
    'Posing seductively',
    'Sitting on a bed',
    'Posing against a plain white wall with one hand on her hip and the other near her face',
    'Standing in an office setting with a wooden cabinet and a whiteboard in the background',
    'Standing in a casual outdoor setting with a wooden table and a colorful tablecloth',
    'Lying on a bed with a stuffed animal and purple string lights in the background',
    'Standing in a crowded outdoor setting with a miller lite sign in the background',
    'Standing on a balcony with a tropical backdrop of palm leaves and lush greenery',
    'Standing in a kitchen with a tiled floor and a white cabinet in the background',
    'Lying on a bed',
    'Standing next to a car in a desert-like setting with a mountainous background',
    'Standing in a doorway',
    'Standing in front of a clothing store with various garments hanging on racks',
    'Standing on a wooden deck overlooking a serene lake surrounded by bare trees',
    'Standing in a library setting with bookshelves and a sign in the background',
    'Standing on a brick sidewalk with a blue sky and greenery in the background',
    'Sitting on a kitchen counter with a plate of cake topped with strawberries',
    'Lying on a bed with purple fairy lights and a plush toy in the background',
    'Posing confidently in front of a backdrop with \"la mole convention\" logos',
    'Standing in a kitchen with a light-colored backsplash and wooden cabinets',
    'Standing on a balcony with a turquoise umbrella and a wicker chair nearby',
    'Standing on a porch with a yellow house and green trees in the background',
    'Lying on a bed with a black and white blanket featuring cartoon penguins',
    'Lying on a bed with a plush toy and pink string lights in the background',
    'Lying on a bed with plush toys and a decorative mirror in the background',
    'Lying on a blue fluffy couch with purple string lights in the background',
    'Standing in a kitchen with a tiled floor and cabinets in the background',
    'Lying on a grassy outdoor setting with green foliage in the background',
    'Sitting on a bed with purple and white string lights in the background',
    'Posing in a relaxed and confident manner against a neutral background',
    'Posing outdoors in a lush garden setting with palm trees and greenery',
    'Standing in a clothing store with a young girl in a blue floral skirt',
    'Standing outdoors in a parking lot',
    'Sitting on the floor',
    'Standing outside a colorful store with a neon sign in the background',
    'Standing in a crowded outdoor setting with people in the background',
    'Standing in a sunny outdoor setting with greenery in the background',
    'Standing on a wooden deck with a tropical setting in the background',
    'Sitting on a bed with a view of a cityscape through a large window',
    'Posing confidently in a relaxed indoor setting with soft lighting',
    'Posing with one hand on her chest and the other touching her hair',
    'Posing with one hand on her head and the other resting on her hip',
    'Sitting in a car',
    'Standing in a cluttered bedroom with a ceiling fan above her head',
    'Standing in a library with a bookshelf filled with colorful books',
    'Sitting on a bed with a lamp and a pink pillow in the background',
    'Sitting on a stone path in a garden filled with colorful flowers',
    'Standing in a store with various clothing items hanging on racks',
    'Standing on a tiled platform with a glass door in the background',
    'Lying on a bed with a black and white pillow and a pink blanket',
    'On her back and is holding a blue water bottle in her left hand',
    'Sitting in a gaming chair with a pink keyboard in front of them',
    'Standing in a sunlit room with a potted plant in the background',
    'Standing in a well-lit room with a wooden ceiling and a mirror',
    'Standing on a balcony with lush green plants in the background',
    'Standing on a sidewalk with a road and trees in the background',
    'Leaning against a bathroom wall with one arm extended upwards',
    'Lying on a patterned bed with her arms crossed over her chest',
    'Lying on a wooden floor with a blue blanket in the background',
    'Sitting on a black couch with a heart-shaped pendant necklace',
    'Standing in front of a closet with clothes hanging on hangers',
    'Standing outdoors in a garden with greenery and a wooden deck',
    'Sitting on a bed with purple string lights in the background',
    'Sitting on a pink fluffy surface with angel wings behind her',
    'Standing in a lush garden with colorful flowers and greenery',
    'Kneeling',
    'Lying on a bed with a colorful cat-shaped pillow behind her',
    'Lying on a black velvet blanket in front of a lit fireplace',
    'Lying on her back with her legs bent and feet up in the air',
    'Posing on a bed with purple string lights in the background',
    'Sitting on a bed with purple fairy lights in the background',
    'Sitting on a couch',
    'Sitting on a cozy bed with plush pillows and a soft blanket',
    'Standing in a garden with trees and a car in the background',
    'Sitting on a cushioned chair',
    'Standing in a garden with green foliage and purple flowers',
    'Standing in front of a bookshelf filled with various books',
    'Lying on a bed with blue pillows featuring whale patterns',
    'Standing in an office setting',
    'Sitting in a black leather chair',
    'Sitting',
    'Sitting on a black leather couch',
    'Sitting on a chair',
    'Standing on a stone path next to a pool',
    'Posing confidently',
    'Sitting on a black office chair',
    'Sitting on a metal chair',
    'Sitting on a striped armchair',
    'Standing with her arms raised above her head in an office setting',
    'Standing in front of a large inflatable dinosaur',
    'Sitting on a red couch',
    'Sitting in a room with a sewing machine and various items on the wall behind her',
    'Standing in a bedroom',
    'Standing next to a woman in a grey and red superhero costume with a military hat',
    'Standing in a snowy outdoor setting with sunlight casting shadows on the ground',
    'Standing in front of a modern glass building with a cityscape in the background',
    'Lying on a bed with her arms behind her head and one hand resting on her thigh',
    'Posing seductively on a black leather stool against a plain light-colored wall',
    'Standing in a bathroom',
    'Standing in a softly lit room',
    'Standing next to another woman in a grey and red costume with a hat and gloves',
    'Standing outdoors in a grassy area with trees and a lamppost in the background',
    'Leaning against a purple door with a snowboard and pom-poms in the background',
    'Standing in front of a mirror with various lingerie items hanging on the wall',
    'Standing indoors in a room',
    'Standing on a sandy beach',
    'Lying on a wooden floor',
    'Standing in a rustic kitchen with wooden cabinets and a white lattice window',
    'Standing in front of a green door with a hairbrush and jewelry hanging on it',
    'Kneeling on a wooden floor',
    'Sitting on a blue chair',
    'Sitting on a brown leather couch',
    'Standing in a hallway',
    'Standing indoors',
    'Lying on a brown couch wearing a red velvet bikini top and matching shorts',
    'Posing confidently with one hand on her hip and the other touching her hip',
    'Standing in a bathroom with tiled walls and a towel rack in the background',
    'Standing in front of glass window with Las Vegas skyline in the background',
    'Standing in a room',
    'Standing in front of a mirror with various beauty products on the counter',
    'Standing on a rocky beach with a natural rock formation in the background',
    'Leaning forward with her hands on her knees in a bedroom with teal walls',
    'Posing with one arm resting on her cheek and the other bent at the elbow',
    'Sitting on a bed with a striped blanket and a red wall in the background',
    'Standing in a bathroom with a tiled floor and a toilet in the background',
    'Standing in a hotel room with a door and a safety sign in the background',
]

TEST_LOCATIONS = [
    'Random',
    'None',
    'bedroom with a beige headboard, a bed with a white comforter, and a yellow pillow. There is a lamp with a white lampshade in the background',
    'a room with a wooden floor, a bed with a wooden headboard, and some furniture and shoes visible in the background',
    'indoor setting, possibly a bedroom or dressing room, with a white door and a chalkboard with writing on the wall',
    "outside a building with a brick facade and a sign that reads 'PAYROLL OFFICE BENEFITS OF EMPLOYMENT SERVICES'",
    'the setting appears to be indoors, with a white wall and a window with a blue light visible in the background',
    'a room with a blue framed mirror, a white wall, a framed picture, and a woven basket with a decorative item',
    'in a bedroom with a bed, a dresser, and a mirror. There is a poster on the wall and a lamp on the dresser',
    'bedroom with a television mounted on the wall, a coffee maker, and a sink visible in the background',
    'a living room with a blue sofa, framed paintings on the wall, and a window with a view of a sunset',
    'indoor setting, possibly a bedroom or living room, with a bed and a lamp visible in the background',
    'indoor, likely a bathroom or dressing room, with a door and a towel rack visible in the background',
    'sitting on a couch or a similar seating surface, with a window or a door visible in the background',
    'outdoor, possibly a backyard or patio area with a view of the ocean and a house in the background',
    'indoors, in a dimly lit room with a dark-colored couch and some colorful items in the background',
    "a room with a round mirror, a framed picture on the wall, and a hat with the word 'hello' on it",
    'the setting appears to be a bedroom or a bathroom, with a ceiling fan visible in the background',
    'indoor, possibly a store or a mall, with a reflective surface and a red sign in the background',
    'beige walls, white baseboard, wooden floor, carpeted floor, kitchen visible in the background',
    'indoor setting with green metal railings, trees, and a building with a flag in the background',
    'grassy area with fallen leaves, surrounded by bushes and trees, possibly in a park or garden',
    'interior: black leather seats, window: open, outside: house with white siding and brown roof',
    'in a bathroom, as indicated by the tiled floor and the presence of a sink in the background',
    'an indoor setting with a ceiling fan and a wall with a patterned design in the background',
    'an indoor setting with white walls and a white floor, possibly a living room or a bedroom',
    'the scene is set in a bathroom with a white towel rack and a white door in the background',
    'the setting appears to be a bedroom with a bed and various stuffed toys in the background',
    'indoor setting with colorful decorations on the wall and a television in the background',
    'indoor room with shelves filled with various items, including plush toys and figurines',
    'indoor room with shelves filled with various items, including stuffed animals and toys',
    'indoor, modern design with bright lighting, various shops and people in the background',
    'bedroom with a ceiling fan, a bed with a dark headboard, and a door in the background',
    'seats: back seat, color: beige, seat belt: gray, window: open, view: greenery outside',
    'an outdoor setting with a clear blue sky, trees in the background, and a red surface',
    'indoor setting with wooden ceiling and pink walls, hanging hammock in the background',
    'indoor, with a textured beige wall and a soft, quilted pink pillow in the background',
    'indoor, possibly a living room or a similar space with a window and some furniture',
    'living room with a white couch, colorful cushions, and framed pictures on the wall',
    'a room with shelves containing various items, a door, and a bed in the background',
    'indoor, with a framed picture and a shelf with decorative items in the background',
    'in a living room with a lamp, a vase with flowers, and a chair in the background',
    'indoor setting with modern decor, including a white couch and geometric wall art',
    'indoors, standing in a room with a white ceiling and a window with a white frame',
    'inside a car, with the car parked in a driveway surrounded by greenery and trees',
    'in a bathroom, as indicated by the tiled wall and the presence of a towel rack',
    'outdoor setting with blue portable restrooms and a building in the background',
    'indoor public space with a railing, possibly a theme park or a similar venue',
    'outdoor, possibly near a building with a window and a tree in the background',
    'outdoor, with a view of a house and trees under a blue sky with white clouds',
    'the scene appears to be indoors, possibly in a bathroom or a similar setting',
    'bed with wooden headboard, white pillows, and a window with a view of trees',
    'the scene appears to be indoors, possibly in a bedroom or a private setting',
    'the setting appears to be indoors, possibly in a bedroom or a private space',
    'bedroom with wooden floor, mirror, and a bed with a white and gray blanket',
    'indoors, in a room with a dark-colored bed frame visible in the background',
    'indoor room with a bed, a shelf with items, and a plant in the foreground',
    'indoor setting with a red structure and yellow elements in the background',
    'the scene appears to be indoors, possibly in a bedroom or private setting',
    'a bedroom with a bed, a window with a curtain, and a wall with a drawing',
    'beach chair: beige, position: sitting, background: other people lounging',
    'indoor setting with white walls and a window with a view of the outdoors',
    "inside a vehicle, with a view of the car's interior and exterior visible",
    'outdoor area with a water slide and a wooden structure in the background',
    'a bedroom with a wooden floor, a white door, and a dresser with drawers',
    'a sandy beach with rocky outcrops and crashing waves in the background',
    'bed with a brown bedspread, wooden door, and some clothes on the floor',
    'a bedroom with a vanity table, a mirror, and a bed in the background',
    'bed with a black headboard and a blue storage unit in the background',
    'in a living room with a blue wall, a white cabinet, and a television',
    'indoor setting with blue background featuring yellow and blue shapes',
    'a bedroom with a bed, a nightstand, and framed pictures on the wall',
    'a bathroom with a floral-patterned shower curtain and a white door',
    'a room with a painting on the wall, a mirror, and a shower curtain',
    'bedroom with a television, stuffed animal, and a clock on the wall',
    'indoor setting with a carpeted floor and a chair in the background',
    'mirror selfie in a room with white walls and a black-framed mirror',
    'outdoor setting with a water slide and pool area in the background',
    'in a kitchen, with a table and cabinets visible in the background',
    'a hotel room with a desk, mirror, and framed artwork on the wall',
    'indoor, with white walls and a kitchen visible in the background',
    'outdoor, modern building with glass windows, blurred background',
    'indoor event with people walking and banners in the background',
    'outdoor setting with greenery and a building in the background',
    'in a bedroom with a bed and pillows visible in the background',
    'indoor setting with a bed and various items in the background',
    'lying on a bed with a white headboard and light-colored walls',
    'outdoor seating area with a fence and trees in the background',
    'outdoor setting with greenery and buildings in the background',
    'a bedroom with a bed, a lamp, and various items on a dresser',
    'indoor setting with a dark floor and a yellow wall with text',
    'outdoor pool area with a building and sky in the background',
    'Modern studio with a vibrant blue and yellow background featuring abstract shapes and arrows',
    'Cozy living room with a window showing a nighttime view of trees and a motorcycle outside',
    'Room with a red bicycle and a poster of teenage mutant ninja turtles in the background',
    'Cozy bedroom setting with a silver-framed mirror and a green plant in the background',
    'Room with a white wall and a framed picture of a snowy landscape in the background',
    'Modern bathroom with a marble countertop and a large mirror reflecting her image',
    'Bedroom with a beige bedspread and a nightstand with a water bottle and a phone',
    'A bed in a dimly lit room with a wooden headboard and a fan in the background',
    'Dimly lit room with a purple and black background featuring abstract designs',
    'Dimly lit bedroom with a black bedspread and a white door in the background',
    'An office setting with a wooden cabinet and a whiteboard in the background',
    'Cozy bedroom setting with soft lighting and a television in the background',
    'Bathroom with a pink bath sponge and various toiletries in the background',
    'Cozy living room with purple lighting and string lights in the background',
    'Cozy bedroom setting with purple lighting and a window in the background',
    'Cozy living room setting with a couch and a white wall in the background',
    'A bedroom with a pink laundry basket and a white wall in the background',
    'A bed with a stuffed animal and purple string lights in the background',
    'Bedroom with a pink laundry basket and a white wall in the background',
    'A bed with a white headboard adorned with greenery and white flowers',
    'Bathroom has white tiled walls and a white door with a silver handle',
    'Cozy bedroom setting with soft lighting and a lamp in the background',
    'Cozy bedroom with a floral-patterned rug and a white metal bed frame',
    'Cozy living room with a laundry basket and clothes in the background',
    'Dimly lit room with a white headboard and a black cat toy on a shelf',
    'A balcony with a tropical backdrop of palm leaves and lush greenery',
    'A bed with a white headboard and a blue and green patterned blanket',
    'A bedroom with a bed and a black and white pillow in the background',
    'Cozy room with shelves filled with stuffed animals and a green wall',
    'A bathroom with a white bathtub and a white door in the background',
    'A kitchen with a tiled floor and a white cabinet in the background',
    'Dimly lit room with a wooden headboard and a fan in the background',
    'A bed in a cozy bedroom with a window showing a view of the ocean',
    'A bedroom with a large poster of a cosmic scene in the background',
    'Bathroom with a shower curtain and a towel rack in the background',
    'Bedroom with a bed and a black and white pillow in the background',
    'Cozy room with wooden walls and a window showing greenery outside',
    'Dimly lit bedroom with a purple bedspread and a wooden nightstand',
    'Dimly lit bedroom with soft natural light coming in from a window',
    'Bathroom with a white bathtub and a white door in the background',
    'Bedroom with a wooden headboard and a pile of clothes on the bed',
    'Cozy room with a pizza box and a window with purple fairy lights',
    'Dimly lit room with shelves filled with stuffed animals and toys',
    'Room with a white wall and a piece of abstract art hanging on it',
    'A bed with a black and white blanket featuring cartoon penguins',
    'A kitchen counter with a plate of cake topped with strawberries',
    'Bedroom with a large poster of a cosmic scene in the background',
    'Dimly lit room with a large poster of a space scene on the wall',
    'A living room with wooden floors and a couch in the background',
    'Dimly lit room with a desk and various items in the background',
    'Room with a yellow door and a bulletin board in the background',
    'A balcony with a turquoise umbrella and a wicker chair nearby',
    'A kitchen with a light-colored backsplash and wooden cabinets',
    'Cozy living room with a beige wall and a window with curtains',
    'Cozy living room with a couch and framed pictures on the wall',
    'Dimly lit room with blue walls and a window in the background',
    'Dimly lit room with soft sunlight casting shadows on her body',
    'Room with neutral colors and a potted plant in the background',
    'Cozy living room with soft lighting and a relaxed atmosphere',
    'Dimly lit room with a black fluffy blanket and a gray pillow',
    'Living room with wooden floors and a couch in the background',
    'Room with a patterned rug and a television in the background',
    'A bathroom with a towel rack and a shower in the background',
    'A bed with a purple and pink light string in the background',
    'A bed with a red box and a stack of books in the background',
    'A bed with purple and white string lights in the background',
    'A kitchen with a tiled floor and cabinets in the background',
    'Bedroom with a wooden nightstand and a dog lying on the bed',
    'Cozy bedroom setting with clothes hanging in the background',
    'Cozy room with a patterned rug and a door in the background',
    'Modern living room with a light blue wall in the background',
    'Room with a white door and a green vine hanging on the wall',
    'A bedroom setting with soft lighting and a cozy atmosphere',
    'Bedroom with a patterned bedspread and a light blue pillow',
    'Cozy bedroom setting with soft lighting and a relaxed pose',
    'Cozy bedroom with a bed and various items scattered around',
    'Cozy bedroom with a white ceiling and a window with blinds',
    'Cozy bedroom with soft lighting and a window with curtains',
    'Dimly lit bedroom with a bed and shelves in the background',
    'A bathroom with a towel rack and a door in the background',
    'A bedroom setting with a bed and a desk in the background',
    'A bedroom with a blue blanket and a fan in the background',
    'A bedroom with a white bed and a window in the background',
    'Bathroom with a towel rack and a shower in the background',
    'Bedroom with a white wall and a bed with colorful pillows',
    'Cozy bedroom setting with soft lighting and pastel colors',
    'Cozy bedroom with a white bedspread and a white headboard',
    'Cozy room with a white door and a plant in the background',
    'Dimly lit room with a white door and a poster on the wall',
    'Dimly lit room with purple fairy lights in the background',
    'Room with wooden furniture and a window in the background',
    'A bedroom with a pizza-themed banner hanging on the wall',
    'Bathroom has a white sink and a mirror with a pink frame',
    'Bedroom setting with soft lighting and a cozy atmosphere',
    'Cozy bedroom with soft lighting and a playful atmosphere',
    'Dimly lit room with a desk and a chair in the background',
    'A bed with a view of a cityscape through a large window',
    'Bathroom with a towel rack and a door in the background',
    'Bedroom setting with a bed and a desk in the background',
    'Dimly lit room with a bottle of water and a pack of cigarettes on the table next to her',
    'Cozy room with a wooden chair and a colorful rug featuring a peacock design in the b',
    'In an outdoor cafe setting with colorful decorations and a brick wall in the backgr',
    'Cozy bedroom with a wooden dresser and a closet filled with various clothing items',
    'Cozy bedroom with a yellow blanket and a shelf with various items in the backgroun',
    'On a balcony overlooking a scenic desert landscape with mountains in the backgroun',
    'Cozy living room with a wooden bookshelf and a tall yellow vase in the background',
    'Dimly lit bedroom with a metal headboard and a bed with a floral-patterned pillow',
    'In an office setting with a yellow table and black office chair in the background',
    'On a chair in a cozy living room with a coffee table and a bookshelf in the back',
    'Cozy bedroom with a green carpet and a black laptop on a desk in the background',
    'Cozy living room with a wooden cabinet and patterned curtains in the background',
    'Dimly lit room with a green box and a small object on a shelf in the background',
    'Dimly lit room with a wooden floor and a red Coca-Cola bottle in the background',
    'In a store setting with comic book displays and a large poster of a bikini-clad',
    'Bathroom has a vintage feel with a light switch and a framed picture on the wa',
    'Bathroom with a white bathtub and a green bottle of shampoo or conditioner flo',
    'Dimly lit room with wooden paneling on the walls and a table in the background',
    'In a bathroom setting with a wooden cabinet and a white door in the background',
    'In a bathroom setting with a wooden door and a white cabinet in the background',
    'On a bed in a dimly lit room with a dark-colored headboard and a patterned bed',
    'On a bed in a dimly lit room with a headboard and some boxes in the background',
    'On a bed in a dimly lit room with a plaid blanket and a red storage bin in the',
    'On a bed in a dimly lit room with a wooden headboard and a green and white che',
    'Dimly lit bedroom with a wooden headboard and a dark floral patterned blanket',
    'Dimly lit room with a wooden floor and a dark-colored couch in the background',
    'In a car with a pink and black background featuring a character from the Star',
    'Outdoor setting with a clear sky and some greenery visible through the window',
    'Cozy living room setting with a wooden lamp and a framed picture on the wall',
    'Cozy living room with a red pillow and a laptop on a table in the background',
    'Cozy living room with a vintage radio and Christmas lights in the background',
    'Dimly lit bedroom setting with a headboard and some clothes scattered around',
    'Dimly lit room with a wooden chair and a bottle of alcohol in the background',
    'Modern bathroom with a white countertop and a window with light filtering in',
    "Room with a backdrop featuring an American flag and a sign reading 'Vegas PG",
    'Bathroom has a purple bath mat on the floor and a white bathtub to the left',
    'Casual indoor setting with a pink laptop and a white wall in the background',
    'Cozy bedroom with a pink bedspread and a green and white patterned blanket',
    'Cozy room with a sewing machine and various art supplies in the background',
    'Dimly lit room with a yellow wall and a dark wooden door in the background',
    'Casual indoor setting with a computer monitor and books in the background',
    'Cozy bedroom setting with patterned wallpaper and a bed in the background',
    'Cozy bedroom with a striped pillow and a wooden dresser in the background',
    'Bathroom with a purple shower curtain and a white door in the background',
    'Cozy bedroom with a plaid blanket and a stuffed animal in the background',
    'In a bathroom with white tiled walls and a red towel hanging on the wall',
    'On a bed with her arms behind her head and one hand resting on her thigh',
    'Cozy bedroom with white curtains and a small shelf with a colorful item',
    'Dimly lit bedroom with a striped bedspread and a nightstand with a lamp',
    'In a bedroom with a wooden dresser and a framed photo in the background',
    'Room with polka-dotted wallpaper and a wooden cabinet in the background',
    'Dimly lit room with a carpeted floor and a trash can in the background',
    'Outdoor setting with a pool or similar body of water in the background',
    'Cozy room with a fireplace and shelves filled with toys and figurines',
    'Dimly lit room with a wall socket and a black chair in the background',
    'Dimly lit room with a wooden floor and a white door in the background',
    'Dimly lit room with a wooden floor and a white wall in the background',
    'In a bathroom with a white bathtub and a towel rack in the background',
    'In a bathroom with a white wall and a light fixture in the background',
    'In a bedroom with a wooden headboard and a framed picture on the wall',
    'Indoor setting with a vending machine and a counter in the background',
    'On a couch in a dimly lit room with a white curtain in the background',
    'Cozy bedroom with colorful patterned curtains and a wooden headboard',
    'Dimly lit room with a wooden floor and a bookshelf in the background',
    'Cozy living room with a dark-colored couch and a poster on the wall',
    'Cozy room with a yellow blanket and a white shelf in the background',
    'Dimly lit bathroom with a towel rack and a mirror in the background',
    'In a bathroom with a white bathtub and towel rack in the background',
    'In a bedroom with a wooden headboard and floral-patterned bedspread',
    'On a bed with a pink pillow and a green and black patterned blanket',
    'Room with a sewing machine and various items on the wall behind her',
    'Room with various electronic equipment and cables in the background',
    'Bedroom with a blue storage box and some clothes in the background',
    'Bedroom with a floral bedspread and a white wall in the background',
    'Cozy bedroom with a red bedspread and a window with sheer curtains',
    'Cozy living room with soft lighting and framed artwork on the wall',
    'Cozy room with a striped rug and a white cabinet in the background',
    'Dimly lit room with a blue wall and a white door in the background',
    'Dimly lit room with a wooden door and a framed picture on the wall',
    'In a garden setting with plants and a brick wall in the background',
    'In a hotel room with colorful curtains and a bed in the background',
    'Bathroom with a toilet and a towel rack visible in the background',
    'Bathroom with a towel rack and a bottle of soap in the background',
    'Dimly lit room with a beige wall and a window with white curtains',
    'Dimly lit room with a window with closed blinds in the background',
    'Dimly lit room with exposed brick walls and a yellow wall hanging',
    'In a bathroom with tiled walls and a towel rack in the background',
    'In a garden with lush greenery and a stone wall in the background',
    'On a bed in a cozy room with a lamp and a shelf in the background',
    'Cozy bedroom setting with soft lighting and a relaxed atmosphere',
    'Dimly lit room with a neutral-colored wall and a patterned couch',
    'Dimly lit room with a window with white blinds in the background',
    'Modern bathroom with a black countertop and a gold-framed mirror',
    'On a bed with a striped blanket and a red wall in the background',
    'Bathroom has light blue and white tiles with decorative borders',
    'Bathroom with a wooden floor and a mirror with a colorful frame',
    'Cozy bedroom with a wooden floor and a window in the background',
    'Cozy room with a white wall and a small table in the background',
    'Dimly lit bedroom with a bed and some clothes in the background',
    'Dimly lit room with a white door and a light switch on the wall',
]


# Move all locations from the TEST node into the main node locations
# (deduplicated, keeping order of existing LOCATIONS first)
_seen_locs = {_norm_tag(x) for x in LOCATIONS}
for _loc in TEST_LOCATIONS:
    _key = _norm_tag(_loc)
    if _key not in _seen_locs:
        LOCATIONS.append(_loc)
        _seen_locs.add(_key)
del _seen_locs

def _order_dropdown(lst, header=("None", "Random"), sort_alpha=True, pin_first=()):
    """Normalize header entries, deduplicate (case-insensitive), and sort logically."""
    header_set = set(header) | {"Random", "None"}
    body = []
    seen = set()
    for x in lst:
        if x in header_set:
            continue
        k = str(x).strip().lower()
        if not k or k in seen:
            continue
        seen.add(k)
        body.append(x)
    pinned = []
    pin_low = {p.lower() for p in pin_first}
    if pin_low:
        for p in pin_first:
            for item in body:
                if item.lower() == p.lower():
                    pinned.append(item)
                    break
        body = [x for x in body if x.lower() not in pin_low]
    if sort_alpha:
        body.sort(key=lambda x: str(x).lower())
    return list(header) + pinned + body


def _order_acts_dropdown(lst):
    """Order sex-act / position dropdowns: None, Random, short tags (A-Z), detailed prose (A-Z)."""
    clean = _order_dropdown(lst, header=("None", "Random"), sort_alpha=False)
    head, body = clean[:2], clean[2:]
    short = sorted([x for x in body if len(x) <= 35], key=lambda x: x.lower())
    detailed = sorted([x for x in body if len(x) > 35], key=lambda x: x.lower())
    return head + short + detailed


def _ensure_random_none(lst, sort_alpha=True, pin_first=()):
    """Guarantee None and Random are the first two entries, with logical ordering."""
    return _order_dropdown(lst, header=("None", "Random"), sort_alpha=sort_alpha, pin_first=pin_first)

TEST_BODY_TYPES = _ensure_random_none(ALL_BODY_TYPES)
TEST_HAIR_COLORS = _ensure_random_none(HAIR_COLORS)
TEST_HAIR_STYLES = _ensure_random_none(ALL_HAIRSTYLES)
TEST_EYE_COLORS = _ensure_random_none(EYE_COLORS)
TEST_SKIN = _ensure_random_none(SKIN_TYPES)
TEST_BREAST_SIZES = _ensure_random_none(BREAST_SIZES, sort_alpha=False)
TEST_BREAST_SHAPES = _ensure_random_none(BREAST_SHAPES)
TEST_NIPPLES = _ensure_random_none(NIPPLES)
TEST_EXPRESSIONS = _ensure_random_none(EXPRESSIONS)
TEST_CUM = _ensure_random_none(CUM_OPTIONS)
TEST_SOLO_NSFW = _ensure_random_none(SOLO_NSFW)
TEST_COLORS = _ensure_random_none(COLORS)
TEST_ACCESSORIES = _ensure_random_none(ACCESSORIES)
TEST_HEADWEAR = _ensure_random_none(HEADWEAR)
TEST_FOOTWEAR = _ensure_random_none(FOOTWEAR)

TEST_MATERIALS = [
    "Random", "None",
    # Transparent / sheer
    "transparent", "sheer", "translucent", "see-through", "semi-transparent", "crystal clear",
    # Plastics & synthetics
    "plastic", "PVC", "vinyl", "latex", "rubber", "silicone", "jelly", "gel",
    "spandex", "lycra", "nylon", "polyester", "acrylic", "neoprene",
    # Luxury fabrics
    "silk", "satin", "velvet", "velour", "chiffon", "organza", "tulle", "lace",
    "mesh", "fishnet", "tulle mesh", "sheer lace",
    # Natural & classic
    "cotton", "linen", "wool", "cashmere", "denim", "canvas", "leather", "suede",
    "faux leather", "patent leather", "nubuck",
    # Shiny / metallic / special
    "metallic", "chrome", "metallic foil", "sequined", "glittery", "holographic",
    "iridescent", "pearlescent", "wet-look", "glossy", "shiny", "matte", "brushed metal",
    # Soft / fuzzy / other
    "fleece", "fur", "faux fur", "plush", "velvet soft", "microfiber",
    "latex rubber", "shiny latex", "matte latex", "transparent latex",
    "clear plastic", "translucent plastic", "hard plastic", "soft plastic",
    "glass", "crystal", "diamond", "ice", "wet skin", "oiled", "wet-look fabric"
]

MATERIALS = TEST_MATERIALS

# --- Lewd / versatility controls ---
INTENSITY_LEVELS = [
    "Random", "None", "sfw", "suggestive", "sexy", "explicit", "extreme"
]


CLOTHING_FIT = [
    "None", "Random",
    # tightest → loosest
    "too small",
    "barely fitting",
    "stretched tight",
    "too tight",
    "tight",
    "form-fitting",
    "snug",
    "perfect fit",
    "small",
    "loose",
    "too loose",
    "baggy",
    "oversized",
    "too big",
]

CLOTHING_STATES = [
    "None", "Random",
    # fully clothed → nude
    "fully clothed",
    "slightly disheveled",
    "partially undressed",
    "clothes pulled aside",
    "skirt hiked up",
    "pants pulled down",
    "breasts out",
    "half-dressed",
    "underwear only",
    "lingerie only",
    "clothes around ankles",
    "soaked clothes",
    "see-through wet clothes",
    "torn clothes",
    "topless",
    "bottomless",
    "nude",
]

LEWD_FOCUS = [
    "Random", "None",
    "breasts focus",
    "ass focus",
    "thighs focus",
    "legs focus",
    "hips focus",
    "crotch focus",
    "cameltoe focus",
    "cleavage focus",
    "midriff focus",
    "sweaty body focus",
    "wet skin focus",
    "afterglow",
    "undressing moment",
    "wardrobe malfunction",
    "presenting body",
]

AROUSAL_STATES = [
    "Random", "None",
    "lightly flushed",
    "flushed cheeks",
    "flushed with arousal",
    "heavy breathing",
    "trembling slightly",
    "aroused",
    "very aroused",
    "on the edge",
    "post-orgasm glow",
    "afterglow",
]

SKIN_SHEEN = [
    "Random", "None",
    "natural skin",
    "light sweat",
    "glistening sweat",
    "body oil",
    "lotion sheen",
    "wet skin",
    "water droplets on skin",
    "rain-soaked skin",
    "oiled body",
    "shiny skin",
]

GENITAL_VISIBILITY = [
    "Random", "None",
    "covered",
    "outline visible",
    "cameltoe",
    "bulge",
    "partially visible",
    "visible through fabric",
    "exposed",
    "spread",
]

VIEWER_RELATION = [
    "Random", "None",
    "looking at viewer",
    "seductive eye contact",
    "bedroom eyes at viewer",
    "inviting the viewer",
    "presenting to viewer",
    "caught by viewer",
    "being watched",
    "from viewer's POV",
    "reaching toward viewer",
    "beckoning viewer",
    "glancing over shoulder at viewer",
    "whispering to viewer",
    "leaning toward camera",
    "undressing for viewer",
    "winking at viewer",
]

TEASE_ACTIONS = [
    "Random", "None",
    "biting lip",
    "arching back",
    "hands on thighs",
    "hand between thighs",
    "touching own chest",
    "pulling at clothing",
    "skirt lifted slightly",
    "leaning forward",
    "legs slightly spread",
    "knees together shyly",
    "hips tilted",
    "back arched invitingly",
    "grinding lightly",
    "self-touch over clothes",
    "clothed teasing",
    "slipping strap off shoulder",
    "pulling collar down",
    "tugging hem of shirt",
    "tracing collarbone",
    "running fingers through hair",
    "biting finger",
    "sucking finger",
    "unbuttoning top",
    "unzipping slowly",
    "peeking under shirt",
    "pulling waistband down",
    "adjusting stockings",
    "crossing and uncrossing legs",
    "swaying hips",
    "resting chin on hand",
    "lifting shirt slightly",
    "exposing one shoulder",
    "hugging knees",
    "stretching arms overhead",
]

SCENARIO_PRESETS = [
    "Random", "None",
    # soft / everyday
    "bedroom morning after",
    "shower steam",
    "bath bubbles",
    "poolside teasing",
    "late night couch",
    "hotel room evening",
    "rain soaked outdoors",
    "gym locker room",
    "office after hours",
    "mirror selfie lewd",
    "kneeling presentation",
    "masquerade seduction",
    "private dance",
    # caught
    "caught changing",
    "caught masturbating",
    "caught in the shower",
    "caught in bed",
    "caught touching herself",
    "caught touching himself",
    "caught watching porn",
    "caught half-dressed",
    "door opened mid-act",
    "roommate walks in",
    "partner walks in",
    # spying / voyeur
    "spying through doorway",
    "spying through window",
    "spying through keyhole",
    "spying from closet",
    "hidden camera view",
    "peeping from hallway",
    "watching from shadows",
    "voyeur at the window",
    "seen undressing unaware",
    "watched while bathing",
    "watched while sleeping nude",
    "spied on at the gym",
    "spied on in locker room",
    # public risk / almost caught
    "almost caught in public",
    "risky public teasing",
    "car at night",
    "dressing room thrill",
    "balcony at night",
]


# Intensity-driven phrase banks (Flux)
INTENSITY_FLUX = {
    "sfw": [],
    "suggestive": [
        "subtle allure",
        "softly inviting presence",
    ],
    "sexy": [
        "undeniably sensual",
        "skin warm with desire",
        "lips slightly parted",
    ],
    "explicit": [
        "openly erotic",
        "body language heavy with lust",
        "breathing quickened",
    ],
    "extreme": [
        "raw carnal energy",
        "lost in pleasure",
        "utterly shameless",
        "body trembling with need",
    ],
}

INTENSITY_PONY = {
    "sfw": ["safe"],
    "suggestive": ["seductive", "alluring"],
    "sexy": ["sexy", "sensual", "erotic"],
    "explicit": ["nsfw", "explicit", "lewd"],
    "extreme": ["nsfw", "explicit", "lewd", "obscene", "ahegao"],
}

LEWD_FOCUS_FLUX = {
    "breasts focus": "emphasis on the chest and cleavage",
    "ass focus": "emphasis on the hips and backside",
    "thighs focus": "emphasis on soft thighs",
    "legs focus": "long legs drawn into focus",
    "hips focus": "hands framing the hips",
    "crotch focus": "attention drawn between the legs",
    "cameltoe focus": "fabric tight enough to show a cameltoe",
    "cleavage focus": "deep cleavage on display",
    "midriff focus": "bare midriff in focus",
    "sweaty body focus": "skin shining with sweat",
    "wet skin focus": "wet skin catching the light",
    "afterglow": "relaxed afterglow on the skin and face",
    "undressing moment": "caught mid-undress",
    "wardrobe malfunction": "clothing slipping out of place",
    "presenting body": "body presented openly",
}

LEWD_FOCUS_PONY = {
    "breasts focus": "breasts focus, cleavage",
    "ass focus": "ass focus, hips",
    "thighs focus": "thighs, thick thighs",
    "legs focus": "long legs, legs focus",
    "hips focus": "wide hips, hips focus",
    "crotch focus": "crotch focus",
    "cameltoe focus": "cameltoe",
    "cleavage focus": "cleavage, deep cleavage",
    "midriff focus": "midriff, navel",
    "sweaty body focus": "sweat, shiny skin",
    "wet skin focus": "wet skin, wet",
    "afterglow": "afterglow, post orgasm",
    "undressing moment": "undressing, partially undressed",
    "wardrobe malfunction": "wardrobe malfunction",
    "presenting body": "presenting, presenting ass",
}

CLOTHING_STATE_PONY = {
    "slightly disheveled": "disheveled",
    "clothes pulled aside": "clothes aside",
    "breasts out": "breasts out, topless",
    "pants pulled down": "pants down",
    "skirt hiked up": "skirt lift",
    "soaked clothes": "wet clothes",
    "see-through wet clothes": "wet clothes, see-through",
    "clothes around ankles": "clothes down",
}

AROUSAL_PONY = {
    "lightly flushed": "light blush",
    "flushed cheeks": "blush",
    "flushed with arousal": "blush, aroused",
    "trembling slightly": "trembling",
    "very aroused": "aroused, heavy breathing",
    "on the edge": "orgasm, aroused",
    "post-orgasm glow": "afterglow",
}

SKIN_SHEEN_PONY = {
    "light sweat": "sweat",
    "glistening sweat": "sweat, shiny skin",
    "body oil": "oiled skin, shiny skin",
    "lotion sheen": "shiny skin",
    "water droplets on skin": "wet, water droplets",
    "rain-soaked skin": "wet, rain",
    "oiled body": "oiled skin, shiny skin",
}

GENITAL_VISIBILITY_PONY = {
    "outline visible": "cameltoe",
    "partially visible": "pussy peek",
    "visible through fabric": "see-through",
    "exposed": "pussy, nude",
    "spread": "spread pussy",
}

VIEWER_RELATION_PONY = {
    "seductive eye contact": "seductive, looking at viewer",
    "bedroom eyes at viewer": "bedroom eyes, looking at viewer",
    "inviting the viewer": "inviting, looking at viewer",
    "presenting to viewer": "presenting, looking at viewer",
    "caught by viewer": "caught, looking at viewer",
    "from viewer's POV": "pov",
    "reaching toward viewer": "reaching towards viewer",
    "beckoning viewer": "beckoning, looking at viewer",
}

TEASE_ACTION_PONY = {
    "hands on thighs": "hand on own thigh",
    "hand between thighs": "hand between legs",
    "touching own chest": "hand on own chest",
    "pulling at clothing": "clothes pull",
    "skirt lifted slightly": "skirt lift",
    "legs slightly spread": "spread legs",
    "knees together shyly": "knees together, shy",
    "hips tilted": "arched back",
    "back arched invitingly": "arched back",
    "grinding lightly": "grinding",
    "self-touch over clothes": "clothed masturbation",
    "clothed teasing": "clothed, teasing",
}

SCENARIO_HINTS = {
    "bedroom morning after": ("messy bedroom in soft morning light", "soft morning light", "intimate"),
    "shower steam": ("steamy shower", "foggy bathroom air", "wet"),
    "bath bubbles": ("bathtub filled with bubbles", "warm bathroom light", "relaxed"),
    "poolside teasing": ("poolside lounge", "bright daylight", "sun-kissed"),
    "office after hours": ("dim empty office", "desk lamp light", "forbidden"),
    "mirror selfie lewd": ("in front of a bedroom mirror", "phone selfie angle", "mirror"),
    "kneeling presentation": ("kneeling on the floor", "looking up", "submissive"),
    "late night couch": ("dim living room couch", "TV glow", "intimate"),
    "hotel room evening": ("hotel room at night", "warm lamp light", "affair"),
    "rain soaked outdoors": ("rain-soaked street", "wet night", "drenched"),
    "gym locker room": ("gym locker room", "fluorescent light", "after workout"),
    "masquerade seduction": ("masquerade party", "candlelight", "mysterious"),
    "private dance": ("private room", "moody club lighting", "performance"),
    # caught
    "caught changing": ("bedroom mid-change", "doorway light", "surprised"),
    "caught masturbating": ("private room, caught mid-masturbation", "harsh sudden light from the doorway", "shocked and exposed"),
    "caught in the shower": ("steamy shower, interrupted", "bathroom light", "caught and wet"),
    "caught in bed": ("bedroom, sheets tangled, interrupted", "bedside lamp", "caught in bed"),
    "caught touching herself": ("caught with a hand between her thighs", "doorway light", "embarrassed arousal"),
    "caught touching himself": ("caught with a hand on himself", "doorway light", "embarrassed arousal"),
    "caught watching porn": ("glow of a screen, caught watching adult video", "screen light on the face", "guilty pleasure"),
    "caught half-dressed": ("half-dressed when the door opens", "hallway light", "startled"),
    "door opened mid-act": ("door swinging open mid-act", "sudden hallway light", "interrupted"),
    "roommate walks in": ("shared apartment, roommate in the doorway", "overhead light", "awkward tension"),
    "partner walks in": ("partner standing in the doorway", "warm indoor light", "caught by partner"),
    # spying
    "spying through doorway": ("view through a cracked doorway", "dim interior light", "voyeuristic"),
    "spying through window": ("view through a window from outside", "window light", "secretive"),
    "spying through keyhole": ("keyhole POV into a private room", "narrow keyhole framing", "voyeuristic"),
    "spying from closet": ("watching from inside a dark closet", "closet slats of light", "hidden"),
    "hidden camera view": ("hidden camera angle in a private room", "slightly elevated CCTV-like view", "surveillance"),
    "peeping from hallway": ("peeping from a dark hallway", "spill of room light", "sneaking"),
    "watching from shadows": ("observer hidden in deep shadow", "subject lit, watcher dark", "predatory quiet"),
    "voyeur at the window": ("voyeur at a lit window at night", "warm interior glow", "forbidden watch"),
    "seen undressing unaware": ("subject undressing, unaware of being watched", "bedroom light", "unaware"),
    "watched while bathing": ("subject bathing, watched unseen", "soft bathroom light", "private moment observed"),
    "watched while sleeping nude": ("nude sleeper watched from the bedside", "moonlight", "vulnerable"),
    "spied on at the gym": ("gym floor, observed from a distance", "bright gym lights", "public scrutiny"),
    "spied on in locker room": ("locker room, watched from behind lockers", "harsh fluorescent light", "invasive"),
    # public / risk
    "almost caught in public": ("semi-public space, risk of being seen", "mixed ambient light", "risky"),
    "risky public teasing": ("public setting with discreet teasing", "everyday ambient light", "thrill"),
    "car at night": ("parked car at night", "dashboard and streetlight glow", "secret"),
    "dressing room thrill": ("clothing store dressing room", "bright mirror lights", "forbidden"),
    "balcony at night": ("apartment balcony at night", "city lights", "exposed night air"),
}

# --- NORMALIZE & SORT DROPDOWN LISTS ---
# Natural progressions keep scale order; catalog lists sort A-Z after consistent headers.
ETHNICITIES = _order_dropdown(ETHNICITIES, header=("Random", "None"), sort_alpha=True)
SKIN_TYPES = _order_dropdown(SKIN_TYPES)
HAIR_COLORS = _order_dropdown(HAIR_COLORS)
HAIR_LENGTHS = _order_dropdown(HAIR_LENGTHS, sort_alpha=False)
ALL_HAIRSTYLES = _order_dropdown(ALL_HAIRSTYLES)
MALE_HAIRSTYLES = _order_dropdown(MALE_HAIRSTYLES)
EYE_COLORS = _order_dropdown(EYE_COLORS)
FACE_SHAPES = _order_dropdown(FACE_SHAPES)
EXPRESSIONS = _order_dropdown(EXPRESSIONS)
ALL_BODY_TYPES = _order_dropdown(ALL_BODY_TYPES)
FEMALE_BODY_TYPES = _order_dropdown(FEMALE_BODY_TYPES)
MALE_BODY_TYPES = _order_dropdown(MALE_BODY_TYPES)
BREAST_SIZES = _order_dropdown(BREAST_SIZES, sort_alpha=False)
BREAST_SHAPES = _order_dropdown(BREAST_SHAPES)
NIPPLES = _order_dropdown(NIPPLES)
LEG_FEATURES = _order_dropdown(LEG_FEATURES)
BUTT_FEATURES = _order_dropdown(BUTT_FEATURES)
PUBIC_HAIR = _order_dropdown(PUBIC_HAIR)
COLORS = _order_dropdown(COLORS)
MATERIALS = _order_dropdown(MATERIALS)
TEST_MATERIALS = MATERIALS
CLOTHING = _order_dropdown(CLOTHING, pin_first=("nude", "completely naked"))
TEST_CLOTHING = _order_dropdown(TEST_CLOTHING, pin_first=("nude", "completely naked"))
HEADWEAR = _order_dropdown(HEADWEAR)
FOOTWEAR = _order_dropdown(FOOTWEAR)
ACCESSORIES = _order_dropdown(ACCESSORIES)
ALL_POSES = _order_dropdown(ALL_POSES)
TEST_POSES = _order_dropdown(TEST_POSES)
CUM_OPTIONS = _order_dropdown(CUM_OPTIONS)
SOLO_NSFW = _order_dropdown(SOLO_NSFW)
INTENSITY_LEVELS = _order_dropdown(INTENSITY_LEVELS, sort_alpha=False)
AROUSAL_STATES = _order_dropdown(AROUSAL_STATES, sort_alpha=False)
GENITAL_VISIBILITY = _order_dropdown(GENITAL_VISIBILITY, sort_alpha=False)
LEWD_FOCUS = _order_dropdown(LEWD_FOCUS)
SKIN_SHEEN = _order_dropdown(SKIN_SHEEN)
VIEWER_RELATION = _order_dropdown(VIEWER_RELATION)
TEASE_ACTIONS = _order_dropdown(TEASE_ACTIONS)
SCENARIO_PRESETS = _order_dropdown(SCENARIO_PRESETS)

LOCATIONS = _order_dropdown(LOCATIONS, header=("Random", "None"), sort_alpha=True)
LOCATION_POOL_OPTIONS = ["all", "indoor", "nature", "outdoor", "urban"]
LIGHTING = _order_dropdown(LIGHTING, header=("Random", "None"), sort_alpha=True)
CAMERAS = _order_dropdown(CAMERAS, header=("Random", "None"), sort_alpha=True)
CAMERA_ANGLES = _order_dropdown(CAMERA_ANGLES)
COMPOSITIONS = _order_dropdown(COMPOSITIONS)
SHOT_FRAMING = [
    "None", "Random",
    "extreme close-up", "close-up", "headshot", "portrait",
    "medium close-up", "upper body", "medium shot", "cowboy shot",
    "full body", "wide shot", "extreme wide shot",
    "lower body", "hands focus", "feet focus", "detail shot",
]

SEX_ACTS_SOLO = _order_acts_dropdown(SEX_ACTS_SOLO)
SEX_ACTS_STRAIGHT = _order_acts_dropdown(SEX_ACTS_STRAIGHT)
SEX_ACTS_LESBIAN = _order_acts_dropdown(SEX_ACTS_LESBIAN)
SEX_ACTS_GAY = _order_acts_dropdown(SEX_ACTS_GAY)
SEX_ACTS_THREESOME = _order_acts_dropdown(SEX_ACTS_THREESOME)
SEX_ACTS_FOURSOME = _order_acts_dropdown(SEX_ACTS_FOURSOME)
SEX_POSITIONS = _order_acts_dropdown(SEX_POSITIONS)





# --- HELPER FUNCTIONS ---

def get_smart_random(category_list, seed, exclude_none=True):
    pool = [x for x in category_list if x != "Random" and (not exclude_none or x != "None")]
    if not pool:
        return ""
    random.seed(seed)
    return random.choice(pool)

def _clean(val):
    """Return empty string if value is None / Random / None-option."""
    if not val or val in ("Random", "None", "none"):
        return ""
    return str(val).replace("_", " ").strip()

def _join_natural(parts):
    """Join non-empty parts with commas and spaces, cleaned."""
    cleaned = [p for p in (_clean(x) for x in parts) if p]
    return ", ".join(cleaned)


def _apply_color_material(clothing, clothing_color, material, seed, clothing_pool=None):
    """Prefix clothing with color + material for natural Flux phrases."""
    def _resolve(choice, data, offset):
        if choice is None:
            return ""
        s = str(choice).strip()
        if not s or s.lower() in ("none", "null", "undefined"):
            return ""
        if s == "Random":
            return (get_smart_random(data, seed + offset) or "").replace("_", " ").strip()
        return s.replace("_", " ").strip()

    pool = clothing_pool or TEST_CLOTHING
    r_mat = _resolve(material, MATERIALS, 99)
    r_col = _resolve(clothing_color, COLORS, 12)
    _hue = {"red","blue","green","yellow","pink","purple","black","white","orange","brown","grey","gray","beige","gold","silver","navy","maroon","cyan","magenta","teal","cream","ivory","coral","lavender","burgundy","khaki"}
    _always = {"transparent","sheer","translucent","see-through","semi-transparent","clear","crystal clear","invisible"}

    if clothing and str(clothing).strip().lower() not in ("none", ""):
        if clothing == "Random":
            clothing = get_smart_random(pool, seed + 8) or ""
        if clothing:
            clothing = clothing.strip()
            low = clothing.lower()
            if low.startswith("a "):
                clothing = clothing[2:].lstrip()
            elif low.startswith("an "):
                clothing = clothing[3:].lstrip()
            first = clothing.split()[0].lower() if clothing else ""
            bits = []
            if r_col and (r_col.lower() in _always or first not in _hue):
                bits.append(r_col.lower())
            if r_mat and first != r_mat.lower() and r_mat.lower() not in clothing.lower()[:50]:
                bits.append(r_mat.lower())
            return ((" ".join(bits) + " " + clothing).strip() if bits else clothing), "None"
    elif r_mat or r_col:
        bits = [b.lower() for b in (r_col, r_mat) if b]
        return (" ".join(bits) + " outfit"), "None"
    return "None", "None"

# --- NODES ---

class RealisticPromptSubject:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
                "prompt_style": (["flux", "pony"], {"default": "flux"}),
                "gender": (GENDERS, {"default": "female"}),
                "age": (AGES, {"default": "25"}),
                "ethnicity": (ETHNICITIES, {"default": "Caucasian"}),
                "body_type": (ALL_BODY_TYPES, {"default": "slim body"}),
                "skin_texture": (SKIN_TYPES, {"default": "pale skin"}),
                "breast_size": (BREAST_SIZES, {"default": "medium breasts"}),
                "breast_shape": (BREAST_SHAPES, {"default": "natural breasts"}),
                "nipples": (NIPPLES, {"default": "None"}),
                "hair_color": (HAIR_COLORS, {"default": "platinum blonde"}),
                "hair_style": (ALL_HAIRSTYLES, {"default": "messy bun"}),
                "eye_color": (EYE_COLORS, {"default": "blue eyes"}),
                "clothing": (CLOTHING, {"default": "Random"}),
                "clothing_color": (COLORS, {"default": "None"}),
                "headwear": (HEADWEAR, {"default": "None"}),
                "shoes": (FOOTWEAR, {"default": "None"}),
                "accessories": (ACCESSORIES, {"default": "None"}),
                "pose": (ALL_POSES, {"default": "None"}),
            },
            "optional": {
                "hair_length": (HAIR_LENGTHS, {"default": "None"}),
                "face_shape": (FACE_SHAPES, {"default": "None"}),
                "expression": (EXPRESSIONS, {"default": "None"}),
                "expression_mode": (["any", "positive only", "negative only"], {"default": "any"}),
                "leg_feature": (LEG_FEATURES, {"default": "None"}),
                "butt_feature": (BUTT_FEATURES, {"default": "None"}),
                "pubic_hair": (PUBIC_HAIR, {"default": "None"}),
                "extra_clothing_tags": ("STRING", {"multiline": True, "default": ""}),
                "solo_nsfw": (SOLO_NSFW, {"default": "None"}),
                "cum": (CUM_OPTIONS, {"default": "None"}),
                "custom_tags": ("STRING", {"multiline": True, "default": ""}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("subject_prompt",)
    FUNCTION = "generate_subject"
    CATEGORY = "Realistic Prompt Generator"


    def generate_subject(self, seed, gender, age, ethnicity, body_type, skin_texture,
                        hair_color, hair_style, eye_color, clothing, clothing_color,
                        headwear, shoes, accessories,
                        pose, breast_size, breast_shape, nipples,
                        custom_tags="",
                        leg_feature="None", butt_feature="None", pubic_hair="None",
                        face_shape="None", expression="None", expression_mode="any",
                        hair_length="None", cum="None", solo_nsfw="None",
                        extra_clothing_tags="", prompt_style="flux",
                        intensity="None", clothing_state="None", clothing_fit="None", lewd_focus="None",
                        arousal="None", skin_sheen="None", genital_visibility="None",
                        viewer_relation="None", tease_action="None"):

        random.seed(seed)
        style = (prompt_style or "flux").lower().strip()

        def resolve(choice, data, offset=0):
            if choice is None:
                return ""
            s = str(choice).strip()
            if not s or s.lower() in ("none", "null", "undefined"):
                return ""
            if s == "Random":
                return (get_smart_random(data, seed + offset) or "").replace("_", " ").strip()
            return s.replace("_", " ").strip()

        r_gender = resolve(gender, GENDERS, 1) or "female"
        if r_gender not in ("female", "male", "futa", "other"):
            r_gender = "female"
        r_age = resolve(age, AGES, 2) or "25"
        r_eth = resolve(ethnicity, ETHNICITIES, 3)
        r_body = resolve(body_type, ALL_BODY_TYPES, 4)
        r_skin = resolve(skin_texture, SKIN_TYPES, 5)
        r_h_color = resolve(hair_color, HAIR_COLORS, 6)
        r_h_style = resolve(hair_style, ALL_HAIRSTYLES, 7)
        r_hlen = resolve(hair_length, HAIR_LENGTHS, 8)
        r_eyes = resolve(eye_color, EYE_COLORS, 9)
        r_clothing = resolve(clothing, CLOTHING, 10)
        r_col = resolve(clothing_color, COLORS, 11)
        r_head = resolve(headwear, HEADWEAR, 12)
        r_shoes = resolve(shoes, FOOTWEAR, 13)
        r_acc = resolve(accessories, ACCESSORIES, 14)
        r_pose = resolve(pose, ALL_POSES, 15)
        r_bsize = resolve(breast_size, BREAST_SIZES, 16)
        r_bshape = resolve(breast_shape, BREAST_SHAPES, 17)
        r_nip = resolve(nipples, NIPPLES, 18)
        r_leg = resolve(leg_feature, LEG_FEATURES, 19)
        r_butt = resolve(butt_feature, BUTT_FEATURES, 20)
        r_pubic = resolve(pubic_hair, PUBIC_HAIR, 21)
        r_face = resolve(face_shape, FACE_SHAPES, 22)
        r_cum = resolve(cum, CUM_OPTIONS, 23)
        r_solo = resolve(solo_nsfw, SOLO_NSFW, 24)
        if not intensity or str(intensity).strip() in ("None", "none", ""):
            r_intensity = ""
        elif intensity == "Random":
            pool = [x for x in INTENSITY_LEVELS if x not in ("Random", "None")]
            r_intensity = get_smart_random(["Random"] + pool, seed + 29) or ""
            if r_intensity in ("Random", "None"):
                r_intensity = ""
        else:
            r_intensity = str(intensity).strip()
        r_cstate = resolve(clothing_state, CLOTHING_STATES, 30)
        r_fit = resolve(clothing_fit, CLOTHING_FIT, 37)
        r_focus = resolve(lewd_focus, LEWD_FOCUS, 31)
        r_arousal = resolve(arousal, AROUSAL_STATES, 32)
        r_sheen = resolve(skin_sheen, SKIN_SHEEN, 33)
        r_gen = resolve(genital_visibility, GENITAL_VISIBILITY, 34)
        r_viewer = resolve(viewer_relation, VIEWER_RELATION, 35)
        r_tease = resolve(tease_action, TEASE_ACTIONS, 36)

        # Expression with mode filter
        if expression == "Random":
            if expression_mode == "positive only":
                pool = POSITIVE_EXPRESSIONS
            elif expression_mode == "negative only":
                pool = NEGATIVE_EXPRESSIONS
            else:
                pool = [x for x in EXPRESSIONS if x not in ("Random", "None")]
            r_expr = (get_smart_random(["Random"] + pool, seed + 25) if pool else "") or ""
            if r_expr in ("Random", "None"):
                r_expr = ""
        else:
            r_expr = resolve(expression, EXPRESSIONS, 25)

        # --- PONY TAG MODE ---
        if style == "pony":
            tags = []
            if r_gender == "female":
                tags.append("1girl")
            elif r_gender == "male":
                tags.append("1boy")
            elif r_gender == "futa":
                tags.append("1girl, futa")
            if r_age:
                tags.append(f"{r_age} years old" if r_age not in ("MILF", "mature") else r_age)
            if r_eth and r_eth.lower() != "caucasian":
                tags.append(r_eth)
            def _hair_tag(color, style, length):
                bits = []
                if length:
                    bits.append(length.replace(" hair","").strip())
                if color:
                    bits.append(color.replace(" hair","").strip())
                if style:
                    s = style if "hair" in style.lower() else style + " hair"
                    bits.append(s)
                elif bits:
                    bits.append("hair")
                t = " ".join(bits)
                while "hair hair" in t:
                    t = t.replace("hair hair", "hair")
                return t
            ht = _hair_tag(r_h_color, r_h_style, r_hlen)
            if ht:
                tags.append(ht)
            p_body = BODY_TYPE_PONY.get(r_body, r_body) if r_body else ""
            p_bsize = BREAST_SIZE_PONY.get(r_bsize, r_bsize) if r_bsize else ""
            p_bshape = BREAST_SHAPE_PONY.get(r_bshape, r_bshape) if r_bshape else ""
            p_butt = BUTT_FEATURE_PONY.get(r_butt, r_butt) if r_butt else ""
            for v in (p_body, r_skin, r_face, r_eyes, p_bsize, p_bshape, r_nip, r_leg, p_butt, r_pubic, r_expr):
                if v:
                    tags.append(v)
            wear = []
            if r_clothing:
                wear.append(_pony_clothing_tags(r_clothing))
            if r_head:
                wear.append(r_head)
            if r_shoes:
                wear.append(r_shoes)
            if r_acc:
                wear.append(r_acc)
            if wear:
                tags.extend(wear)
            if r_pose:
                tags.append(_pony_pose_tags(r_pose))
            if r_solo:
                tags.append(SOLO_NSFW_PONY.get(r_solo, r_solo))
            if r_cum:
                tags.append(r_cum)
            if r_cstate:
                tags.append(CLOTHING_STATE_PONY.get(r_cstate, r_cstate))
            if r_fit:
                tags.append(r_fit + " fit" if "fit" not in r_fit.lower() and r_fit not in ("too small", "too big", "too tight", "too loose", "small", "tight", "loose", "snug", "baggy", "oversized", "form-fitting", "stretched tight", "barely fitting", "perfect fit") else r_fit)
            if r_focus and r_focus in LEWD_FOCUS_PONY:
                tags.append(LEWD_FOCUS_PONY[r_focus])
            elif r_focus:
                tags.append(r_focus)
            if r_arousal:
                tags.append(AROUSAL_PONY.get(r_arousal, r_arousal))
            if r_sheen and r_sheen != "natural skin":
                tags.append(SKIN_SHEEN_PONY.get(r_sheen, r_sheen))
            if r_gen and r_gen != "covered":
                tags.append(GENITAL_VISIBILITY_PONY.get(r_gen, r_gen))
            if r_viewer:
                tags.append(VIEWER_RELATION_PONY.get(r_viewer, r_viewer))
            if r_tease:
                tags.append(TEASE_ACTION_PONY.get(r_tease, r_tease))
            if r_intensity and r_intensity in INTENSITY_PONY:
                tags.extend(INTENSITY_PONY[r_intensity])
            if extra_clothing_tags.strip():
                tags.append(extra_clothing_tags.strip())
            if custom_tags.strip():
                tags.append(custom_tags.strip())
            # clean and deduplicate individual comma-separated tags
            return (_pony_dedupe_tags(tags),)

        # --- FLUX NATURAL LANGUAGE MODE ---
        noun = "woman" if r_gender in ("female", "futa") else "man" if r_gender == "male" else "person"
        if r_gender == "futa":
            noun = "futanari woman"
        pronoun = "she" if r_gender != "male" else "he"
        poss = "her" if r_gender != "male" else "his"

        age_str = f"{r_age}-year-old" if r_age not in ("MILF", "mature") else r_age
        eth = f"{r_eth} " if r_eth and r_eth.lower() != "caucasian" else ""
        subject = f"a {age_str} {eth}{noun}".strip()

        # Attributes collected for one flowing sentence
        attrs = []  # descriptors attached to subject
        clauses = []  # additional clauses

        if r_body:
            b = r_body if ("body" in r_body.lower() or "figure" in r_body.lower()) else r_body + " body"
            # store without article; article added at join
            attrs.append(b)

        if r_skin:
            attrs.append(r_skin)

        # Hair: length → color → style  (e.g. long black wavy hair)
        length_words = {"short", "long", "medium", "very", "shoulder", "waist", "bob"}
        h_len = r_hlen.replace(" hair", "").strip() if r_hlen else ""
        h_col = r_h_color.replace(" hair", "").strip() if r_h_color else ""
        h_sty = r_h_style.strip() if r_h_style else ""
        if h_sty:
            # pull length tokens out of style into length if length empty
            parts = h_sty.replace(" hair", "").split()
            len_from_style = [p for p in parts if p.lower() in length_words or p.lower() in ("length",)]
            rest = [p for p in parts if p.lower() not in length_words]
            if not h_len and len_from_style:
                h_len = " ".join(len_from_style)
            h_sty = " ".join(rest).strip()
        hair_bits = []
        if h_len:
            hair_bits.append(h_len)
        if h_col:
            hair_bits.append(h_col)
        if h_sty:
            hair_bits.append(h_sty)
        if hair_bits:
            hair_str = " ".join(hair_bits)
            if "hair" not in hair_str.lower():
                hair_str += " hair"
            while "hair hair" in hair_str:
                hair_str = hair_str.replace("hair hair", "hair")
            attrs.append(hair_str)

        if r_eyes:
            eyes = r_eyes if "eye" in r_eyes.lower() else f"{r_eyes} eyes"
            attrs.append(eyes)

        if r_face:
            attrs.append(r_face)

        if r_expr:
            el = r_expr.lower()
            if el in ("ahegao", "orgasm face"):
                clauses.append(f"with an {r_expr}" if el[0] in "aeiou" else f"with a {r_expr}")
            elif "expression" in el or "smile" in el or "look" in el:
                clauses.append(f"with a {r_expr}" if not el.startswith(("a ", "an ")) else f"with {r_expr}")
            else:
                clauses.append(f"with a {r_expr} expression" if "expression" not in el else f"with {r_expr}")

        # Breasts (female) — Flux prefers full natural phrases for extremes
        if r_gender in ("female", "futa"):
            if r_bsize:
                bl = r_bsize.lower()
                # Comparative / full-sentence sizes: keep as-is (already contain "breasts")
                is_relative = any(k in bl for k in (
                    "larger than", "twice as", "so large they", "impossibly", "extreme hyper",
                ))
                if is_relative:
                    clauses.append(f"with {r_bsize}")
                    if r_bshape and "breast" in r_bshape.lower():
                        shape_core = r_bshape.replace(" breasts", "").replace(" breast", "").strip()
                        if shape_core and shape_core not in ("natural",):
                            clauses.append(f"{shape_core} in shape")
                elif r_bshape:
                    size_core = r_bsize.replace(" breasts", "").replace(" breast", "").strip()
                    shape = r_bshape
                    if "breast" not in shape.lower():
                        shape = shape + " breasts"
                    clauses.append(f"with {size_core} {shape}")
                else:
                    clauses.append(f"with {r_bsize}")
            elif r_bshape:
                clauses.append(f"with {r_bshape}")
            if r_nip:
                clauses.append(f"with {r_nip}")

        if r_leg:
            clauses.append(f"with {r_leg}")
        if r_butt:
            clauses.append(f"with {r_butt}")
        if r_pubic:
            clauses.append(f"with {r_pubic}")

        # Clothing + accessories
        wear_items = []
        def _article(word):
            w = word.strip()
            if not w:
                return w
            if w.lower().startswith(("a ", "an ", "the ")):
                return w
            tokens = [t.lower() for t in w.replace("-", " ").split()]
            first = tokens[0] if tokens else ""
            no_article = {
                "barefoot", "stockings", "thighhighs", "fishnets", "glasses", "earrings",
                "gloves", "heels", "boots", "sandals", "sneakers", "pumps", "platforms",
                "thighhigh", "pantyhose", "tights", "shorts", "pants", "jeans", "leggings",
                "shoes", "socks", "chaps", "cuffs", "bracelets", "bangles",
            }
            if first in no_article or any(t in no_article or t.endswith(("heels", "boots", "shoes", "socks")) for t in tokens):
                return w
            if first.endswith("s") and not first.endswith(("ss", "us", "is", "ous")):
                return w
            return ("an " if first[0] in "aeiou" else "a ") + w

        if r_clothing:
            # strip leading article if present
            c = r_clothing
            if c.lower().startswith("a "):
                c = c[2:].lstrip()
            elif c.lower().startswith("an "):
                c = c[3:].lstrip()
            wear_items.append(_article(c))
        if r_head:
            wear_items.append(_article(r_head))
        if r_shoes:
            wear_items.append(_article(r_shoes))
        if r_acc:
            wear_items.append(_article(r_acc))
        if wear_items:
            if len(wear_items) == 1:
                wear_str = wear_items[0]
            elif len(wear_items) == 2:
                wear_str = f"{wear_items[0]} and {wear_items[1]}"
            else:
                wear_str = ", ".join(wear_items[:-1]) + f", and {wear_items[-1]}"
            if r_fit:
                fit_phrase = r_fit if any(r_fit.lower().startswith(p) for p in ("too ", "perfect", "form", "stretched", "barely")) else f"{r_fit}-fitting"
                # e.g. "wearing a red dress that is too tight"
                clauses.append(f"wearing {wear_str} ({fit_phrase})")
            else:
                clauses.append(f"wearing {wear_str}")

        if r_pose:
            pl = r_pose.lower()
            if pl.startswith(("standing", "sitting", "lying", "kneeling", "leaning", "walking", "running", "posing", "looking", "facing", "from", "on ", "in ")):
                clauses.append(r_pose)
            else:
                clauses.append(r_pose)

        if r_solo:
            sl = r_solo.lower()
            if any(sl.startswith(p) for p in ("masturbat", "finger", "touch", "rub", "play", "using", "riding", "spreading", "posing", "showing", "flashing")):
                clauses.append(f"{pronoun} is {r_solo}")
            else:
                clauses.append(r_solo)

        if r_cum:
            cl = r_cum.lower()
            if cl.startswith("cum on "):
                rest = r_cum[7:].strip()
                if not rest.startswith(("her ", "his ")):
                    rest = f"{poss} {rest}"
                clauses.append(f"with cum on {rest}")
            elif cl.startswith("cum in "):
                clauses.append(f"with cum in {r_cum[7:].strip()}")
            else:
                clauses.append(f"with {r_cum}")

        if r_cstate:
            if r_cstate == "nude":
                clauses.append("completely nude")
            elif r_cstate == "topless":
                clauses.append("topless")
            elif r_cstate == "bottomless":
                clauses.append("bottomless")
            elif r_cstate in ("soaked clothes", "see-through wet clothes"):
                clauses.append(f"wearing {r_cstate}")
            else:
                clauses.append(r_cstate)

        if r_sheen and r_sheen != "natural skin":
            clauses.append(f"with {r_sheen}")

        if r_arousal:
            clauses.append(r_arousal)

        if r_focus and r_focus in LEWD_FOCUS_FLUX:
            clauses.append(LEWD_FOCUS_FLUX[r_focus])
        elif r_focus:
            clauses.append(r_focus)

        if r_gen and r_gen not in ("covered",):
            if r_gen == "cameltoe":
                clauses.append("with a visible cameltoe")
            elif r_gen == "outline visible":
                clauses.append("with the outline visible through fabric")
            elif r_gen == "exposed":
                clauses.append("genitals exposed")
            elif r_gen == "spread":
                clauses.append("legs spread, exposed")
            else:
                clauses.append(r_gen)

        if r_viewer:
            clauses.append(r_viewer)

        if r_tease:
            clauses.append(r_tease)

        if r_intensity and r_intensity in INTENSITY_FLUX:
            for phrase in INTENSITY_FLUX[r_intensity]:
                clauses.append(phrase)

        if extra_clothing_tags.strip():
            clauses.append(extra_clothing_tags.strip())
        if custom_tags.strip():
            clauses.append(custom_tags.strip())
        # Build one flowing paragraph
        # "a 25-year-old Japanese woman with curvy body, long black hair, brown eyes, wearing a red silk bikini, sitting on a bed"
        text = subject
        if attrs:
            # "with a curvy body, long black wavy hair, brown eyes"
            pretty = []
            for a in attrs:
                al = a.lower()
                if al.endswith(" body") or al.endswith(" figure") or al.endswith(" skin"):
                    pretty.append(("an " if a[0].lower() in "aeiou" else "a ") + a)
                else:
                    pretty.append(a)
            text += " with " + ", ".join(pretty)
        for c in clauses:
            c = c.strip()
            if not c:
                continue
            # attach with comma
            text += ", " + c

        # cleanup
        text = text.replace("  ", " ").replace(" ,", ",").strip()
        # Capitalize first letter only
        if text:
            text = text[0].upper() + text[1:]
        if text and not text.endswith("."):
            text += "."
        return (text,)




class RealisticPromptSubjectFemale:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                # Core
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
                "prompt_style": (["flux", "pony"], {"default": "flux"}),
                # Identity
                "age": (AGES, {"default": "25"}),
                "ethnicity": (ETHNICITIES, {"default": "Caucasian"}),
                # Body & Anatomy
                "body_type": (TEST_BODY_TYPES, {"default": "None"}),
                "skin_texture": (TEST_SKIN, {"default": "None"}),
                "breast_size": (TEST_BREAST_SIZES, {"default": "None"}),
                "breast_shape": (TEST_BREAST_SHAPES, {"default": "None"}),
                "nipples": (TEST_NIPPLES, {"default": "None"}),
                # Hair & Eyes
                "hair_color": (TEST_HAIR_COLORS, {"default": "None"}),
                "hair_style": (TEST_HAIR_STYLES, {"default": "None"}),
                "eye_color": (TEST_EYE_COLORS, {"default": "None"}),
                # Outfit
                "clothing": (TEST_CLOTHING, {"default": "None"}),
                "clothing_color": (TEST_COLORS, {"default": "None"}),
                "material": (MATERIALS, {"default": "None"}),
                "headwear": (TEST_HEADWEAR, {"default": "None"}),
                "shoes": (TEST_FOOTWEAR, {"default": "None"}),
                "accessories": (TEST_ACCESSORIES, {"default": "None"}),
                # Pose
                "pose": (TEST_POSES, {"default": "None"}),
            },
            "optional": {
                # Face & Hair details
                "hair_length": (HAIR_LENGTHS, {"default": "None"}),
                "face_shape": (FACE_SHAPES, {"default": "None"}),
                "expression": (TEST_EXPRESSIONS, {"default": "None"}),
                "expression_mode": (["any", "positive only", "negative only"], {"default": "any"}),
                # Body & Skin details
                "skin_sheen": (SKIN_SHEEN, {"default": "None"}),
                "leg_feature": (LEG_FEATURES, {"default": "None"}),
                "butt_feature": (BUTT_FEATURES, {"default": "None"}),
                "pubic_hair": (PUBIC_HAIR, {"default": "None"}),
                # Outfit details
                "clothing_state": (CLOTHING_STATES, {"default": "None"}),
                "clothing_fit": (CLOTHING_FIT, {"default": "None"}),
                "extra_clothing_tags": ("STRING", {"multiline": True, "default": ""}),
                # Mood & Interaction
                "intensity": (INTENSITY_LEVELS, {"default": "None"}),
                "arousal": (AROUSAL_STATES, {"default": "None"}),
                "viewer_relation": (VIEWER_RELATION, {"default": "None"}),
                "tease_action": (TEASE_ACTIONS, {"default": "None"}),
                "lewd_focus": (LEWD_FOCUS, {"default": "None"}),
                "genital_visibility": (GENITAL_VISIBILITY, {"default": "None"}),
                # NSFW Actions
                "solo_nsfw": (TEST_SOLO_NSFW, {"default": "None"}),
                "cum": (TEST_CUM, {"default": "None"}),
                # Custom
                "custom_tags": ("STRING", {"multiline": True, "default": ""}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("subject_prompt",)
    FUNCTION = "generate_subject"
    CATEGORY = "Realistic Prompt Generator"

    def generate_subject(self, seed, age, ethnicity, body_type, skin_texture,
                        hair_color, hair_style, eye_color, clothing, clothing_color,
                        material, headwear, shoes, accessories,
                        pose, breast_size, breast_shape, nipples,
                        custom_tags="",
                        leg_feature="None", butt_feature="None", pubic_hair="None",
                        face_shape="None", expression="None", expression_mode="any",
                        hair_length="None", cum="None", solo_nsfw="None",
                        extra_clothing_tags="", prompt_style="flux",
                        intensity="None", clothing_state="None", clothing_fit="None", lewd_focus="None",
                        arousal="None", skin_sheen="None", genital_visibility="None",
                        viewer_relation="None", tease_action="None"):
        clothing_for_gen, color_for_gen = _apply_color_material(
            clothing, clothing_color, material, seed, clothing_pool=TEST_CLOTHING
        )
        gen = RealisticPromptSubject()
        return gen.generate_subject(
            seed=seed, gender="female", age=age, ethnicity=ethnicity,
            body_type=body_type, skin_texture=skin_texture,
            hair_color=hair_color, hair_style=hair_style, eye_color=eye_color,
            clothing=clothing_for_gen, clothing_color=color_for_gen,
            headwear=headwear, shoes=shoes, accessories=accessories,
            pose=pose, breast_size=breast_size, breast_shape=breast_shape, nipples=nipples,
            custom_tags=custom_tags,
            leg_feature=leg_feature, butt_feature=butt_feature, pubic_hair=pubic_hair,
            face_shape=face_shape, expression=expression, expression_mode=expression_mode,
            hair_length=hair_length, cum=cum, solo_nsfw=solo_nsfw,
            extra_clothing_tags=extra_clothing_tags,
            prompt_style=prompt_style,
            intensity=intensity, clothing_state=clothing_state, clothing_fit=clothing_fit, lewd_focus=lewd_focus,
            arousal=arousal, skin_sheen=skin_sheen, genital_visibility=genital_visibility,
            viewer_relation=viewer_relation, tease_action=tease_action
        )


class RealisticPromptSubjectMale:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                # Core
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
                "prompt_style": (["flux", "pony"], {"default": "flux"}),
                # Identity
                "age": (AGES, {"default": "25"}),
                "ethnicity": (ETHNICITIES, {"default": "Caucasian"}),
                # Body & Skin
                "body_type": (MALE_BODY_TYPES, {"default": "None"}),
                "skin_texture": (SKIN_TYPES, {"default": "None"}),
                # Hair & Eyes
                "hair_color": (HAIR_COLORS, {"default": "None"}),
                "hair_style": (MALE_HAIRSTYLES, {"default": "None"}),
                "eye_color": (EYE_COLORS, {"default": "None"}),
                # Outfit
                "clothing": (CLOTHING, {"default": "None"}),
                "clothing_color": (COLORS, {"default": "None"}),
                "material": (MATERIALS, {"default": "None"}),
                "headwear": (HEADWEAR, {"default": "None"}),
                "shoes": (FOOTWEAR, {"default": "None"}),
                "accessories": (ACCESSORIES, {"default": "None"}),
                # Pose
                "pose": (ALL_POSES, {"default": "None"}),
            },
            "optional": {
                # Face & Hair details
                "hair_length": (HAIR_LENGTHS, {"default": "None"}),
                "face_shape": (FACE_SHAPES, {"default": "None"}),
                "expression": (EXPRESSIONS, {"default": "None"}),
                "expression_mode": (["any", "positive only", "negative only"], {"default": "any"}),
                # Body & Skin details
                "skin_sheen": (SKIN_SHEEN, {"default": "None"}),
                "leg_feature": (LEG_FEATURES, {"default": "None"}),
                "butt_feature": (BUTT_FEATURES, {"default": "None"}),
                "pubic_hair": (PUBIC_HAIR, {"default": "None"}),
                # Outfit details
                "clothing_state": (CLOTHING_STATES, {"default": "None"}),
                "clothing_fit": (CLOTHING_FIT, {"default": "None"}),
                "extra_clothing_tags": ("STRING", {"multiline": True, "default": ""}),
                # Mood & Interaction
                "intensity": (INTENSITY_LEVELS, {"default": "None"}),
                "arousal": (AROUSAL_STATES, {"default": "None"}),
                "viewer_relation": (VIEWER_RELATION, {"default": "None"}),
                "tease_action": (TEASE_ACTIONS, {"default": "None"}),
                "lewd_focus": (LEWD_FOCUS, {"default": "None"}),
                "genital_visibility": (GENITAL_VISIBILITY, {"default": "None"}),
                # NSFW Actions
                "solo_nsfw": (SOLO_NSFW, {"default": "None"}),
                "cum": (CUM_OPTIONS, {"default": "None"}),
                # Custom
                "custom_tags": ("STRING", {"multiline": True, "default": ""}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("subject_prompt",)
    FUNCTION = "generate_subject"
    CATEGORY = "Realistic Prompt Generator"

    def generate_subject(self, seed, age, ethnicity, body_type, skin_texture,
                        hair_color, hair_style, eye_color, clothing, clothing_color,
                        material, headwear, shoes, accessories, pose,
                        custom_tags="",
                        leg_feature="None", butt_feature="None", pubic_hair="None",
                        face_shape="None", expression="None", expression_mode="any",
                        hair_length="None", cum="None", solo_nsfw="None",
                        extra_clothing_tags="", prompt_style="flux",
                        intensity="None", clothing_state="None", clothing_fit="None", lewd_focus="None",
                        arousal="None", skin_sheen="None", genital_visibility="None",
                        viewer_relation="None", tease_action="None"):
        clothing_for_gen, color_for_gen = _apply_color_material(
            clothing, clothing_color, material, seed, clothing_pool=CLOTHING
        )
        gen = RealisticPromptSubject()
        return gen.generate_subject(
            seed=seed, gender="male", age=age, ethnicity=ethnicity,
            body_type=body_type, skin_texture=skin_texture,
            hair_color=hair_color, hair_style=hair_style, eye_color=eye_color,
            clothing=clothing_for_gen, clothing_color=color_for_gen,
            headwear=headwear, shoes=shoes, accessories=accessories,
            pose=pose, breast_size="None", breast_shape="None", nipples="None",
            custom_tags=custom_tags,
            leg_feature=leg_feature, butt_feature=butt_feature, pubic_hair=pubic_hair,
            face_shape=face_shape, expression=expression, expression_mode=expression_mode,
            hair_length=hair_length, cum=cum, solo_nsfw=solo_nsfw,
            extra_clothing_tags=extra_clothing_tags,
            prompt_style=prompt_style,
            intensity=intensity, clothing_state=clothing_state, clothing_fit=clothing_fit, lewd_focus=lewd_focus,
            arousal=arousal, skin_sheen=skin_sheen, genital_visibility=genital_visibility,
            viewer_relation=viewer_relation, tease_action=tease_action
        )





# --- FLUX-DETAILED SEX / TOY SCENARIOS ---
# Every entry is plain photographic English: visible geometry, clear camera line of sight,
# explicit limb placement, no clinical jargon, no "or" choices, and no negations.
# Dropdown value is injected into the prompt with its leading subject prefix trimmed when subjects are wired.


SCENARIOS_SOLO = [
    "Random", "None",
    # self-touch (no toys)
    "a woman lying flat on her back on a bed with her shoulders resting on the mattress, knees bent up and fallen wide open, left hand between her thighs with two fingers touching her pussy, right arm resting on the sheet beside her hip, head on a pillow with her chin slightly tilted up, viewed from a low front angle between her open legs",
    "a woman sitting on the edge of a bed with both bare feet on the floor and knees open wide, torso leaned back and supported on her right palm, left hand reaching between her thighs with fingers rubbing her clitoris, shoulders relaxed, eyes looking down at her hand, viewed from a front three-quarter angle",
    "a woman on a bed on her hands and knees with wrists under her shoulders and knees under her hips, lower back arched deep so her hips sit high, right hand reaching back between her thighs from behind to finger her pussy, head turned over her left shoulder toward the camera, viewed from a low rear three-quarter angle",
    "a woman standing in a shower stall under running water, left forearm braced horizontally against the wet tile wall at head height, right hand between her legs rubbing her pussy, bare feet planted shoulder-width on the wet floor, water streaming over her shoulders, collarbones, and down her back",
    "a woman lying face down on her stomach on a bed with a pillow tucked under her hips lifting her pelvis, chest and one cheek resting on the mattress, left arm bent near her head, right hand slipped underneath between the pillow and her hips to touch her pussy, viewed from a low side angle",
    "a woman sitting deep in an armchair with her knees spread wide over the padded armrests, right hand between her thighs rubbing her clitoris, left hand gripping the armrest, shoulder blades pressed into the chair back, viewed from a front angle facing her open thighs",
    # glass / mirror / furniture (no toys)
    "a woman inside a shower stall pressed tightly chest-first against the wet clear glass door, both breasts flattened against the glass, palms flat at shoulder height on the glass, cheek turned sideways, water streaming down her back, photographed from outside the glass looking in",
    "a woman standing inside a shower stall pressed side-on against the wet clear glass wall, her right breast and right hip flattened against the transparent glass, right forearm braced on the glass, left hand on the tile wall, water running over her skin, photographed through the glass",
    "a woman bent forward inside a shower stall with both breasts and forearms pressed flat against the wet clear glass door, hips pushed back away from the glass, feet planted wide, water cascading over her lower back and thighs, photographed from outside the glass",
    "a woman standing sideways in front of a full-length mirror, left palm flat against the glass, right hand between her thighs touching her pussy, head turned to watch her reflection in the mirror, weight shifted onto her left leg",
    "a woman pressed chest-first against a full-length bedroom mirror, both breasts flattened against the glass, both palms high on the mirror surface, one cheek resting against the glass, bare feet together on the floor, her front clearly visible in the reflection",
    "a woman bent forward over a bathroom sink, both hands gripping the left and right edges of the basin, elbows slightly bent, lower back arched deep, hips pushed back from the cabinet, looking up into the mirror above the sink, viewed from a rear three-quarter angle",
    "a woman sitting on a kitchen counter with her knees spread wide, heels resting against the cupboard doors below, both hands planted behind her on the counter lifting her chest, feet off the floor, looking toward the camera",
    "a woman straddling the padded armrest of a sofa, left foot planted on the floor, right knee resting on the seat cushion, both hands braced on the sofa back for balance, torso leaned slightly forward",
    "a woman sitting on top of a running washing machine, inner thighs pressed tight against the flat metal lid, both hands resting on her knees, torso upright, bare feet dangling above the floor, viewed from the front",
    "a woman lying flat on her back at the edge of a bed with her hips right at the mattress edge, knees bent and pulled back toward her shoulders, both hands holding the backs of her thighs to spread herself wide open toward a low front-facing camera between her legs",
    "a woman kneeling on a bed and folded forward so her chest and one cheek rest flat on the mattress, hips raised high, both hands reaching back to pull her buttocks wide apart, looking back over her shoulder toward a low rear camera",
    "a woman lying flat on her back on a dark towel on the floor, entire body glossy with oil, left arm stretched above her head, right hand between her thighs touching her pussy, highlights gleaming across her breasts, stomach, and thighs",
    "a woman standing on a bath mat right outside a shower, wet skin covered in water droplets, a white bath towel draped loosely over her shoulders and hanging wide open in front, wet hair clinging to her neck",
    "a woman sitting in an office chair rolled back from a desk, skirt bunched up around her waist, right hand slipped underneath the skirt between her open thighs, left hand resting on the desk beside a keyboard, viewed from a front three-quarter angle",
    "a woman sitting in a reclined car driver's seat, jeans unbuttoned and pulled open at the front, right hand slipped inside her underwear between her thighs, left hand resting on her outer thigh, doors closed, natural daylight coming through the car windows",
    # caught / spying
    "a woman on a bed mid-self-touch with her knees spread wide and right hand between her legs, while a second person stands in the half-open doorway behind her with one hand on the doorknob, deep focus showing both the woman on the bed in the foreground and the doorway behind her",
    "a narrow voyeuristic view through a slightly cracked-open door: a woman on a bed centered in the bright gap, relaxed and unaware, dark vertical edges of the door and doorframe framing both sides of the foreground",
    "a woman standing in front of a full-length mirror holding a phone in one hand taking a nude mirror selfie, body angled toward the glass, with a second person visible in the background of the mirror reflection standing in the doorway behind her",
    "a woman kneeling upright on a bed looking back over her shoulder at the camera, panties pulled tightly up between her pussy lips and wedged deep into her cleft, hips angled back toward a low rear camera",
    # peeing
    "a woman squatting low on the floor with her bare feet planted wide and knees spread apart, hands resting on her knees for balance, peeing straight down into a clear puddle on the floor between her feet, visible stream of urine, viewed from a low front angle",
    "a woman standing upright with her feet planted wider than shoulder-width and knees slightly bent, hands resting on her hips, peeing straight down between her open thighs into a puddle on the floor, visible stream of urine, viewed from a low front angle",
    "a woman lying flat on her back with her knees pulled back and legs spread wide open toward a low front camera, both hands holding the backs of her thighs, peeing freely with a clear stream of urine arching down from between her thighs",
    "a woman lying flat on her back on a bed with her eyes closed, one hand cupping her own breast and the other hand resting between her spread thighs, fingering her pussy",
    "a woman sitting on the edge of a bed with her knees spread wide, leaning back on one palm while sliding two fingers of her other hand inside her pussy",
    "a woman kneeling on all fours on a bed, reaching one hand back between her thighs to finger her pussy from behind while arching her back",
    "a woman standing in front of a full-length mirror, lifting her shirt to expose her bare breasts while squeezing both nipples with her fingers",
    "a woman sitting in a leather armchair with one leg draped over the armrest, sliding her fingers under the waistband of her panties to rub her clit",
    "a woman lying on her stomach on a bed with her hips slightly raised, sliding one hand underneath herself to rub her clit against the mattress",
    "a woman standing in a steamy glass shower, leaning one forearm against the wet tile wall while reaching her other hand between her thighs to finger her pussy under the spray",
    "a woman reclining in a bubble-filled bathtub, knees resting on the tub edges as she reaches down into the warm water to rub her clit",
    "a woman sitting cross-legged on a living room rug, pulling her panties aside with one hand and spreading her labia open with the other",
    "a woman lying on her back on a couch with her legs propped up on the backrest, rubbing her clit in slow circles with two fingers",
    "a woman sitting on a wooden kitchen stool, leaning forward with her knees apart and both hands cupping her bare breasts",
    "a woman standing in a sunlit bedroom, slowly peeling her wet bikini bottoms down past her thighs while looking over her shoulder at the camera",
    "a woman lying on her side on a bed with her top knee drawn up, reaching down with her upper hand to finger her pussy while biting her lip",
    "a woman sitting on a toilet with her panties pooled around her ankles, leaning forward with her elbows on her knees, looking up at the camera",
    "a woman standing on a balcony at night, lifting her skirt with one hand to expose her bare pussy while resting her other hand on the railing",
    "a woman lying on her back on a bed with her ankles crossed behind her head in a deep stretch, exposing her open pussy to a front camera",
    "a woman kneeling upright on a bed, pressing her bare breasts together with both forearms while looking down at her cleavage",
    "a woman sitting on a washing machine with her knees apart, gripping the front edge as the vibration makes her arch her back",
    "a woman lying on her back on a massage table, glistening body oil coating her skin as she runs both oiled hands over her breasts and stomach",
    "a woman standing in a doorway, leaning back against the frame with one knee bent and one hand slipped inside her tight denim shorts",
    "a woman sitting on a car backseat with one leg propped on the headrest, pulling her skirt up to her waist and rubbing her clit",
    "a woman lying on a beach towel on a secluded sandy shore, untying the strings of her bikini top to expose her bare breasts to the sun",
    "a woman kneeling on a yoga mat in a deep child's pose, hips raised high and buttocks spread, looking back over her shoulder",
    "a woman sitting on a piano bench, leaning back on both hands with her bare feet on the floor and knees spread wide",
    "a woman lying on her back on a bed with a pillow tucked under her hips, spreading her labia wide with two fingers of each hand",
    "a woman standing in front of a bedroom window, sheer curtains behind her as she unhooks her bra and lets it slide off her shoulders",
    "a woman sitting on a wooden desk edge, leaning back on her palms with her heels hooked on the edge and thighs wide open",
    "a woman lying on her stomach on a bed, kicking her heels up playfully while looking over her shoulder and squeezing her own buttocks",
    "a woman kneeling on a bed with her chest pressed flat to the mattress and hips raised high, reaching back to spread her buttocks apart",
    "a woman sitting in a hammock, swaying gently with her knees bent and one hand resting between her thighs",
    "a woman standing in a walk-in closet, trying on a sheer lace bodysuit while pulling the crotch fabric aside to expose her pussy",
    "a woman lying on her back on a bed, holding a hand mirror between her spread knees to look closely at her own pussy",
    "a woman sitting on a staircase step, leaning back against the banister with her knees apart and one hand inside her panties",
    "a woman lying on her side on a couch, trailing one fingertip slowly from her collarbone down between her breasts to her navel",
    "a woman standing under an outdoor waterfall, wet hair slicked back as she arches her back and cups her bare breasts",
    "a woman sitting on a gym mat, stretching one leg straight out to the side in a split while leaning forward toward the camera",
    "a woman lying on her back on a bed, pinching her own nipples gently while arching her lower back off the mattress",
    "a woman kneeling on a bed, leaning forward to lick her own nipple while cradling her breast with both hands",
    "a woman sitting on a wooden chair backwards, resting her chin on the backrest while looking back at the camera with her bare back exposed",
    "a woman lying on her back on a bed, sliding three fingers deep inside her pussy with her eyes rolled back in pleasure",
    "a woman standing in a dimly lit hallway, pulling her dress hem up to her hips to reveal she is wearing no panties underneath",
    "a woman sitting on a hotel bed edge, slowly rolling a sheer thigh-high stocking up her leg while looking at the camera",
    "a woman lying on her stomach on a rug, propping her chin in her hands while flexing her bare buttocks toward a low rear camera",
    "a woman standing in a kitchen, leaning back against the counter with one foot resting on a chair, rubbing her clit through her wet panties",
    "a woman sitting in a hot tub, leaning back with her arms stretched along the edge and water lapping over her bare breasts",
    "a woman lying on her back on a bed, holding her own thighs wide apart and spitting onto her fingers before touching her clit",
    "a woman kneeling on a bed, wearing only thigh-high socks as she sits back on her heels and cups her breasts",
    "a woman standing in a bathroom, leaning over the sink to look into the mirror while squeezing her bare breasts together",
    "a woman lying on her side on a bed, pressing a folded pillow tightly between her thighs and grinding her hips against it",
    "a woman sitting on a leather ottoman, leaning back with one hand behind her head and the other hand rubbing her clit",
    "a woman standing in a sunlit garden, lifting her sundress skirt slightly to show her bare thighs and lace panties",
    "a woman lying on her back on a bed, wearing a sheer open robe with nothing underneath, legs parted toward the camera",
    "a woman sitting on a bed, bending forward to kiss her own knee while trailing her fingers along her inner thigh",
    "a woman kneeling on all fours on a rug, looking straight back between her legs at a low rear camera",
    "a woman lying on her back on a bed, gently slapping her own bare breast while biting her lower lip",
    "a woman standing in a bedroom, holding a silk scarf tied loosely around her own wrists as she poses",
    "a woman sitting on a window sill, knees drawn up to her chest, looking out at the rain with her bare shoulders exposed",
    "a woman lying on her back on a bed, using one hand to rub her clit and the other to tug gently on her own hair",
    "a woman standing in a shower, lathering soap foam over her bare breasts and stomach with both hands",
    "a woman sitting on a bed, leaning back on her elbows with her legs lifted in a V-shape, exposing her pussy",
    "a woman lying on her stomach on a bed, sliding one hand down between her buttocks to press a fingertip against her asshole",
    "a woman standing in front of a mirror, taking a selfie from a low angle while wearing only an unbuttoned oversized shirt",
    "a woman sitting on a couch, resting her bare feet on the coffee table while sliding her fingers inside her pussy",
    "a woman lying on her back on a bed, holding her breasts up with both palms toward the camera",
    "a woman kneeling on a bed, arching her back and resting her hands on her own hips while looking at the camera",
    "a woman standing in a bedroom, slowly unzipping the back of her dress and letting it fall to her waist",
    "a woman lying on her back on a bed, trembling after climax with her hand still resting lightly over her pussy",
    "a woman sitting on a bed, pulling her wet hair over one shoulder while resting her hands on her bare thighs",
    "a woman lying on her side on a bed, curled slightly with one hand resting on her hip and skin flushed with light sweat",
    "a woman standing in a sunlit room, stretching both arms overhead and arching her back in a sheer camisole",
    "a woman lying on her back on a bed, eyes half-closed, breathing softly with her chest flushed after orgasm",
    "a woman sitting cross-legged on a bed, smiling softly at the camera with her hands resting on her bare knees",
]

SCENARIOS_SOLO_TOYS = [
    "Random", "None",
    # dildo - vaginal (visible geometry only, explicit camera line of sight)
    "a woman lying flat on her back on a bed with her knees pulled toward her chest and spread wide, right hand gripping the flared base of a dildo inserted deep into her vagina so only the lower third of the shaft and the flared base are visible outside between her thighs, left hand gripping the bedsheet, viewed from a low front angle between her legs",
    "a woman kneeling upright on a mattress straddling a suction-cup dildo stuck vertically to the bed, lowering her hips down onto it with most of the shaft inside her vagina and the base flat on the sheet between her knees, both hands resting on her thighs, torso upright, viewed from a low front angle",
    "a woman sitting on the edge of a bed with both feet on the floor and knees spread wide, leaning back on her left palm while her right hand grips the base of a dildo partially inserted into her vagina, the exposed lower shaft and flared base clearly visible between her thighs, viewed from the front",
    "a woman lying flat on her back on a bed with her head on a pillow and knees spread wide, a dildo pushed all the way into her vagina with only its flared base visible flush between her thighs, one hand holding the base steady in place, viewed from a low front angle between her legs",
    # dildo - anal (visible geometry only, explicit camera line of sight)
    "a woman on her hands and knees on a bed with her knees spread wide and hips raised high, left forearm braced on the mattress, right hand gripping the flared base of a dildo inserted deep into her anus so only the base and a small piece of shaft remain visible between her buttocks, viewed from a low rear three-quarter angle",
    "a woman sitting on the edge of a bed lowering her hips down onto a vertical suction-cup dildo stuck flat on the mattress between her feet, the shaft entering her anus with the base pressed to the sheet, both hands planted behind her on the mattress, viewed from a low rear side angle",
    "a woman lying on her left side on a bed with her bottom leg straight and right knee pulled up toward her chest, right hand reaching behind her buttocks gripping the base of a slim dildo inserted into her anus with only the base visible outside, viewed from a low rear angle",
    # vibrator
    "a woman sitting deep in an armchair with her knees spread wide, holding a vibrator by its handle in her right hand and pressing the rounded vibrating head firmly against her clitoris, left hand gripping the armrest, back arched, viewed from the front facing her open thighs",
    "a woman lying flat on her back on a bed with her knees bent and open wide, holding a vibrator by its handle in her right hand resting on her lower belly while pressing its vibrating head firmly against her clitoris, mouth slightly open, viewed from a low front angle",
    "a woman lying flat on her back on a bed with her knees drawn up and open, holding a large wand vibrator by its long handle and pressing the wide rounded head directly against her clitoris, toes curled, viewed from a low front angle between her legs",
    "a woman standing with one bare foot resting up on a wooden chair, her skirt pulled up high around her waist with her left hand, right hand holding a vibrator by its handle and pressing the vibrating head directly against her pussy, viewed from a front three-quarter angle",
    # vibrator + plug combo
    "a woman lying flat on her back on a bed with her knees pulled back and spread wide, holding a wand vibrator by its handle with the rounded head pressed against her clitoris, while wearing a butt plug fully inserted in her anus with only its smooth flared base resting flush between her buttocks, viewed from a low front angle between her legs",
    # butt plug
    "a woman lying flat on her back on a bed with both knees pulled back toward her shoulders and held wide open by her hands, hips tilted up toward a low front camera between her legs, wearing a butt plug fully inserted in her anus with only its wide flared base visible resting flush against her skin between her buttocks",
    "a woman kneeling upright on a rug with her hands resting on her heels, wearing a butt plug fully inserted in her anus with its wide flared base resting flush between her cheeks, looking back over her right shoulder toward a low rear camera",
    "a woman on her hands and knees on a bed with her hips raised high and face lowered toward the mattress, reaching back with her right hand to press on the wide flared base of a butt plug worn fully inside her anus, only the flared base visible under her fingers, viewed from a low rear angle",
    # dragon dildo
    "a woman lying flat on her back on a bed with her knees bent and spread wide, gripping a thick sculpted dragon dildo by its wide flared base as the shaft stretches into her vagina, the lower ridged section and oversized base clearly visible outside between her thighs, viewed from a low front angle between her legs",
    "a woman on her hands and knees on a bed with her hips raised high and left forearm braced on the mattress, right hand gripping the wide flared base of a sculpted dragon dildo inserted deep into her anus with the thick lower shaft and wide base visible outside against her buttocks, viewed from a low rear three-quarter angle",
    "a woman kneeling upright on a bed lowering her hips down onto a thick sculpted dragon dildo standing upright on its wide flared base on the mattress, the sculpted shaft entering her vagina while the heavy base stays flat on the sheet between her knees, both hands resting on her thighs, viewed from a low front angle",
    # machines
    "a woman reclining on a padded leather bench with her knees spread wide on padded leg rests, a motorized thrusting machine positioned on the floor between her legs with its piston rod lined up straight into her vagina, both hands gripping the sides of the bench, viewed from a low front three-quarter angle",
    "a woman on her hands and knees on a bed with her forearms flat on the mattress and head lowered, a motorized sex machine positioned behind her with its piston rod thrusting straight into her anus, hips aligned to the machine, viewed from a low rear side angle",
    "a woman sitting upright straddling a sybian ride-on vibrator machine, one knee down on each side of the boxy machine base, the rounded vibrating saddle pad pressed flush against her pussy, torso vertical, both hands resting on her thighs, viewed from a front three-quarter angle",
    "a woman lying on her back on a couch with her legs open, holding a wand vibrator against her clit with one hand while pinching her nipple with the other",
    "a woman sitting on a wooden chair with a suction-cup dildo stuck to the seat, riding it slowly while gripping the backrest",
    "a woman standing in a shower with a dildo suction-cupped to the wet tile wall, backing onto it with her hands braced on the wall",
    "a woman lying on her back on a bed with a glass dildo held in her right hand, sliding the smooth clear shaft into her pussy",
    "a woman kneeling on all fours on a bed with a jeweled butt plug seated in her anus, looking back over her shoulder at the camera",
    "a woman lying on her side on a bed with her top leg raised, holding a bullet vibrator against her clit while biting her lip",
    "a woman sitting on the edge of a bathtub, holding a waterproof vibrator against her pussy while leaning back on one palm",
    "a woman lying on her back on a bed with a rabbit vibrator inside her pussy, gripping the handle as its bunny ears press against her clit",
    "a woman standing in front of a full-length mirror, holding a wand vibrator against her clit while watching her own reflection",
    "a woman lying on her stomach on a bed with her hips raised, pressing a wand vibrator between her thighs against her clit",
    "a woman sitting cross-legged on a rug, sliding a slender pink dildo slowly in and out of her pussy",
    "a woman lying on her back on a bed with her ankles resting on pillows, inserting a string of anal beads one bead at a time",
    "a woman kneeling upright on a bed, sucking on a realistic dildo held in both hands while looking up at the camera",
    "a woman lying on her back on a bed with a suction clitoral stimulator pressed over her clit, arching her back in pleasure",
    "a woman sitting on a desk edge with her knees spread, holding a wand vibrator against her clit over her sheer lace panties",
    "a woman lying on her back on a bed with nipple clamps connected by a silver chain, tugging the chain gently while fingering her pussy",
    "a woman kneeling on all fours on a rug, using one hand to thrust a curved G-spot dildo into her pussy from behind",
    "a woman lying on her side on a couch, holding a vibrating egg against her clit while pressing her other hand over her mouth",
    "a woman sitting on a toilet with her knees apart, holding a small bullet vibrator against her clit",
    "a woman lying on her back on a bed with a spreader bar between her ankles, using a wand vibrator on her clit",
    "a woman standing in a bedroom, wearing a remote-controlled panty vibrator under her skirt and holding the remote in her hand",
    "a woman lying on her back on a bed with a double-ended dildo, one end inside her pussy and the other held in her hand",
    "a woman kneeling on a bed, riding a thick silicone dildo suction-cupped to a wooden stool",
    "a woman lying on her back on a bed with a blindfold over her eyes, sliding a glass dildo into her pussy",
    "a woman sitting in a leather armchair, leaning back with one leg over the armrest while pressing a wand vibrator to her clit",
    "a woman lying on her stomach on a bed, wearing a tail butt plug between her buttocks while looking back at the camera",
    "a woman standing in a doorway, leaning back against the frame while holding a bullet vibrator inside her panties",
    "a woman lying on her back on a bed with a vibrating dildo inside her pussy, holding the base steady with both hands",
    "a woman kneeling on all fours on a bed, slowly pulling a string of anal beads out of her anus",
    "a woman sitting on a bed with her back against the headboard, using a wand vibrator on her clit while spreading her labia with her free hand",
    "a woman lying on her back on a massage table, oiled skin glistening as she slides a glass dildo into her pussy",
    "a woman standing in a kitchen, leaning back against the counter while pressing a wand vibrator against her clit",
    "a woman lying on her back on a bed with a large black dildo inside her pussy, gripping the base with both hands",
    "a woman kneeling on a yoga mat, lowering her hips onto a dildo suction-cupped to the floor",
    "a woman lying on her side on a bed, holding a suction toy over her clit with her eyes closed",
    "a woman sitting on a piano bench, leaning back on one hand while sliding a slender vibrator into her pussy",
    "a woman lying on her back on a bed with a metal butt plug in her anus, fingering her pussy with one hand",
    "a woman standing in a walk-in closet, holding a wand vibrator against her clit while wearing only lingerie stockings",
    "a woman lying on her back on a bed, pressing a wand vibrator against her nipple while rubbing her clit with her fingers",
    "a woman kneeling on a bed, riding a curved dildo suction-cupped to the mattress while cupping her own breasts",
    "a woman lying on her back on a bed with her legs lifted straight up, thrusting a dildo deep into her pussy",
    "a woman sitting on a car backseat, leaning back while holding a bullet vibrator against her clit",
    "a woman lying on her stomach on a rug, a jeweled butt plug visible between her buttocks as she props her chin in her hands",
    "a woman standing in a shower, holding a waterproof wand vibrator against her clit under the warm water",
    "a woman lying on her back on a bed, using a dual-ended vibrator with one end in her pussy and the other in her anus",
    "a woman kneeling on all fours on a bed, a motorized sex machine positioned behind her thrusting a dildo into her pussy",
    "a woman lying on her back on a bed, a sex machine positioned at the foot of the bed thrusting a dildo into her anus",
    "a woman sitting on a sybian machine, leaning forward over the handlebars as the vibrating saddle stimulates her clit",
    "a woman lying on her back on a bed, wearing a collar and leash while holding a wand vibrator against her clit",
    "a woman sitting on a bed edge, sliding a small vibrating bullet into her pussy while biting her lip",
    "a woman lying on her back on a bed with her knees pulled to her chest, inserting a tapered butt plug into her anus",
    "a woman standing in front of a mirror, sucking on a dildo suction-cupped to the glass",
    "a woman lying on her side on a bed, thrusting a realistic dildo into her pussy from behind",
    "a woman sitting on a couch, resting her feet on the coffee table while using a suction toy on her clit",
    "a woman lying on her back on a bed, holding a wand vibrator against her clit while her thighs tremble",
    "a woman kneeling on a bed, leaning back on her heels while sliding a glass dildo in and out of her pussy",
    "a woman lying on her back on a bed, wearing sheer lace panties pulled aside with a vibrator pressed to her clit",
    "a woman sitting on a wooden chair, leaning back with a rabbit vibrator inside her pussy",
    "a woman lying on her stomach on a bed, pressing a bullet vibrator against her clit while gripping the sheets",
    "a woman standing in a bedroom, holding a dildo in each hand and licking the tip of one",
    "a woman lying on her back on a bed, a dragon dildo resting beside her hip as she fingers herself",
    "a woman kneeling on a bed, sliding a slender glass dildo into her anus while arching her back",
    "a woman lying on her back on a bed, holding a wand vibrator against her clit through a thin silk sheet",
    "a woman sitting on a bathtub edge, riding a dildo suction-cupped to the porcelain",
    "a woman lying on her side on a rug, holding a vibrating dildo inside her pussy",
    "a woman standing on a balcony at night, holding a small bullet vibrator discreetly inside her panties",
    "a woman lying on her back on a bed, using a wand vibrator on her clit while holding a pillow over her face",
    "a woman kneeling on all fours on a bed, a dildo suction-cupped to the headboard as she sucks it",
    "a woman sitting cross-legged on a bed, holding a suction toy over her clit while watching herself in a hand mirror",
    "a woman lying on her back on a bed, a butt plug in her anus and a dildo in her pussy, hands resting on her thighs",
    "a woman standing in a shower, sliding a smooth glass dildo into her pussy while leaning against the glass",
    "a woman lying on her back on a bed, pressing a wand vibrator against her clit after climax, chest flushed",
    "a woman sitting on a bed, holding a bullet vibrator against her clit with one hand and her breast with the other",
    "a woman lying on her back on a bed, sliding a tapered silicone dildo into her anus",
    "a woman kneeling on a bed, leaning forward on her elbows while a vibrating egg hums inside her pussy",
    "a woman lying on her back on a bed, holding a wand vibrator by the cord and swinging it playfully",
    "a woman sitting on a bed, wiping a glass dildo with a towel after use",
    "a woman lying on her back on a bed, flushed and breathless after climax with a wand vibrator resting beside her thigh",
    "a woman sitting on a bed, smiling softly with a jeweled butt plug resting on the pillow beside her",
]

SCENARIOS_STRAIGHT = [
    "Random", "None",
    # rear vaginal
    "a man and a woman on a bed: the woman is on her hands and knees facing left with wrists under her shoulders and knees under her hips, while the man kneels upright directly behind her holding her hips with both hands, his hips pressed flush against her buttocks as his penis penetrates her vagina from behind, viewed from a side three-quarter angle with all four legs clearly separated on the mattress",
    "a man and a woman at a wooden table: the woman bends forward with both palms flat on the tabletop and bare feet planted on the floor, while the man stands directly behind her with his pants open, gripping her hips with both hands, his thighs pressed against the backs of her thighs as his penis penetrates her vagina from behind, viewed from a rear side angle",
    "a man and a woman standing upright together: the man stands close behind the woman with his chest pressed against her back and arms wrapped around her waist, his penis penetrating her vagina from behind, their feet staggered on the floor for balance, her head turned to the side",
    # missionary / front
    "a man and a woman on a bed: the woman lies flat on her back with her knees bent and spread wide, while the man kneels between her open legs with his palms planted on the mattress beside her shoulders and his hips pressed down against hers, penetrating her vagina, viewed from a side angle showing both bodies clearly",
    "a man and a woman at the edge of a bed: the woman lies on her back with her hips right at the mattress edge and her legs resting over the man's shoulders, while the man stands on the floor gripping her thighs and penetrating her vagina, viewed from a low side angle",
    "a man and a woman on a bed: the woman lies flat on her back with her ankles resting high on the man's shoulders, while the man kneels between her legs leaning forward over her chest and penetrating her vagina, faces close together, her hips tilted up to meet him",
    # cowgirl / reverse
    "a man and a woman on a bed: the man lies flat on his back while the woman straddles his hips upright with her knees on the mattress on each side of his waist, riding his penis inside her vagina, her hands braced on his chest and his hands gripping her hips, viewed from a front side angle",
    "a man and a woman on a bed: the man lies flat on his back while the woman straddles his hips facing toward his feet in reverse cowgirl, riding his penis inside her vagina, her hands resting on his thighs, his hands gripping her hips, her head turned back over her shoulder toward the camera",
    "a man and a woman at the edge of a bed: the man sits upright with his feet planted on the floor while the woman straddles his lap facing him, her arms wrapped around his neck and his hands under her thighs supporting her weight as she rides his penis inside her vagina",
    # anal
    "a man and a woman on a bed: the woman is on her hands and knees with her lower back arched, while the man kneels directly behind her holding her hips with both hands, his hips pressed tight against her buttocks as his penis penetrates her anus, viewed from a low rear side angle with a clear view of the point of penetration",
    "a man and a woman on a bed: the woman lies flat on her back with both knees pulled back toward her chest, while the man kneels between her legs angled downward against her raised buttocks, penetrating her anus with his hands holding her thighs, viewed from a low side angle",
    "a man and a woman on a bed: the woman lies flat on her stomach face down with her arms bent near her head, while the man lies along her back supported on his elbows and knees, penetrating her anus from behind with their legs stretched parallel along the mattress",
    "a man and a woman on a bed: the woman kneels and folds forward so her chest and one cheek rest flat on the mattress with her hips raised high, while the man kneels behind her penetrating her anus, one hand on her lower back and the other gripping her hip, viewed from a rear side angle",
    # oral
    "a man and a woman in a room: the man stands upright with his feet planted shoulder-width apart while the woman kneels on the floor directly in front of him, her lips wrapped around his erect penis, her right hand gripping the base of his shaft, his left hand resting gently on the back of her head, viewed from a side three-quarter angle",
    "a man and a woman on a bed: the man lies flat on his back with his legs open and hands resting on the sheets beside his hips, while the woman kneels between his thighs with her lips around his erect penis, her hair falling forward over her shoulders, viewed from a side three-quarter angle",
    "a man and a woman at the edge of a bed: the woman lies on her back with her hips at the mattress edge and knees spread wide, while the man kneels on the floor between her legs with his mouth pressed against her pussy, her fingers resting in his hair",
    "a man and a woman at the edge of a bed: the woman lies flat on her back with her head tilted back off the mattress edge and her hair hanging toward the floor, while the man stands right beside the edge guiding his erect penis into her open mouth from above, one hand braced on the bed frame",
    "a man and a woman on a bed: the man lies flat on his back while the woman kneels facing forward over his head with her knees on the mattress beside his ears, lowering her pussy onto his mouth, her palms braced on the headboard and his hands gripping her thighs",
    # partial clothes / risk framing
    "a man and a woman on a bed: the woman keeps her top on with her skirt pushed up around her waist and underwear pulled aside, while the man remains dressed with his pants unzipped and open, kneeling between her legs penetrating her vagina",
    "a man and a woman inside a parked car at night: the woman reclines halfway back in the passenger seat with her thighs open while the man leans across from the driver's seat with his hand between her thighs, car doors closed, warm streetlight glowing through the windows",
    "a man and a woman on a bed: the man lies flat on his back while the woman straddles his hips facing him in cowgirl position, riding his erect penis with her palms braced on his chest",
    "a man and a woman on a bed: the man lies flat on his back while the woman straddles his hips facing away in reverse cowgirl, riding his erect penis with her hands resting on his thighs",
    "a man and a woman on a bed: the woman lies flat on her back with her knees bent and open, while the man lies between her thighs in missionary position, penetrating her vagina while kissing her lips",
    "a man and a woman on a bed: the woman lies on her side with her top leg lifted, while the man lies behind her in spooning position, penetrating her vagina from behind while holding her waist",
    "a man and a woman standing against a wall: the man holds the woman up by her thighs with her legs wrapped around his waist, penetrating her vagina while she kisses his neck",
    "a man and a woman in a shower: the woman braces her palms against the wet tile wall while the man stands behind her, gripping her hips and penetrating her vagina from behind under the spray",
    "a man and a woman on a kitchen counter: the woman sits on the counter edge with her knees spread wide, while the man stands between her thighs penetrating her vagina as she grips his shoulders",
    "a man and a woman on a couch: the woman bends over the backrest while the man stands behind her, penetrating her vagina from behind while gripping her hips",
    "a man and a woman on a wooden chair: the man sits upright while the woman straddles his lap facing him, riding his erect penis with her arms wrapped around his neck",
    "a man and a woman on a wooden chair: the man sits upright while the woman straddles his lap facing away, riding his erect penis while gripping the armrests",
    "a man and a woman on a bed: the woman lies on her back with her ankles resting on the man's shoulders, while the man kneels between her hips penetrating her vagina",
    "a man and a woman on a bed: both lie on their sides in a sixty-nine position, the woman sucking the man's penis while the man licks her pussy",
    "a man and a woman on a bed: the man lies on his back while the woman straddles his waist and squeezes her bare breasts together around his erect penis in a titjob",
    "a man and a woman on a bed: the man lies on his back while the woman sits between his knees, stroking his erect penis with both hands in a handjob",
    "a man and a woman on a bed: the man lies on his back while the woman kneels between his thighs, pressing the soles of her bare feet against his erect penis in a footjob",
    "a man and a woman on a bed: the woman kneels on all fours with her back arched, while the man kneels behind her penetrating her vagina from behind in doggy style",
    "a man and a woman on a bed: the woman lies flat on her stomach while the man lies along her back, penetrating her vagina from behind in prone bone",
    "a man and a woman on a desk: the woman lies back on the wooden surface with her legs lifted, while the man stands at the edge penetrating her vagina",
    "a man and a woman in a bathtub: the man sits reclining against the tub wall while the woman sits on his lap facing away, riding his erect penis in the warm water",
    "a man and a woman on a bed: the woman lies on her back with a pillow under her hips, while the man kneels between her legs penetrating her anus in missionary",
    "a man and a woman on a bed: the man lies on his back while the woman straddles his hips in reverse cowgirl, riding his erect penis inside her anus",
    "a man and a woman on a bed: the man lies on his back while the woman straddles his hips facing him, riding his erect penis inside her anus",
    "a man and a woman on a staircase: the woman leans forward with her hands on the upper steps, while the man stands two steps below penetrating her vagina from behind",
    "a man and a woman on a washing machine: the woman sits on the front edge with her knees spread, while the man stands between her thighs penetrating her vagina",
    "a man and a woman in a hot tub: steam rises around their shoulders as the woman sits on the submerged bench and the man kneels between her knees licking her pussy",
    "a man and a woman on a massage table: oiled skin glistening as the woman lies on her stomach and the man stands at the end penetrating her vagina from behind",
    "a man and a woman on a balcony at night: the woman leans forward gripping the railing while the man stands behind her, lifting her skirt to penetrate her vagina from behind",
    "a man and a woman on a living room rug: the woman lies on her back with her legs wrapped around the man's waist as he thrusts into her vagina",
    "a man and a woman on a bed: the woman kneels on the floor beside the bed, sucking the man's penis while he sits on the mattress edge",
    "a man and a woman on a bed: the woman lies on her back while the man kneels over her chest, stroking his erect penis onto her bare breasts",
    "a man and a woman on a bed: the woman kneels on the floor looking up with her mouth open as the man stands in front of her, stroking his penis for a facial",
    "a man and a woman on a bed: the woman lies on her back with her thighs pressed together, while the man kneels over her legs thrusting his penis between her oiled thighs",
    "a man and a woman on a bed: the man sits upright against the headboard, while the woman kneels between his legs, licking along his balls and shaft",
    "a man and a woman on a bed: the woman lies on her side with her top leg raised, while the man kneels behind her penetrating her anus from behind",
    "a man and a woman on a couch: the woman lies back across the cushions while the man kneels on the floor between her knees, licking her pussy",
    "a man and a woman on a bed: the woman sits on the man's face facing away, riding his mouth while stroking his erect penis with one hand",
    "a man and a woman in a car backseat: the man sits on the seat while the woman straddles his lap facing him, riding his erect penis in the cramped space",
    "a man and a woman on a bed: the woman lies on her back with wrists tied to the headboard, while the man kneels between her thighs penetrating her vagina",
    "a man and a woman on a bed: the woman kneels on all fours with her hands bound behind her back, while the man kneels behind her gripping her hips and thrusting into her vagina",
    "a man and a woman on a bed: the woman wears sheer lingerie with crotchless panties, lying on her back while the man penetrates her vagina in missionary",
    "a man and a woman on a bed: the woman lies on her back with her knees pulled to her chest, while the man stands at the foot of the bed thrusting into her vagina",
    "a man and a woman on a bed: the man lies on his back while the woman kneels over his face in a reverse sixty-nine, sucking his penis while he licks her pussy",
    "a man and a woman on a bed: the woman sits cross-legged on the man's lap facing him in a lotus embrace, grinding slowly on his erect penis as they kiss",
    "a man and a woman on a bed: the woman lies on her back with one leg hooked over the man's shoulder, while he lies on his side penetrating her vagina",
    "a man and a woman in a sauna: sweat glistens on their bare skin as the woman bends over the wooden bench and the man penetrates her vagina from behind",
    "a man and a woman on a beach towel at sunset: the woman lies on her back while the man lies between her thighs in missionary, waves in the background",
    "a man and a woman in a tent: the woman lies on a sleeping bag while the man kneels between her legs in warm lantern light, penetrating her vagina",
    "a man and a woman on a bed: the woman kneels on all fours while the man kneels behind her, pressing his thumb against her clit while thrusting into her anus",
    "a man and a woman on a bed: the woman lies on her back while the man sits beside her, fingering her pussy while kissing her breasts",
    "a man and a woman on a bed: the woman lies on her stomach with her hips raised on a pillow, while the man kneels behind her penetrating her vagina from behind",
    "a man and a woman on a bed: the woman sits on the edge of the bed leaning back on her palms, while the man stands between her knees thrusting into her vagina",
    "a man and a woman on a bed: the man lies on his back while the woman squats over his hips in cowgirl, bouncing on his erect penis",
    "a man and a woman on a bed: the man lies on his back while the woman squats over his hips in reverse cowgirl, bouncing on his erect penis",
    "a man and a woman in a doorway: the woman leans back against the frame with one leg lifted, while the man stands in front of her penetrating her vagina",
    "a man and a woman on a piano bench: the woman sits sideways leaning back, while the man kneels on the floor between her knees licking her pussy",
    "a man and a woman on a bed: the woman lies on her back with a blindfold over her eyes, while the man kneels between her thighs licking her pussy",
    "a man and a woman on a bed: the man lies on his back while the woman lies on top of him chest to chest, grinding her hips slowly on his penis",
    "a man and a woman on a bed: the woman kneels on all fours, looking back over her shoulder as the man grips her hair and thrusts into her vagina from behind",
    "a man and a woman on a bed: the man stands beside the bed while the woman kneels on the mattress, taking his penis deep into her throat",
    "a man and a woman on a bed: the woman lies on her back with her legs spread wide, while the man kneels between her thighs, rubbing the tip of his penis against her clit",
    "a man and a woman on a bed: the woman wears thigh-high stockings and heels, lying on her back while the man penetrates her vagina in missionary",
    "a man and a woman on a couch: the woman lies on her side facing the cushions while the man lies behind her in spooning position, penetrating her vagina",
    "a man and a woman on a bed: the woman sits on the man's chest facing him, pressing her bare breasts around his erect penis while he thrusts upward",
    "a man and a woman on a bed: the woman lies on her back while the man kneels beside her head, sliding his erect penis into her mouth from the side",
    "a man and a woman on a bed: the woman kneels on all fours while the man kneels behind her, spanking her bare buttock while penetrating her vagina",
    "a man and a woman on a bed: the woman lies on her back with her ankles crossed behind the man's back, pulling him deep inside her vagina",
    "a man and a woman on a bed: the man sits upright on the mattress edge while the woman kneels on the floor between his legs, stroking and sucking his penis",
    "a man and a woman on a bed: the woman lies on her back while the man kneels between her thighs, sliding two fingers into her pussy while kissing her stomach",
    "a man and a woman on a bed: the woman lies on her stomach with her knees tucked under her, while the man kneels behind her penetrating her anus",
    "a man and a woman on a bed: the man lies on his back while the woman straddles his face, leaning forward to suck his penis in sixty-nine",
    "a man and a woman on a bed: the woman sits on the edge of the bed with her skirt lifted, while the man kneels on the floor licking her pussy",
    "a man and a woman on a bed: the man lies on his back while the woman sits on his lap facing him, leaning back as he cups her breasts",
    "a man and a woman on a bed: the woman lies on her back with her legs held high in a V-shape, while the man kneels between her hips thrusting deep",
    "a man and a woman on a bed: the man kneels behind the woman on all fours, pulling out to cum across her bare buttocks and lower back",
    "a man and a woman on a bed: the woman lies on her back with her mouth open as the man kneels over her chest, cum dripping onto her tongue",
    "a man and a woman on a bed: the woman lies on her back with her knees spread, cum pooling visibly at her pussy entrance after creampie",
    "a man and a woman on a bed: both lie on their sides facing each other after climax, skin flushed with sweat, his arm wrapped around her waist",
    "a man and a woman on a bed: the woman lies with her head resting on the man's chest after sex, both breathing softly under a thin sheet",
    "a man and a woman in a shower: both stand under the warm water after sex, kissing softly with water streaming over their shoulders",
    "a man and a woman on a bed: the woman lies on her back with her legs wrapped around the man's waist as he leans down to kiss her neck while thrusting",
]

SCENARIOS_LESBIAN = [
    "Random", "None",
    "two women on a bed: the first woman lies flat on her back on the mattress while the second woman lies face down directly on top of her, chest pressed to chest, hips stacked together, legs resting beside each other, viewed from a side three-quarter angle showing both bodies distinctly",
    "two women on a bed: the first woman lies flat on her back while the second woman lies on her side tucked close against her, resting her head on the first woman's chest with one arm draped across her waist and one knee bent over the first woman's thighs",
    "two women on a bed: the first woman lies flat on her back with her knees bent and spread wide, while the second woman lies on her stomach between those open thighs with her mouth pressed against the first woman's pussy and her hands gripping the first woman's outer thighs, viewed from a low front angle",
    "two women on a bed: both women lie on their sides facing opposite directions in a scissoring embrace, hips pressed tight together with each woman's top leg draped across the other's waist, viewed from an elevated side angle showing all four legs clearly separated",
    "two women kneeling upright face to face on a bed: they share a deep kiss with their free arms wrapped around each other's backs while the first woman reaches her right hand between the second woman's thighs to finger her pussy, both pairs of knees planted on the mattress",
    "two women at the edge of a bed: the first woman sits upright with bare feet on the floor and knees spread wide, while the second woman kneels on the floor between her open knees with her mouth pressed against the first woman's pussy and hands gripping her thighs",
    "two women on a bed lying on their sides in a sixty-nine position: heads at opposite ends, each woman with her mouth pressed against the other's pussy, legs stretched along each other's bodies, viewed from a side angle with all four arms and four legs clearly visible",
    "two women standing face to face: they hold each other tightly around the back while each presses one thigh firmly up between the other's legs, grinding their hips together in mutual tribbing with both pairs of feet planted on the floor",
    "two women standing against a wall: the first woman presses her back flat against the wall with one knee lifted outward, while the second woman presses her thigh firmly up between the first woman's open legs as they kiss, free hands braced on hip and wall for balance",
    "two women on a wooden chair: the first woman sits back in the chair with knees open while the second woman straddles her face with thighs on each side of the seated woman's head, receiving oral sex, hands braced on the chair back for balance",
    "two women in a filled bathtub: water sits around their hips as the first woman reclines with her legs open and the second woman sits close between her thighs with fingers inside her pussy, faces close together, wet shoulders and arms rising above the waterline",
    "two women on a leather couch: the first woman leans back against the cushions with one arm draped over the backrest, while the second woman straddles her lap facing her and leans down to suck on the first woman's breast, hands cupping her ribs, viewed from a side three-quarter angle",
    "two women lying on their sides in a spooning position on a bed: the second woman presses her chest against the first woman's back with one arm wrapped around her waist and her hand reaching down between the first woman's thighs to finger her pussy, viewed from a high side angle",
    "two women standing inside a steamy glass shower: warm water streams over their wet shoulders and hair as they kiss deeply, the first woman's hands gripping the second woman's waist while the second woman presses her breasts flat against the first woman's chest, viewed through the clear glass door",
    "two women on a bed: the first woman lies flat on her back with her hands gripping the second woman's hips, while the second woman squats over the first woman's face with knees planted on the mattress on either side of her head, receiving oral sex, viewed from a low side angle",
    "two women lying side by side on their backs on a bed: their shoulders and hips touch as each woman keeps one hand between her own thighs fingering herself while they turn their heads to kiss, viewed from an overhead angle showing both bodies",
    "two women on a bed: the first woman kneels on all fours with her back arched and hips raised, while the second woman kneels behind her, parting the first woman's buttocks with both hands and pressing her mouth against her asshole, viewed from a rear three-quarter angle",
    "two women on a bed: the first woman reclines against the headboard with one leg extended forward, while the second woman kneels at the foot of the bed holding the first woman's bare foot with both hands and licking along the sole and toes, viewed from a side angle",
    "two women at a wooden desk: the first woman sits on the edge of the desk leaning back on her palms with her legs hooked over the second woman's shoulders, while the second woman stands between her open thighs with her mouth pressed against the first woman's pussy, viewed from a side three-quarter angle",
    "two women on a bed in a seated lotus embrace: the first woman sits cross-legged upright while the second woman straddles her lap facing her with legs wrapped around her waist, grinding their hips together as they kiss and hold each other's shoulders, viewed from a side three-quarter angle",
    "two women on a kitchen counter: the first woman sits on the counter edge with her knees spread wide and hands braced behind her, while the second woman stands between her open thighs with her mouth pressed against the first woman's pussy, viewed from a side angle",
    "two women on a sofa: the first woman lies on her stomach across the cushions with her hips slightly raised, while the second woman kneels on the floor behind her, parting her thighs and licking her pussy from behind, viewed from a rear three-quarter angle",
    "two women in a car backseat: the first woman reclines across the seat with one leg propped up on the backrest, while the second woman kneels on the floorboard between her thighs with fingers inside her pussy, viewed from the open door",
    "two women on a living room rug: both women lie on their sides facing each other with their legs intertwined, each woman's hand reaching down to rub the other's clit while they kiss, viewed from an overhead angle",
    "two women standing in front of a full-length mirror: the first woman stands with her back pressed against the second woman's chest, watching their reflection as the second woman reaches one hand down to finger her pussy and cups her breast with the other, viewed from behind",
    "two women on a staircase: the first woman sits on a middle step with her knees open, while the second woman kneels two steps below with her mouth pressed against the first woman's pussy and hands gripping her calves, viewed from a low angle",
    "two women on a bed: the first woman lies on her back with her legs lifted straight up and ankles resting on the second woman's shoulders, while the second woman kneels between her hips with her mouth pressed against the first woman's pussy, viewed from a side angle",
    "two women in a swimming pool: the first woman leans her back against the tiled pool wall with her legs floating open, while the second woman stands chest-deep in the water between her thighs with fingers inside her pussy, water ripples around their waists",
    "two women on a bed: the first woman lies flat on her stomach with her face turned to the side, while the second woman straddles the backs of her thighs and leans forward to kiss and lick along her spine and lower back, viewed from a side three-quarter angle",
    "two women on a bed: the first woman kneels upright with her back arched, while the second woman kneels directly behind her, wrapping one arm around her waist to finger her pussy while kissing her neck and shoulder, viewed from a side angle",
    "two women on a washing machine: the first woman sits on the vibrating appliance with her heels hooked on the front edge and knees spread, while the second woman stands close in front of her, pressing her fingers against the first woman's clit as they kiss",
    "two women on a bed: the first woman lies on her back with her head hanging slightly over the edge of the mattress, while the second woman stands on the floor and straddles the first woman's face, holding the headboard for balance during oral sex",
    "two women on an armchair: the first woman sits sideways with her legs draped over the armrest, while the second woman kneels on the floor beside the chair, kissing and sucking on the first woman's breasts, viewed from a front three-quarter angle",
    "two women on a bed: both women lie on their sides facing each other, the first woman's leg lifted over the second woman's hip as they grind their pussies together in a tight scissoring rhythm, hands gripping each other's buttocks, viewed from a high side angle",
    "two women in a sauna: sweat glistens on their bare skin as the first woman reclines on the wooden bench with knees apart and the second woman sits beside her, fingering her pussy while leaning in to kiss her neck",
    "two women on a bed: the first woman lies on her back with her thighs pressed together and knees bent, while the second woman kneels over her thighs and rubs her own pussy against the first woman's inner thighs and pubic mound, viewed from a side angle",
    "two women standing in a doorway: the first woman leans her shoulder against the doorframe with one leg bent, while the second woman kneels on the floor in front of her, lifting the first woman's skirt and pressing her mouth against her pussy",
    "two women on a bed: the first woman lies on her back with her wrists pinned gently above her head by the second woman's hand, while the second woman straddles her stomach and lowers her breasts onto the first woman's face, viewed from a side three-quarter angle",
    "two women on a balcony at night: the first woman leans forward with her hands gripping the railing, while the second woman stands directly behind her, reaching around her hips to finger her pussy beneath her skirt, city lights blurred in the background",
    "two women on a bed: the first woman lies on her side with her top leg raised high and held by her own hand, while the second woman kneels behind her, licking her pussy and asshole from behind, viewed from a rear three-quarter angle",
    "two women on a massage table: glistening body oil coats their skin as the first woman lies face down and the second woman straddles her hips, sliding her oiled breasts and stomach up and down the first woman's bare back",
    "two women on a bed: the first woman sits propped up against pillows with her legs spread wide, while the second woman lies between her thighs on her back, reaching up to finger the first woman's pussy while watching her face",
    "two women in a hot tub: steam rises around their shoulders as the first woman sits on the submerged bench with her legs open and the second woman kneels in the water between her knees, kissing her inner thighs and pussy",
    "two women on a bed: the first woman lies on her back with her panties pulled aside, while the second woman kneels beside her hips, using two fingers to spread her labia and lick along her clit, viewed from a close side angle",
    "two women on a couch: the first woman sits upright with her back against the armrest, while the second woman sits facing her on the opposite cushion with her legs draped over the first woman's lap, each woman fingering the other's pussy simultaneously",
    "two women on a bed: the first woman kneels on all fours with her head resting on the mattress, while the second woman lies on her back underneath her, reaching up to grip the first woman's hips and lick her pussy from below",
    "two women standing in a bedroom: the first woman wraps both legs around the second woman's waist while the second woman holds her up by the thighs, pressing her against the wall as they kiss deeply",
    "two women on a bed: the first woman lies on her back with her knees pulled toward her chest, while the second woman kneels between her legs, pressing her mouth against the first woman's pussy while sliding two fingers inside",
    "two women on a yoga mat: the first woman lies in a deep backbend bridge pose, while the second woman kneels beside her hips, kissing her exposed stomach and ribs while trailing her fingers down to her pussy",
    "two women on a bed: the first woman lies on her side with her head resting on a pillow, while the second woman kneels behind her, holding the first woman's upper thigh lifted as she grinds her hips against the first woman's buttocks and pussy",
    "two women on a bed: the first woman lies on her back with her arms raised above her head, while the second woman kneels beside her, licking and kissing along the first woman's exposed armpit and side ribs, viewed from a side three-quarter angle",
    "two women on a bed: the first woman lies on her stomach with her hair swept to one side, while the second woman lies beside her, gently nibbling and kissing the nape of her neck and earlobe while trailing fingers down her spine",
    "two women on a bed: the first woman sits upright with her back against the headboard, while the second woman kneels between her knees, kissing and licking along the first woman's inner thighs from knee to hip, viewed from a front angle",
    "two women on a bed: the first woman lies flat on her back, while the second woman kneels over her stomach, kissing and licking around the first woman's navel and lower belly while cupping her breasts",
    "two women on a bed: the first woman lies on her back with her knees bent, while the second woman sits beside her hips, gently pinching and rolling both of the first woman's nipples between her thumb and forefinger, viewed from a side angle",
    "two women on a bed: the first woman kneels upright with her hands tied behind her back with a silk sash, while the second woman stands beside the bed, gripping the first woman's hair and tilting her head up for a deep kiss",
    "two women in tight denim jeans on a couch: the first woman lies back across the cushions, while the second woman straddles her hips and grinds her clothed crotch firmly against the first woman's jeans-clad pussy, viewed from a side angle",
    "two women in sheer lingerie on a bed: the first woman lies on her back with her legs apart, while the second woman kneels between her thighs, rubbing her own lace-covered pussy against the first woman's wet lace panties",
    "two women on a secluded sandy beach: waves lap near their ankles as the first woman lies back on a beach towel with knees open and the second woman lies on her stomach between her thighs, pressing her mouth against the first woman's pussy",
    "two women in a forest clearing: the first woman leans back against a mossy tree trunk with one leg raised, while the second woman kneels on a folded jacket in front of her, licking her pussy, dappled sunlight through the leaves",
    "two women in a tent on a sleeping bag: the first woman lies on her back in warm lantern light, while the second woman lies on her side beside her, fingering her pussy while they kiss, viewed from the open tent flap",
    "two women on a hammock: both women lie tangled together facing each other, legs intertwined as they kiss deeply and rub their hips together, the hammock swaying gently above a wooden deck",
    "two women on an office chair: the first woman sits back in the rolling chair with her knees spread wide, while the second woman straddles her lap facing away, grinding her buttocks and pussy against the first woman's lap",
    "two women on a piano bench: the first woman sits sideways leaning on one hand, while the second woman sits close beside her, lifting the first woman's blouse to suck on her breast, viewed from a side three-quarter angle",
    "two women on a gym mat: both women wear sports bras and shorts, lying on their sides facing each other as the first woman slides her hand inside the second woman's shorts to finger her pussy while they kiss",
    "two women on a bed: the first woman lies on her back with her legs spread wide, while the second woman kneels upright between her thighs, using both thumbs to spread the first woman's labia open and gazing down at her pussy",
    "two women on a bed: the first woman lies on her back, while the second woman sits on her chest facing her head, lowering her breasts into the first woman's mouth, viewed from a side angle",
    "two women on a bed: the first woman lies on her back with her eyes closed, while the second woman kneels beside her, spitting a thin strand of saliva onto the first woman's clit before rubbing it in with two fingers",
    "two women on a bed: the first woman lies on her back with one leg hooked over the second woman's shoulder, while the second woman leans forward, alternating between licking the first woman's pussy and kissing her inner thigh",
    "two women on a bed: the first woman sits on her knees leaning forward on her elbows, while the second woman kneels behind her, spanking her bare buttock with an open palm while gripping her hip",
    "two women on a bed: the first woman lies on her back with her knees spread, while the second woman kneels between her legs, sliding three fingers deep inside the first woman's pussy while pressing her thumb against her clit",
    "two women on a bed: both women sit facing each other with legs crossed, each woman leaning forward to suck on the other's breast simultaneously while holding each other's backs",
    "two women on a bed: the first woman lies on her back with her hips propped up on a pillow, while the second woman lies on her stomach between her legs, pressing her tongue flat against the first woman's clit",
    "two women on a bed: the first woman stands on her knees with her hands braced on the headboard, while the second woman kneels behind her, pressing her face between the first woman's buttocks to lick her pussy and asshole",
    "two women in a bathtub: the first woman sits leaning back against the tub wall, while the second woman sits on her lap facing away, leaning back against the first woman's chest as the first woman reaches around to finger her pussy",
    "two women in a shower: the first woman stands with her palms flat against the wet tile wall, while the second woman kneels behind her on the wet floor, licking her pussy from behind as water sprays over them",
    "two women on a kitchen table: the first woman lies flat on her back on the wooden surface with her legs dangling over the edge, while the second woman stands between her knees, fingering her pussy while kissing her stomach",
    "two women on a staircase: the first woman leans forward with her hands braced on the upper steps, while the second woman stands two steps below, lifting the first woman's skirt and licking her pussy from behind",
    "two women on a leather ottoman: the first woman lies back with her hips resting on the edge, while the second woman kneels on the floor, holding the first woman's ankles and licking her pussy",
    "two women on a bed: the first woman lies on her side with her back to the second woman, while the second woman lies behind her, reaching under her lifted thigh to rub her clit in slow circles",
    "two women on a bed: the first woman sits upright with her legs extended, while the second woman lies across her lap on her back, looking up as the first woman fingers her pussy",
    "two women on a bed: both women kneel facing each other, each holding the other's chin as they share a slow, wet tongue kiss with their bare breasts pressed together",
    "two women on a bed: the first woman lies on her back with her ankles crossed behind the second woman's back, while the second woman lies on top of her, grinding her pubic mound against the first woman's clit",
    "two women on a bed: the first woman lies on her back with her legs spread, while the second woman kneels beside her, pressing her ear against the first woman's belly and kissing her hipbones",
    "two women on a bed: the first woman lies on her stomach with her knees tucked under her, while the second woman lies beside her, reaching under her hips to finger her pussy from underneath",
    "two women on a bed: the first woman sits on the edge of the mattress, while the second woman stands in front of her, pressing the first woman's face against her bare breasts",
    "two women on a bed: the first woman lies on her back, while the second woman straddles one of the first woman's thighs, sliding her wet pussy up and down along the muscle of the thigh",
    "two women on a bed: the first woman kneels on all fours, while the second woman lies on her back beneath her, reaching up with both hands to squeeze the first woman's hanging breasts",
    "two women on a bed: the first woman lies on her back with her knees bent, while the second woman sits between her feet, rubbing the soles of her bare feet gently against the first woman's inner thighs and pussy",
    "two women on a bed: the first woman lies on her back, while the second woman kneels over her face in a reverse sixty-nine, leaning forward to finger the first woman's pussy while receiving oral sex",
    "two women on a bed: the first woman sits cross-legged, while the second woman kneels beside her, gently biting and sucking on the first woman's collarbone and shoulder",
    "two women on a bed: the first woman lies on her back with her hands resting on the second woman's head, while the second woman lies between her legs, kissing and licking along her labia",
    "two women on a bed: the first woman lies on her back, while the second woman kneels beside her, sliding one finger into the first woman's pussy and another into her asshole simultaneously",
    "two women on a bed: the first woman sits leaning back on her hands, while the second woman kneels in front of her, pressing her bare breasts together and rubbing her nipples against the first woman's chin",
    "two women on a bed: the first woman lies on her side, while the second woman kneels behind her, gripping her waist and grinding her thigh between the first woman's buttocks",
    "two women on a bed: the first woman lies on her back with her legs held high in a V-shape, while the second woman kneels between her hips, gazing into her eyes while fingering her pussy",
    "two women on a bed: the first woman lies on her stomach, while the second woman sits astride her lower back, massaging her shoulders while leaning down to kiss her cheek",
    "two women on a bed: the first woman lies on her back with her thighs trembling, while the second woman kneels between her legs, licking rapidly at her clit with her mouth",
    "two women on a bed: both women lie on their sides facing each other after climax, foreheads resting together, hands intertwined on the mattress, skin flushed and glistening with light sweat",
    "two women on a balcony lounge chair: the first woman reclines in the sun with her bikini bottoms pulled aside, while the second woman kneels beside the lounger, licking her pussy in warm afternoon sunlight",
]

SCENARIOS_LESBIAN_TOYS = [
    "Random", "None",
    # strap-on (worded to trigger strap-on only, not a second standalone dildo slot)
    "two women on a bed: the first woman is on her hands and knees with her back arched, while the second woman wears a black strap-on harness buckled around her hips and kneels directly behind her, gripping her hips and penetrating her vagina from behind, viewed from a side three-quarter angle with the harness straps clearly visible",
    "two women on a bed: the first woman lies flat on her back with knees bent and open wide, while the second woman wears a strap-on harness buckled around her hips and kneels between her legs, leaning forward with hands on the mattress beside the first woman's shoulders as she penetrates her vagina",
    "two women on a bed: the first woman lies flat on her stomach face down with arms bent near her head, while the second woman wears a strap-on harness around her hips and lies along her back supported on elbows and knees, penetrating her from behind with the harness straps visible on her hips",
    "two women at the edge of a bed: the first woman sits on the mattress edge with knees spread wide, while the second woman wears a strap-on harness around her hips and stands between her legs, holding under the seated woman's thighs as she penetrates her vagina",
    # double-ended dildo
    "two women kneeling upright face to face on a bed sharing a double-ended dildo between their hips, each woman taking one end inside her vagina with a short middle section of the shaft visible between their bodies, hands resting on each other's waists, viewed from a low side angle",
    "two women lying flat on their backs on a bed with heads at opposite ends and knees bent wide open, sharing a double-ended dildo connecting their hips, each woman gripping the middle section near her body with the central shaft visible between their thighs, viewed from an elevated side angle",
    # vibrator / wand shared
    "two women on a bed: the first woman lies flat on her back with her knees spread wide while the second woman kneels beside her holding a wand vibrator by its handle and pressing the rounded vibrating head firmly against the first woman's clitoris, free hand resting on her thigh",
    "two women sitting close together on a bed sharing a kiss while the first woman holds a vibrator by its handle and presses its vibrating head firmly against the second woman's pussy, both pairs of legs clearly visible on the mattress",
    # dildo use between partners
    "two women on a bed: the first woman lies flat on her back with knees pulled up and wide open, while the second woman kneels between her thighs gripping the flared base of a dildo inserted deep into the first woman's vagina so only the lower shaft and base stay visible outside, free hand resting on her knee, viewed from a low front side angle",
    "two women on a bed: the first woman is on her hands and knees with hips raised high, while the second woman kneels behind her holding the flared base of a dildo inserted deep into the first woman's vagina with only the base visible outside, free hand resting on her hip, viewed from a low rear three-quarter angle",
    # butt plug
    "two women on a bed: the first woman is on her hands and knees with her hips raised high, while the second woman kneels behind her resting one hand on her hip and pressing the wide flared base of a butt plug worn fully inside the first woman's anus so only the flared base stays visible between her cheeks, viewed from a low rear angle",
    "two women on a bed: the first woman lies flat on her back, while the second woman wears a strap-on harness and straddles her face, lowering the dildo into the first woman's mouth for a blowjob on the strap-on",
    "two women on a bed: the first woman sits on the edge of the mattress, while the second woman wears a strap-on harness and stands in front of her, holding the back of the first woman's head as she sucks the strap-on dildo",
    "two women on a bed: the first woman wears a strap-on harness and lies flat on her back, while the second woman straddles her hips facing her in cowgirl position, riding the strap-on dildo with hands on the first woman's chest",
    "two women on a bed: the first woman wears a strap-on harness and lies flat on her back, while the second woman straddles her hips facing away in reverse cowgirl, riding the strap-on dildo with hands on the first woman's knees",
    "two women standing against a wall: the first woman presses her back against the wall with one leg lifted, while the second woman wears a strap-on harness and stands in front of her, lifting her thigh to penetrate her vagina",
    "two women in a shower: the first woman braces her palms against the wet tile wall, while the second woman wears a strap-on harness and stands behind her, gripping her hips and penetrating her vagina from behind under the spray",
    "two women on a couch: the first woman bends over the backrest, while the second woman wears a strap-on harness and stands behind her, penetrating her vagina from behind while gripping her shoulders",
    "two women on a kitchen counter: the first woman sits on the edge with knees open, while the second woman wears a strap-on harness and stands between her thighs, penetrating her vagina as they kiss",
    "two women on a bed: the first woman lies on her side with her top leg lifted, while the second woman wears a strap-on harness and lies behind her in spooning position, penetrating her vagina from behind",
    "two women on a bed: the first woman wears a strap-on harness and kneels on the mattress, while the second woman kneels in front of her on all fours, taking the strap-on dildo in her anus from behind",
    "two women on a bed: the first woman wears a strap-on harness and sits upright against the headboard, while the second woman sits on her lap facing her, bouncing up and down on the strap-on dildo",
    "two women on a chair: the first woman wears a strap-on harness and sits back, while the second woman straddles her lap facing away, riding the strap-on dildo while gripping the armrests",
    "two women on a bed: the first woman lies on her back with her ankles resting on the second woman's shoulders, while the second woman wears a strap-on harness and kneels between her hips, thrusting deep",
    "two women on a bed: the first woman wears a strap-on harness and lies on her side, while the second woman lies facing her with one leg draped over her hip, taking the strap-on dildo in missionary side-lying",
    "two women on a desk: the first woman lies back on the wooden surface, while the second woman wears a strap-on harness and stands at the edge, penetrating her vagina while holding her ankles",
    "two women on a bed: both women kneel facing each other, sharing a double-ended dildo while kissing deeply and gripping each other's hips as they rock together",
    "two women on a bed: the first woman lies on her back with legs spread, while the second woman kneels over her, each taking one end of a double-ended dildo in their vaginas while grinding together",
    "two women on a couch: both women sit facing each other with legs intertwined, sharing a double-ended dildo between their pussies while holding each other's shoulders",
    "two women on a bed: the first woman lies on her side, while the second woman lies facing her, sharing a double-ended dildo between their vaginas with their top legs hooked over each other",
    "two women on a bed: the first woman kneels on all fours, while the second woman kneels behind her, inserting one end of a double-ended dildo into the first woman's vagina and the other into her own",
    "two women on a bed: the first woman lies on her back with her legs raised, while the second woman holds a wand vibrator against the first woman's clit while licking her breasts",
    "two women on a bed: the first woman sits propped against pillows, while the second woman kneels between her knees, pressing a wand vibrator against the first woman's clit while sliding two fingers inside her pussy",
    "two women on a couch: the first woman leans back with knees apart, while the second woman sits beside her holding a wand vibrator against the first woman's clit while kissing her neck",
    "two women on a bed: both women lie on their sides facing each other, pressing a shared wand vibrator between their pussies so the vibrating head stimulates both clits at once",
    "two women on a bed: the first woman lies on her stomach with hips raised, while the second woman kneels behind her, pressing a wand vibrator against her clit from behind",
    "two women on a bed: the first woman sits on the second woman's face for cunnilingus while holding a wand vibrator against her own clit",
    "two women on a bed: the first woman lies on her back with wrists tied to the headboard, while the second woman kneels beside her holding a wand vibrator firmly against her clit",
    "two women on a bed: the first woman wears sheer panties, while the second woman kneels between her thighs pressing a wand vibrator directly over the wet fabric of her panties",
    "two women on a bed: the first woman lies on her back with legs spread, while the second woman holds a bullet vibrator against her clit while licking her pussy",
    "two women on a bed: the first woman sits on the second woman's lap facing away, while the second woman reaches around to hold a bullet vibrator against the first woman's clit",
    "two women in a bathtub: the first woman reclines with knees open, while the second woman sits between her legs holding a waterproof vibrator against the first woman's clit",
    "two women on a bed: the first woman lies on her back with knees spread, while the second woman holds a clear glass dildo by its base, sliding it into the first woman's pussy",
    "two women on a bed: the first woman kneels on all fours, while the second woman kneels behind her, thrusting a glass dildo into the first woman's pussy while gripping her hip",
    "two women on a bed: the first woman lies on her back, while the second woman kneels between her thighs, sucking on a dildo while the first woman watches",
    "two women on a bed: the first woman lies on her back with one leg raised, while the second woman lies on her side beside her, thrusting a dildo into the first woman's pussy while kissing her",
    "two women on a bed: the first woman sits on the edge of the bed, while the second woman kneels on the floor between her knees, thrusting a dildo into the first woman's pussy",
    "two women on a bed: the first woman lies on her back with a dildo inside her pussy, while the second woman kneels beside her pressing a wand vibrator against her clit",
    "two women on a bed: the first woman lies on her back with a butt plug seated in her anus, while the second woman kneels between her thighs licking her pussy",
    "two women on a bed: the first woman lies on her stomach with a jeweled butt plug visible between her buttocks, while the second woman straddles her thighs and massages her back",
    "two women on a bed: the first woman kneels on all fours with a butt plug in her anus, while the second woman kneels behind her, thrusting a dildo into her pussy",
    "two women on a bed: the first woman lies on her back with knees pulled up, while the second woman gently inserts a butt plug into the first woman's anus",
    "two women on a bed: the first woman kneels on all fours, while the second woman kneels behind her, slowly pulling anal beads from the first woman's anus",
    "two women on a bed: the first woman lies on her side, while the second woman kneels behind her, sliding anal beads into the first woman's anus while fingering her pussy",
    "two women on a bed: the first woman lies on her back with legs spread, while the second woman holds a suction clitoral stimulator over the first woman's clit",
    "two women on a bed: the first woman sits on a sybian saddle machine, gripping the handles as it vibrates against her pussy while the second woman kneels beside her kissing her breasts",
    "two women on a bed: the first woman straddles a sybian machine facing the second woman, who kneels in front of her holding her hips and kissing her deeply",
    "two women on a bed: the first woman lies on her back with legs open, while the second woman positions a sex machine at the foot of the bed, guiding its thrusting dildo into the first woman's pussy",
    "two women on a bed: the first woman kneels on all fours, while the second woman stands beside the bed operating a sex machine thrusting a dildo into the first woman's pussy from behind",
    "two women on a bed: the first woman wears nipple clamps connected by a silver chain, while the second woman kneels over her, gently tugging the chain while fingering her pussy",
    "two women on a bed: the first woman lies on her back with nipple clamps on her breasts, while the second woman sits between her thighs, licking her pussy while watching her reaction",
    "two women on a bed: the first woman sits with a vibrating egg inside her pussy and a remote in the second woman's hand, the second woman smiling as she presses the button",
    "two women on a couch: the first woman wears a remote-controlled panty vibrator under her dress, while the second woman sits beside her holding the remote and kissing her neck",
    "two women on a bed: the first woman lies on her back with a dragon dildo held by the second woman, who slowly slides the textured shaft into the first woman's pussy",
    "two women on a bed: the first woman kneels on all fours, while the second woman kneels behind her, guiding a dragon dildo into the first woman's pussy from behind",
    "two women on a bed: the first woman wears a strapless strap-on dildo held inside her own pussy, while the second woman rides the protruding shaft in cowgirl",
    "two women on a bed: the first woman wears a strapless strap-on dildo, lying on her back while the second woman rides the protruding shaft in reverse cowgirl",
    "two women on a bed: the first woman wears a double-dildo strap-on harness, penetrating the second woman's pussy from behind while also taking the internal bulb inside herself",
    "two women on a bed: the first woman lies on her back with a dildo in her pussy and a butt plug in her anus, while the second woman kneels beside her, stroking her thighs",
    "two women on a bed: the first woman lies on her side, while the second woman kneels behind her, thrusting a vibrating dildo into the first woman's pussy",
    "two women on a bed: the first woman sits on a chair with a dildo suction-cupped to the seat, riding it up and down while the second woman kneels in front of her sucking her breasts",
    "two women in a shower: a dildo is suction-cupped to the wet tile wall, and the first woman backs onto it while the second woman stands in front of her kissing her and rubbing her clit",
    "two women on a bed: the first woman lies on her back with a dildo suction-cupped to the floor beside the bed, leaning over to suck it while the second woman fingers her from behind",
    "two women on a bed: the first woman lies on her back with a blindfold over her eyes, while the second woman trails a feather tickler over her breasts and presses a vibrator to her clit",
    "two women on a bed: the first woman has her wrists bound with leather cuffs, while the second woman kneels between her thighs, sliding a dildo slowly into her pussy",
    "two women on a bed: the first woman lies on her stomach with her ankles bound, while the second woman kneels behind her, pressing a wand vibrator against her clit",
    "two women on a bed: the first woman wears a collar and leash held by the second woman, who kneels behind her and thrusts a strap-on dildo into her pussy",
    "two women on a bed: the first woman lies on her back with a spreader bar between her ankles, while the second woman kneels between her open legs holding a wand vibrator to her clit",
    "two women on a bed: the first woman lies on her back, while the second woman uses a realistic silicone dildo to fuck her pussy while kissing her inner thigh",
    "two women on a bed: both women lie on their backs side by side, each using a wand vibrator on her own clit while holding hands",
    "two women on a bed: both women sit facing each other, each holding a dildo and thrusting it into the other's pussy simultaneously",
    "two women on a bed: the first woman lies on her back, while the second woman kneels over her face, holding a vibrator against her own clit while the first woman licks her",
    "two women on a bed: the first woman wears a strap-on harness, standing beside the bed while the second woman lies on her back with her head over the edge, deepthroating the strap-on",
    "two women on a bed: the first woman wears a strap-on harness and kneels on the mattress, while the second woman bends over in front of her, taking the strap-on in doggy style",
    "two women on a bed: the first woman wears a strap-on harness and lies on her back, while the second woman sits on her face facing away, riding her mouth while stroking the strap-on",
    "two women on a couch: the first woman wears a strap-on harness and sits on the cushions, while the second woman straddles her lap facing her, riding the strap-on",
    "two women on a rug: the first woman lies on her back, while the second woman wears a strap-on harness and kneels between her thighs, penetrating her pussy in missionary",
    "two women on a bed: the first woman lies on her back with a rabbit vibrator inside her pussy, while the second woman sits beside her, kissing her and adjusting the vibrator speed",
    "two women on a bed: the first woman kneels on all fours with a rabbit vibrator inside her pussy, while the second woman kneels behind her, licking her anus",
    "two women on a bed: the first woman lies on her back with a G-spot curved dildo inside her pussy, while the second woman gently pumps it in and out",
    "two women on a bed: the first woman lies on her side, while the second woman kneels behind her, holding a curved glass dildo inside the first woman's pussy",
    "two women on a bed: the first woman sits on the edge of the bed, while the second woman kneels on the floor, pressing a suction toy to the first woman's clit while fingering her",
    "two women on a bed: the first woman lies on her back, while the second woman uses a dual-ended vibrator, one end in the first woman's pussy and the other against her clit",
    "two women on a bed: the first woman wears a vibrating cock ring on a strap-on dildo, thrusting into the second woman's pussy in missionary",
    "two women on a bed: the first woman wears a strap-on harness and penetrates the second woman's pussy while the second woman holds a wand vibrator against her own clit",
    "two women on a bed: the first woman lies on her back with a butt plug in her anus, while the second woman wears a strap-on harness and penetrates her pussy in missionary",
    "two women on a bed: the first woman kneels on all fours with a butt plug in her anus, while the second woman wears a strap-on harness and penetrates her pussy from behind",
    "two women on a bed: the first woman lies on her stomach with a dildo inside her pussy, while the second woman kneels beside her, spanking her buttocks",
    "two women on a bed: the first woman lies on her back, while the second woman slides a small metal butt plug into her anus while kissing her lips",
    "two women on a bed: both women lie tangled together after using toys, a wand vibrator resting on the mattress beside them as they kiss softly",
]

SCENARIOS_GAY = [
    "Random", "None",
    "two men on a bed: the first man is on his hands and knees with wrists under his shoulders and knees under his hips, while the second man kneels upright directly behind him holding his hips with both hands, his hips pressed flush against the first man's buttocks as his penis penetrates his anus, viewed from a side three-quarter angle with all four legs clearly separated",
    "two men on a bed: the first man lies flat on his back with both knees pulled back toward his chest, while the second man kneels between his legs holding the backs of his thighs and penetrating his anus at a downward angle, viewed from a low side angle",
    "two men on a bed lying on their sides in a tight spooning embrace: the second man presses his chest against the first man's back with one arm wrapped around his waist, penetrating his anus from behind while the first man pulls his top knee up toward his chest",
    "two men on a bed: the first man lies flat on his back while the second man straddles his hips facing toward his feet, kneeling on the mattress on each side of the first man's thighs and riding his penis inside his anus with hands braced on the first man's thighs",
    "two men in a room: the first man stands upright with feet planted shoulder-width apart while the second man kneels on the floor directly in front of him, lips wrapped around the standing man's erect penis with one hand gripping the base of the shaft, viewed from a side three-quarter angle",
    "two men on a bed lying on their sides in a sixty-nine position: heads at opposite ends, each man with the other's erect penis in his mouth, legs stretched along each other's bodies, viewed from a side angle with all four arms and four legs clearly distinct",
    "two men at a wooden table: the first man bends forward with both palms flat on the tabletop and feet planted on the floor, while the second man stands directly behind him gripping his hips and penetrating his anus from behind, viewed from a rear side angle",
    "two men inside a shower stall under running water: the first man stands with his back pressed to the wet tile wall while the second man kneels on the shower floor performing oral sex on him, water streaming over both bodies",
    "two men on a bed: the first man lies flat on his stomach face down with arms near his head, while the second man lies along his back supported on his elbows and knees, penetrating the first man's anus from behind with their legs parallel along the mattress",
    "two men on a wooden chair: the first man sits upright with feet planted on the floor while the second man straddles his lap facing him, feet planted on the floor for balance and arms wrapped around the seated man's shoulders as he rides his penis inside his anus",
    "two men standing against a wall: the first man presses his chest flat against the wall with both palms braced high, while the second man stands close behind him in a wide stance penetrating his anus with one hand braced on the wall beside the first man's shoulder",
    "two men standing upright together: the second man stands directly behind the first man gripping his hips, both facing the same direction, as the second man slides his erect penis tightly between the first man's closed thighs",
    "two men on a bed: the first man lies on his back with his legs raised, while the second man kneels between his hips penetrating his anus in missionary",
    "two men on a bed: the first man lies on his back, while the second man straddles his hips facing him in cowboy position, riding his erect penis inside his anus",
    "two men on a bed: the first man lies on his back, while the second man straddles his hips facing away in reverse cowboy, riding his erect penis inside his anus",
    "two men on a bed: the first man kneels on all fours, while the second man kneels behind him gripping his hips and penetrating his anus in doggy style",
    "two men on a bed: the first man lies on his side, while the second man lies behind him in spooning position, penetrating his anus from behind while kissing his neck",
    "two men on a bed: the first man sits upright against the headboard, while the second man kneels between his thighs sucking his erect penis",
    "two men standing in a bedroom: the first man stands with feet apart, while the second man kneels on the floor in front of him sucking his erect penis",
    "two men on a bed: the first man lies on his back with his legs over the second man's shoulders, while the second man kneels between his hips thrusting into his anus",
    "two men on a couch: the first man leans back against the cushions, while the second man sits beside him stroking his erect penis in a handjob",
    "two men on a bed: both men lie side by side on their backs, each stroking the other's erect penis simultaneously while kissing",
    "two men on a bed: both men kneel facing each other, pressing their erect penises together and rubbing them in mutual frotting",
    "two men standing in a shower: the first man presses his chest against the wet glass, while the second man stands behind him penetrating his anus under the water",
    "two men on a kitchen counter: the first man sits on the edge with legs spread, while the second man stands between his thighs penetrating his anus",
    "two men on a couch: the first man bends over the armrest, while the second man stands behind him gripping his waist and penetrating his anus",
    "two men on a wooden chair: the first man sits back, while the second man straddles his lap facing away, riding his erect penis inside his anus",
    "two men on a bed: the first man kneels on all fours, while the second man kneels behind him, parting his buttocks and licking his asshole in rimming",
    "two men on a bed: the first man lies on his back with his knees pulled to his chest, while the second man kneels between his thighs licking his asshole",
    "two men on a bed: the first man lies on his back with his head hanging over the mattress edge, while the second man stands beside the bed thrusting his penis into the first man's mouth",
    "two men in a car backseat: the first man reclines on the seat, while the second man kneels on the floorboard sucking his erect penis",
    "two men in a sauna: sweat glistens on their bare skin as the first man bends over the wooden bench and the second man penetrates his anus from behind",
    "two men in a hot tub: steam rises around their shoulders as the first man sits on the submerged bench and the second man straddles his lap facing him",
    "two men on a massage table: oiled skin glistening as the first man lies on his stomach and the second man stands at the end penetrating his anus from behind",
    "two men on a balcony at night: the first man leans forward gripping the railing while the second man stands behind him penetrating his anus",
    "two men on a living room rug: the first man lies on his back with his legs wrapped around the second man's waist as he thrusts into his anus",
    "two men on a bed: the first man lies on his back, while the second man kneels over his chest stroking his penis to cum on the first man's chest",
    "two men on a bed: the first man kneels on the floor looking up with his mouth open as the second man stands in front of him stroking his penis for a facial",
    "two men on a bed: the first man lies on his back with his mouth open, while the second man kneels beside his head sliding his penis into the first man's mouth from the side",
    "two men on a bed: the first man sits on the edge of the bed, while the second man kneels on the floor between his knees licking his balls and shaft",
    "two men on a bed: the first man lies on his back, while the second man kneels over his face in a reverse sixty-nine, sucking his penis while getting rimmed",
    "two men on a bed: the first man sits cross-legged on the second man's lap facing him in a lotus embrace, riding his penis while they kiss deeply",
    "two men on a bed: the first man lies on his back with one leg hooked over the second man's shoulder, while the second man lies on his side penetrating his anus",
    "two men on a staircase: the first man leans forward with hands on the upper steps, while the second man stands two steps below penetrating his anus from behind",
    "two men on a washing machine: the first man sits on the front edge with knees spread, while the second man stands between his thighs penetrating his anus",
    "two men in a doorway: the first man leans back against the frame with one leg lifted, while the second man stands in front of him kissing his neck and stroking his penis",
    "two men on a bed: the first man lies on his back with wrists tied to the headboard, while the second man kneels between his thighs penetrating his anus",
    "two men on a bed: the first man kneels on all fours with his hands bound behind his back, while the second man kneels behind him gripping his hips and thrusting into his anus",
    "two men on a bed: the first man wears a jockstrap, kneeling on all fours while the second man kneels behind him penetrating his anus through the open back",
    "two men on a bed: the first man wears a leather harness, standing beside the bed while the second man kneels on the mattress sucking his penis",
    "two men on a bed: the first man lies on his back with a pillow under his hips, while the second man kneels between his thighs sliding two fingers into his anus",
    "two men on a bed: the first man kneels on all fours, while the second man kneels behind him spanking his bare buttock while penetrating his anus",
    "two men on a bed: the first man lies on his back, while the second man kneels between his thighs rubbing the soles of his bare feet against the first man's erect penis",
    "two men on a bed: the first man lies on his stomach with his hips raised on a pillow, while the second man kneels behind him penetrating his anus from behind",
    "two men on a bed: the first man sits on the edge of the bed leaning back on his palms, while the second man stands between his knees thrusting into his anus",
    "two men on a bed: the first man lies on his back, while the second man squats over his hips in cowboy position, bouncing on his erect penis",
    "two men on a bed: the first man lies on his back, while the second man squats over his hips in reverse cowboy, bouncing on his erect penis",
    "two men on a desk: the first man lies back on the wooden surface, while the second man stands at the edge penetrating his anus",
    "two men on a piano bench: the first man sits sideways leaning back, while the second man kneels on the floor between his knees sucking his penis",
    "two men on a bed: the first man lies on his back with a blindfold over his eyes, while the second man kneels between his thighs sucking his penis",
    "two men on a bed: the first man lies on his back while the second man lies on top of him chest to chest, kissing deeply and frotting their penises together",
    "two men on a bed: the first man kneels on all fours, looking back over his shoulder as the second man grips his hair and thrusts into his anus",
    "two men on a bed: the first man stands beside the bed while the second man kneels on the mattress, taking his penis deep into his throat",
    "two men on a bed: the first man lies on his back with his legs spread, while the second man kneels between his thighs rubbing the tip of his penis against the first man's asshole",
    "two men on a couch: the first man lies on his side facing the cushions, while the second man lies behind him in spooning position penetrating his anus",
    "two men on a bed: the first man sits on the second man's face facing away, getting rimmed while stroking his own penis",
    "two men on a bed: the first man lies on his back with his ankles crossed behind the second man's back, pulling him deep inside his anus",
    "two men on a bed: the first man sits upright on the mattress edge while the second man kneels on the floor between his legs, stroking and sucking his penis",
    "two men on a bed: the first man lies on his back, while the second man kneels between his thighs kissing his inner thighs and licking his balls",
    "two men on a bed: the first man lies on his stomach with his knees tucked under him, while the second man kneels behind him penetrating his anus",
    "two men on a bed: the first man lies on his back, while the second man straddles his face leaning forward to suck his penis in sixty-nine",
    "two men on a bed: the first man sits on the edge of the bed with his pants pulled down, while the second man kneels on the floor sucking his penis",
    "two men on a bed: the first man lies on his back, while the second man sits on his lap facing him, leaning back as they kiss",
    "two men on a bed: the first man lies on his back with his legs held high in a V-shape, while the second man kneels between his hips thrusting into his anus",
    "two men on a bed: the second man kneels behind the first man on all fours, pulling out to cum across the first man's bare buttocks and lower back",
    "two men on a bed: the first man lies on his back with his mouth open as the second man kneels over his chest, cum dripping onto his tongue",
    "two men on a bed: the first man lies on his back with his knees spread, cum pooling visibly at his asshole after anal creampie",
    "two men in a tent: the first man lies on a sleeping bag while the second man kneels between his legs in warm lantern light, penetrating his anus",
    "two men on a beach towel at sunset: the first man lies on his back while the second man lies between his thighs in missionary, waves in the background",
    "two men in a gym locker room: the first man leans back against the metal lockers, while the second man kneels in front of him sucking his penis",
    "two men in a shower: the first man stands with his hands on the wall, while the second man kneels behind him licking his asshole under the warm water",
    "two men on a bed: both men lie on their sides facing each other, each stroking his own penis while kissing deeply",
    "two men on a bed: the first man lies on his back, while the second man kneels over his stomach, rubbing his erect penis against the first man's abs",
    "two men on a bed: the first man sits against the headboard, while the second man lies between his thighs resting his head on the first man's lap and sucking his penis",
    "two men standing against a wall: the first man holds the second man up by his thighs with his legs wrapped around his waist, penetrating his anus",
    "two men on a bed: the first man lies on his side with his top leg lifted, while the second man kneels behind him penetrating his anus",
    "two men on a bed: the first man kneels on all fours, while the second man lies on his back beneath him, reaching up to stroke the first man's penis",
    "two men on a bed: the first man lies on his back, while the second man kneels beside him, sliding one finger into the first man's anus while stroking his penis",
    "two men on a bed: both men sit facing each other with legs intertwined, each stroking the other's penis while kissing",
    "two men on a bed: the first man lies on his back, while the second man kneels between his legs, licking along the shaft of his penis from base to tip",
    "two men on a bed: the first man lies on his stomach, while the second man sits astride his lower back, massaging his shoulders before leaning down to kiss his neck",
    "two men on a bed: the first man sits on a leather armchair, while the second man kneels on the floor between his knees sucking his penis",
    "two men on a bed: the first man lies on his back with his legs propped on the headboard, while the second man kneels between his thighs penetrating his anus",
    "two men on a bed: the first man kneels on all fours, while the second man stands beside the bed thrusting his penis into the first man's mouth",
    "two men on a bed: the first man lies on his back, while the second man kneels beside him, biting and sucking on the first man's nipples while stroking his penis",
    "two men on a bed: both men stand facing each other in front of a mirror, kissing deeply while stroking each other's penises",
    "two men on a bed: the first man lies on his back after climax, chest flushed and glistening with sweat as the second man lies beside him",
    "two men on a bed: both men lie on their sides facing each other after sex, arms wrapped around each other under a thin sheet",
    "two men in a shower: both stand under the warm water after sex, kissing softly with water streaming over their shoulders",
    "two men on a bed: the first man lies on his back with his knees bent, while the second man kneels between his legs, stroking both of their erect penises together in one hand",
]

SCENARIOS_THREESOME = [
    "Random", "None",
    "two women and one man on a bed: the first woman lies flat on her back, the man kneels between her open legs penetrating her vagina, and the second woman straddles the first woman's face with knees beside her ears receiving oral sex, viewed from a wide side angle showing all three bodies and all six legs clearly",
    "two men and one woman on a bed: the woman is on her hands and knees with both palms flat on the mattress, the first man kneels behind her gripping her hips and penetrating her vagina, and the second man kneels directly in front of her with his erect penis in her mouth, viewed from a wide side angle showing all three figures clearly spaced",
    "two women and one man on a bed: the man lies flat on his back, the first woman straddles his hips riding his penis inside her vagina, and the second woman straddles his face with her knees beside his head receiving oral sex while facing the first woman, viewed from a wide side angle showing all six legs clearly",
    "two men and one woman on a bed: the woman is on her hands and knees in a spit-roast position with both palms planted on the mattress, the first man kneels behind her penetrating her vagina while the second man kneels in front of her receiving oral sex, viewed from a wide side angle with all three bodies clearly separated",
    "two men and one woman standing together: the woman stands in the middle between both men, the first man pressed chest-to-chest in front of her kissing her while the second man stands against her back penetrating her vagina from behind, hands on hips and shoulders, three distinct pairs of feet planted on the floor",
    "two women and one man on a couch: the man sits upright on the cushions, the first woman straddles his lap facing him riding his penis inside her vagina, and the second woman kneels on the floor beside the couch kissing and touching them, viewed from a wide front angle showing all three figures cleanly separated in depth",
    "three people at the edge of a bed: the first person sits upright on the mattress edge with knees open while the other two kneel side by side on the floor in front of them giving oral sex together, shoulders spaced slightly apart so all three heads stay clearly visible",
    "three people on a bed: the first person lies flat on their back, the second person straddles their hips for penetrative sex, and the third person kneels at the head of the bed receiving oral sex, arranged in a clear front-to-back line viewed from a wide side angle",
    "two women and one man on a bed: the man lies flat on his back while both women kneel beside his hips, taking turns licking along his shaft and balls together",
    "two women and one man on a bed: the man lies on his back while the first woman rides his penis in cowgirl and the second woman kneels beside them kissing the first woman",
    "two women and one man on a bed: the first woman kneels on all fours while the man penetrates her vagina from behind and the second woman lies underneath licking her clit",
    "two women and one man on a bed: the man sits against the headboard while the first woman sucks his penis and the second woman straddles his face",
    "two women and one man on a bed: both women lie side by side on their backs while the man kneels between them, alternating thrusts between both pussies",
    "two women and one man on a couch: the man sits in the center with one woman on each side, both women leaning in to kiss his neck and stroke his penis",
    "two women and one man in a shower: the man stands under the water while both women kneel on the wet floor licking and sucking his penis together",
    "two women and one man on a bed: the first woman lies on her back while the man penetrates her in missionary and the second woman kneels beside her sucking her breasts",
    "two women and one man on a bed: the man lies on his back while the first woman rides him in reverse cowgirl and the second woman kneels in front of her for cunnilingus",
    "two women and one man on a bed: the first woman sits on the second woman's face for cunnilingus while the man kneels behind her penetrating her vagina",
    "two women and one man on a bed: both women kiss deeply on their sides while the man kneels behind the outer woman, penetrating her vagina from behind",
    "two women and one man on a bed: the man stands beside the bed while both women kneel on the mattress, sharing his penis in a double blowjob",
    "two women and one man on a bed: the first woman lies on her back with her legs spread while the second woman fingers her pussy and the man strokes himself watching",
    "two women and one man on a bed: the man lies on his back while both women sit on his chest and stomach, pressing their bare breasts together around his penis",
    "two men and one woman on a bed: the woman lies on her back while the first man penetrates her vagina in missionary and the second man penetrates her anus from underneath",
    "two men and one woman on a bed: the first man lies on his back while the woman rides his penis in cowgirl and the second man kneels behind her penetrating her anus",
    "two men and one woman on a bed: the first man lies on his back while the woman rides his penis in reverse cowgirl and the second man stands at the head of the bed getting a blowjob",
    "two men and one woman on a bed: the woman kneels on all fours while the first man penetrates her vagina from behind and the second man stands in front for a blowjob",
    "two men and one woman on a bed: the woman lies on her back with her head hanging off the edge, sucking the first man's penis while the second man penetrates her vagina",
    "two men and one woman on a couch: the woman sits between both men, stroking both of their erect penises simultaneously with one hand each",
    "two men and one woman on a bed: the woman kneels on the floor between both standing men, alternating between sucking each man's penis",
    "two men and one woman on a bed: the woman lies on her back with her legs raised while the first man licks her pussy and the second man gets a handjob from her",
    "two men and one woman in a shower: the woman stands between both men, kissing the first man while the second man penetrates her vagina from behind",
    "two men and one woman on a bed: the first man sits in a chair watching while the second man penetrates the woman on the bed in doggy style",
    "two men and one woman on a bed: both men stand beside the bed stroking their penises to cum onto the woman's face as she kneels looking up",
    "two men and one woman on a bed: the woman lies on her side while the first man penetrates her vagina from behind and the second man lies in front for a blowjob",
    "two men and one woman on a bed: the woman sits on the first man's lap facing him while the second man stands behind her penetrating her anus",
    "two men and one woman on a bed: the woman kneels on all fours while the first man penetrates her anus and the second man kneels beside her fingering her pussy",
    "two men and one woman on a bed: both men lie side by side on their backs while the woman crawls between them sucking one and stroking the other",
    "three women on a bed: the first woman lies on her back with legs spread, the second woman licks her pussy, and the third woman kneels behind the second woman licking her pussy in a daisy chain",
    "three women on a bed: all three women lie in a triangle on their sides in a three-way sixty-nine, each woman's mouth pressed against another's pussy",
    "three women on a bed: the first woman sits against the headboard with her knees open while the other two women kneel between her thighs kissing and fingering her",
    "three women on a bed: two women kneel face to face kissing deeply while the third woman kneels behind one of them, reaching around to finger her pussy",
    "three women in a bathtub: all three women sit in the warm water, the center woman leaning back while the other two kiss her neck and cup her breasts",
    "three women on a couch: the center woman lies back across the cushions while the other two women sit at either end, one licking her pussy and the other sucking her breasts",
    "three women on a bed: the first woman lies on her back while the second woman rides her face and the third woman kneels beside them fingering the first woman",
    "three women on a bed: all three women lie tangled together on their sides, kissing and caressing each other's bare bodies",
    "three women in a shower: steam fills the glass enclosure as all three women stand close together under the water, kissing and touching",
    "three women on a bed: the first woman wears a strap-on harness penetrating the second woman from behind while the third woman lies underneath receiving oral sex",
    "three women on a bed: two women share a double-ended dildo while the third woman kneels beside them using a wand vibrator on one of them",
    "three women on a rug: the first woman kneels on all fours while the second woman rims her asshole and the third woman fingers her pussy from below",
    "three women on a bed: the first woman sits cross-legged while the other two women kneel on either side sucking her breasts simultaneously",
    "three women on a bed: all three women lie on their backs side by side, holding hands and masturbating together",
    "three women on a bed: the first woman lies on her back with a dildo inside her pussy while the other two women take turns licking her clit",
    "three men on a bed: the first man kneels on all fours, the second man penetrates his anus from behind, and the third man stands in front getting a blowjob",
    "three men on a bed: the first man lies on his back while the second man rides his penis in cowboy and the third man kneels at the head getting a blowjob",
    "three men on a bed: all three men lie on their sides in a three-way sixty-nine triangle, each sucking another's penis",
    "three men on a bed: the first man sits against the headboard while the other two men kneel between his legs, sharing his penis in a double blowjob",
    "three men on a bed: the first man lies on his back while the second man penetrates his anus in missionary and the third man kneels beside them kissing the first man",
    "three men on a couch: the center man sits back while the other two men sit on either side stroking his penis and kissing his chest",
    "three men in a shower: the center man stands against the wet wall while the other two men kneel in front of him taking turns sucking his penis",
    "three men on a bed: the first man lies on his stomach while the second man penetrates his anus and the third man lies beside his head getting a blowjob",
    "three men on a bed: two men stand beside the bed stroking their penises to cum on the third man's face as he kneels",
    "three men on a bed: the first man kneels on all fours while the other two men take turns penetrating his anus from behind",
    "three men on a bed: all three men kneel in a tight circle facing inward, stroking each other's penises in a circle jerk",
    "three men on a bed: the first man lies on his back with his legs raised while the second man rims his asshole and the third man sucks his penis",
    "three men in a sauna: sweat glistens on their bare skin as two men kiss on the bench while the third man strokes himself beside them",
    "three men on a bed: the first man sits on the second man's lap facing him while the third man stands behind the first man penetrating his anus",
    "three men on a bed: all three men lie tangled together after climax, chests flushed and breathing softly",
    "three people on a kitchen counter: one person sits on the edge while the other two stand on either side kissing and touching them",
    "three people in a hot tub: steam rises around their shoulders as two people kiss in the water while the third person watches from the edge",
    "three people on a living room rug: two people have sex in missionary while the third person kneels beside them kissing and touching",
    "three people on a bed: one person lies bound with silk sashes while the other two partners kiss and tease their bare body",
    "three people on a bed: one person sits in a chair watching while the other two partners have sex in cowgirl on the bed",
    "three people on a bed: two people lie spooning on their sides while the third person kneels behind them touching both",
    "three people on a balcony at night: one person leans on the railing while the other two stand behind and beside them kissing their neck",
    "three people on a massage table: oiled skin glistening as two people massage and kiss the third person lying face down",
    "three people in a tent: warm lantern light illuminates all three people tangled together on a sleeping bag",
    "three people on a bed: one person lies on their back while the other two kneel on either side licking their inner thighs",
    "three people on a bed: two people kiss deeply while standing beside the bed as the third person kneels in front of them",
    "three people on a couch: one person lies across the cushions while the other two sit at either end rubbing their feet and thighs",
    "three people on a bed: one person kneels on all fours while one partner spanks their buttocks and the other kneels in front",
    "three people on a bed: all three people wear sheer lingerie, lounging together on the pillows and kissing",
    "three people in a swimming pool: two people embrace in the chest-deep water while the third person swims close beside them",
    "three people on a bed: one person lies on their back with a blindfold while the other two partners touch and kiss them",
    "three people on a staircase: one person sits on a middle step while the other two stand above and below kissing them",
    "three people on a bed: two people lie on their backs side by side while the third person kneels between them",
    "three people on a bed: one person sits cross-legged while the other two lean against their shoulders kissing",
    "three people on a bed: all three people lie on their stomachs side by side, looking back over their shoulders at the camera",
    "three people on a bed: one person kneels upright while the other two kneel on either side kissing their cheeks",
    "three people on a bed: two people embrace in a seated lotus pose while the third person sits behind them wrapping arms around both",
    "three people on a bed: one person lies on their side while the other two lie pressed against their front and back in a tight spooning sandwich",
    "three people on a bed: all three people sit in a circle on the mattress, laughing and touching each other's shoulders",
    "three people on a bed: one person lies on their back while the other two kneel beside them holding hands and kissing",
    "three people on a bed: two people stand kissing while the third person lies on the mattress looking up at them",
    "three people on a bed: all three people lie stretched out on their backs after climax, skin flushed with light sweat",
    "three people on a bed: one person rests their head on the second person's chest while the third person drapes an arm over both",
    "three people in a shower: all three stand under the warm water after sex, washing each other's shoulders",
    "three people on a bed: all three people sit wrapped in a large white sheet, smiling softly together",
    "three people on a bed: two people kiss softly while the third person sleeps peacefully beside them",
    "three people on a bed: all three people lie tangled together in morning sunlight, limbs intertwined",
    "three people on a bed: one person sits on the edge while the other two kneel on the floor in front of them, kissing and stroking their thighs",
]

SCENARIOS_FOURSOME = [
    "Random", "None",
    "four people on a large bed arranged as two couples side by side with a clear strip of open bedsheet between the pairs: each couple is in a distinct penetrative position, photographed from an elevated wide angle showing all four bodies and all eight legs clearly",
    "four people on a large bed: on the left side one person lies flat on their back receiving oral sex from a kneeling partner, while on the right side a second couple has penetrative sex beside them, photographed from a wide elevated angle with all four heads clearly visible",
    "four people kneeling and sitting in a loose open square on a large mattress, each person angled toward their neighbors with hands resting on shoulders and thighs and open space visible in the center of the group, photographed from a wide elevated angle",
    "four people in a living room split across two levels: one couple embraces and has sex on a sofa in the background while the second couple has sex on a rug on the floor in front of the sofa, photographed from a wide angle with clear depth between both couples",
    "four people on a large bed in two adjacent pairs swapping partners across the center of the mattress, photographed from a wide high angle with open bedsheet visible around each person so all four torsos and legs stay clearly distinct",
    "four people on a large bed: one person lies in the center receiving oral sex and touching from two partners positioned at their hips and side while a fourth partner leans in to kiss them, photographed from a wide elevated angle with all four heads clearly visible",
    "two couples on a large bed: both couples are in missionary position side by side, kissing deeply while penetrating",
    "two couples on a large bed: both couples are in doggy style side by side, hips aligned as both partners thrust from behind",
    "two couples on a large bed: both riders sit in cowgirl position facing their partners, bouncing together side by side",
    "two couples on a large bed: both riders sit in reverse cowgirl position facing the foot of the bed, riding side by side",
    "two couples on a large bed: one couple is in cowgirl while the other couple is in sixty-nine beside them",
    "two couples on a large bed: one couple is in doggy style while the other couple is in missionary beside them",
    "two couples on a large bed: both couples lie in spooning positions facing the same direction, kissing and thrusting",
    "two couples on a couch: one couple sits on the left cushion in cowgirl while the other couple sits on the right cushion kissing and fingering",
    "two couples in a shower: both couples stand under separate showerheads, kissing and having sex against the wet glass",
    "two couples in a hot tub: steam rises around their shoulders as both couples embrace and kiss in opposite corners of the tub",
    "two couples on a living room rug: both couples lie on their sides facing each other in sixty-nine",
    "four people on a bed in a daisy chain: arranged in a square on their sides, each person giving oral sex to the person in front of them",
    "four women on a bed: two women kiss and finger each other on the left while two women scissor on the right",
    "four women on a bed: one woman lies in the center with her legs spread while three women kneel around her licking her pussy and breasts",
    "four women on a bed: all four women sit in a circle on the mattress, kissing and touching each other's breasts",
    "four women in a bathtub: all four women sit in the warm water, kissing and caressing each other's wet shoulders",
    "four women on a bed: two women wear strap-on harnesses penetrating the other two women from behind in doggy style",
    "four women on a bed: two pairs of women share double-ended dildos side by side on the mattress",
    "four women on a bed: one woman sits on a second woman's face while the other two women kneel beside them kissing",
    "four men on a bed: two couples in doggy style side by side, each top gripping his partner's hips",
    "four men on a bed: one man kneels on all fours in the center while one man penetrates his anus, another gets a blowjob, and the fourth strokes himself",
    "four men on a bed: all four men kneel in a circle facing inward, stroking each other's penises in a circle jerk",
    "four men on a bed: two pairs of men lie in sixty-nine side by side on the mattress",
    "four men in a shower: two men kiss against the wet wall while the other two men kneel in front of them giving blowjobs",
    "four men in a sauna: sweat glistens on their bare skin as all four men sit on the wooden bench kissing and stroking each other",
    "three men and one woman on a bed: the woman kneels on all fours while one man penetrates her vagina, one gets a blowjob, and the third strokes himself",
    "three men and one woman on a bed: the woman lies on her back while one man penetrates her vagina, one penetrates her anus, and the third gets a blowjob",
    "three men and one woman on a bed: the woman kneels on the floor surrounded by three standing men, taking turns sucking their penises",
    "three men and one woman on a bed: the woman lies on her back with all three men standing around her stroking their penises for a bukkake",
    "three men and one woman on a couch: the woman sits in the center stroking two men's penises while kissing the third man",
    "three women and one man on a bed: the man lies on his back while one woman rides his penis, one rides his face, and the third sucks his balls",
    "three women and one man on a bed: the man sits against the headboard while all three women kneel between his legs kissing and licking his penis together",
    "three women and one man on a bed: the man stands beside the bed while all three women kneel on the mattress looking up for a group facial",
    "three women and one man on a couch: the man sits in the center with two women on his lap and the third kneeling in front of him",
    "three women and one man in a hot tub: the man sits on the submerged bench surrounded by all three women kissing and touching him",
    "four people on a kitchen counter and floor: one couple has sex on the counter edge while the second couple kneels on the floor",
    "four people on a staircase: two couples stand on different steps, kissing and touching against the banister",
    "four people on a balcony at night: two couples lean against the railing side by side, kissing under the city lights",
    "four people on a beach at sunset: two couples lie on separate towels side by side, kissing and embracing",
    "four people in a tent: warm lantern light illuminates all four people tangled together on sleeping bags",
    "four people on a massage table and floor: oiled skin glistening as one couple is on the table and the other beside it",
    "four people in a swimming pool: two couples embrace in the chest-deep water, kissing and splashing softly",
    "four people on a bed: one person lies bound with silk sashes in the center while three partners kiss and tease their bare body",
    "four people on a bed: one person sits in a chair watching while the other three have a threesome on the bed",
    "four people on a bed: two people lie spooning in the center while the other two kneel on either side touching them",
    "four people on a bed: all four people wear sheer lingerie, lounging together on the pillows and kissing",
    "four people on a bed: one person lies on their back with a blindfold while three partners touch and kiss them",
    "four people on a bed: two couples swap partners mid-act, reaching across the mattress to kiss each other's partners",
    "four people on a bed: all four people lie on their stomachs side by side, looking back over their shoulders at the camera",
    "four people on a bed: two people stand kissing beside the bed while two people lie on the mattress looking up at them",
    "four people on a bed: one person sits cross-legged in the center while three partners lean against their shoulders kissing",
    "four people on a bed: all four people kneel upright in a row facing the camera, arms wrapped around each other's shoulders",
    "four people on a bed: two couples sit facing each other in lotus positions side by side, kissing deeply",
    "four people on a bed: one person lies on their back while three partners kneel around them kissing their neck, chest, and inner thighs",
    "four people on a couch: all four people sit squeezed together on the cushions, kissing and touching each other",
    "four people on a bed: two people lie on their backs side by side while the other two straddle them in cowgirl",
    "four people on a bed: two people kneel on all fours side by side while the other two kneel behind them in doggy style",
    "four people on a bed: one person lies on their stomach while three partners massage and kiss their bare back and shoulders",
    "four people on a bed: two people kiss deeply in the center while the other two kneel on either side stroking their thighs",
    "four people on a bed: all four people lie in a star shape with heads together in the center, smiling up at an overhead camera",
    "four people on a bed: one person sits on the edge of the bed while three partners kneel on the floor in front of them",
    "four people on a bed: two couples lie facing each other in missionary, holding hands across the gap between them",
    "four people on a bed: one person kneels in the center while three partners stand around them kissing their cheeks and shoulders",
    "four people on a bed: all four people sit in a circle playing with a wand vibrator together",
    "four people on a bed: two people use dildos on each other while the other two kiss beside them",
    "four people on a bed: one person wears a collar and leash held by one partner while two others kiss them",
    "four people on a bed: two couples stand in front of a full-length mirror, kissing and watching their reflections",
    "four people on a bed: all four people lie on their sides in a four-person spooning chain across the mattress",
    "four people on a bed: two people lie on their backs while two partners kneel between their legs giving oral sex",
    "four people on a bed: one person sits on a partner's lap while two others kneel beside them kissing",
    "four people on a bed: all four people sit cross-legged facing inward, holding hands and kissing",
    "four people on a bed: two couples have sex on opposite ends of a king-sized bed, heads toward the center",
    "four people on a bed: one person lies on their back with legs raised while two partners finger them and a third kisses them",
    "four people on a bed: two people stand kissing in a doorway while two others embrace on the bed behind them",
    "four people on a bed: all four people lie tangled together under a sheer white sheet, limbs intertwined",
    "four people on a bed: two couples kiss softly after climax, skin flushed with light sweat",
    "four people on a bed: all four people lie on their backs side by side after sex, breathing softly",
    "four people in a shower: all four stand under the warm water after sex, washing each other's shoulders",
    "four people on a bed: all four people sit wrapped in white sheets, smiling softly together",
    "four people on a bed: two couples sleep peacefully tangled together in morning sunlight",
    "four people on a bed: one person rests their head on a partner's chest while the other couple cuddles beside them",
    "four people on a bed: all four people lie in a pile of pillows, laughing and kissing",
    "four people on a bed: two people kiss in the foreground while the other couple embraces softly in the background",
    "four people on a bed: all four people kneel together on the mattress, leaning in for a group kiss",
    "four people on a bed: two couples sit on the edge of the bed, arms around each other's waists",
    "four people on a bed: one person lies in the center with their head on a partner's lap while two others lie beside them",
    "four people on a bed: all four people lie on their sides facing each other in two cozy pairs",
    "four people on a bed: two couples stand beside the bed in robes, kissing softly",
    "four people on a bed: all four people sit on the rug beside the bed, leaning against the mattress together",
    "four people on a bed: two couples lie under a warm blanket, only bare shoulders and smiling faces visible",
    "four people on a bed: all four people lie tangled together in dim candlelight, limbs intertwined",
    "four people on a bed: two couples embrace standing in front of a sunlit window",
    "four people on a bed: all four people rest quietly together on the mattress after a long night",
    "four people on a bed: all four people lie side by side on their backs, hands intertwined across the sheet",
]

# Compact Danbooru / e621 / Pony tag equivalents for every Flux-detailed scenario above.
# Built positionally alongside each SCENARIOS_* list so Pony gets clean tags instead of truncated prose.
_SCENARIOS_PONY_MAP_PARTS = (
    (SCENARIOS_SOLO, [
        "lying on back, spread legs, female masturbation, fingering, on bed",
        "sitting on bed, spread legs, female masturbation, clitoris stimulation",
        "all fours, arched back, female masturbation, fingering, looking back, from behind, on bed",
        "standing, shower, wet, water, female masturbation, fingering",
        "lying on stomach, pillow under hips, female masturbation, on bed",
        "sitting, armchair, spread legs, female masturbation, clitoris stimulation",
        "shower, wet, pressed against glass, breasts on glass, through glass",
        "shower, wet, pressed against glass, side view, through glass",
        "shower, wet, bent over, breasts on glass, from outside, through glass",
        "standing, full-length mirror, reflection, female masturbation",
        "pressed against mirror, breasts on glass, full-length mirror, reflection",
        "bent over, bathroom sink, arched back, mirror, from behind",
        "sitting on kitchen counter, spread legs, kitchen",
        "straddling sofa armrest, sofa, sitting",
        "sitting on washing machine, spread legs, laundry room",
        "lying on back, on bed, spread legs, holding own legs, presenting",
        "kneeling, top-down bottom-up, spread ass, looking back, from behind, on bed",
        "lying on back, oiled skin, glossy skin, towel, female masturbation",
        "standing, wet skin, open towel, after shower, bathroom",
        "sitting, office chair, desk, skirt lift, hand under skirt, female masturbation",
        "car interior, sitting, unbuttoned jeans, hand in panties, female masturbation",
        "on bed, spread legs, female masturbation, caught, doorway, voyeur",
        "voyeur, peeking through door, on bed, framing",
        "mirror selfie, holding phone, nude, full-length mirror, voyeur in reflection",
        "kneeling, on bed, looking back, from behind, wedgie, panties aside",
        "peeing, squatting, spread legs, puddle",
        "peeing, standing, puddle",
        "peeing, spread legs, lying on back",
        "1girl, solo, fingering, breast grab, lying on back, on bed",
        "1girl, solo, fingering, sitting on bed, spread legs",
        "1girl, solo, fingering from behind, all fours, on bed",
        "1girl, solo, mirror, shirt lift, nipple pinch, standing",
        "1girl, solo, clit rubbing, panties, sitting on armchair",
        "1girl, solo, rubbing against mattress, lying on stomach, on bed",
        "1girl, solo, shower, fingering, standing, wet",
        "1girl, solo, bathtub, bubble bath, clit rubbing, reclining",
        "1girl, solo, panties aside, spreading pussy, sitting on rug",
        "1girl, solo, clit rubbing, legs up, lying on back, on couch",
        "1girl, solo, breast grab, sitting on stool, spread legs",
        "1girl, solo, undressing, bikini bottoms, looking back, standing",
        "1girl, solo, fingering, biting lip, lying on side, on bed",
        "1girl, solo, sitting on toilet, panties around ankles",
        "1girl, solo, balcony, night, skirt lift, standing",
        "1girl, solo, legs behind head, spread legs, lying on back, on bed",
        "1girl, solo, breast press, kneeling, on bed",
        "1girl, solo, washing machine, sitting, arched back",
        "1girl, solo, oiled, massage table, touching breasts, lying on back",
        "1girl, solo, doorway, hand in shorts, standing",
        "1girl, solo, car backseat, skirt lift, clit rubbing",
        "1girl, solo, beach, untying bikini top, lying on towel",
        "1girl, solo, yoga mat, child pose, looking back",
        "1girl, solo, piano bench, sitting, spread legs",
        "1girl, solo, spreading pussy, pillow under hips, lying on back, on bed",
        "1girl, solo, window, undressing, unhook bra, standing",
        "1girl, solo, sitting on desk, spread legs, leaning back",
        "1girl, solo, lying on stomach, looking back, squeezing buttocks, on bed",
        "1girl, solo, kneeling, ass up, spreading buttocks, on bed",
        "1girl, solo, hammock, hand between thighs, sitting",
        "1girl, solo, lace bodysuit, crotch aside, standing",
        "1girl, solo, hand mirror, spread legs, lying on back, on bed",
        "1girl, solo, staircase, hand in panties, sitting",
        "1girl, solo, touching body, lying on side, on couch",
        "1girl, solo, waterfall, wet, breast grab, standing",
        "1girl, solo, gym mat, splits, stretching",
        "1girl, solo, nipple pinch, arched back, lying on back, on bed",
        "1girl, solo, licking own nipple, kneeling, on bed",
        "1girl, solo, sitting backwards on chair, bare back, looking back",
        "1girl, solo, fingering, three fingers, eyes rolled back, lying on back, on bed",
        "1girl, solo, hallway, dress lift, no panties, standing",
        "1girl, solo, thigh-highs, putting on stockings, sitting on bed",
        "1girl, solo, lying on stomach, flexing buttocks, on rug",
        "1girl, solo, kitchen, clit rubbing, wet panties, standing",
        "1girl, solo, hot tub, reclining, bare breasts",
        "1girl, solo, spitting on fingers, spread legs, lying on back, on bed",
        "1girl, solo, thigh-highs, kneeling, breast grab, on bed",
        "1girl, solo, bathroom, mirror, breast press, standing",
        "1girl, solo, pillow humping, lying on side, on bed",
        "1girl, solo, ottoman, clit rubbing, sitting",
        "1girl, solo, garden, sundress, skirt lift, standing",
        "1girl, solo, sheer robe, open robe, lying on back, on bed",
        "1girl, solo, sitting on bed, kissing knee, inner thigh",
        "1girl, solo, all fours, looking back, on rug",
        "1girl, solo, breast slap, biting lip, lying on back, on bed",
        "1girl, solo, silk scarf, tied wrists, standing",
        "1girl, solo, window sill, rain, bare shoulders, sitting",
        "1girl, solo, clit rubbing, hair pull, lying on back, on bed",
        "1girl, solo, shower, soap foam, lathering breasts, standing",
        "1girl, solo, sitting on bed, v-shaped legs, spread legs",
        "1girl, solo, anal fingering, lying on stomach, on bed",
        "1girl, solo, mirror selfie, unbuttoned shirt, low angle, standing",
        "1girl, solo, couch, feet on table, fingering, sitting",
        "1girl, solo, holding breasts up, lying on back, on bed",
        "1girl, solo, kneeling, arched back, hands on hips, on bed",
        "1girl, solo, unzipping dress, bare back, standing",
        "1girl, solo, afterglow, trembling, lying on back, on bed",
        "1girl, solo, wet hair, sitting on bed, bare thighs",
        "1girl, solo, flushed, sweat, lying on side, on bed",
        "1girl, solo, sheer camisole, stretching, standing",
        "1girl, solo, afterglow, eyes half-closed, lying on back, on bed",
        "1girl, solo, cross-legged, smiling, sitting on bed",
    ]),
    (SCENARIOS_SOLO_TOYS, [
        "dildo, vaginal object insertion, lying on back, spread legs, on bed",
        "dildo riding, suction cup dildo, kneeling, on bed",
        "dildo, vaginal object insertion, sitting on bed, spread legs",
        "dildo, deep vaginal insertion, lying on back, spread legs, on bed",
        "dildo, anal object insertion, all fours, from behind, on bed",
        "dildo riding, anal object insertion, suction cup dildo, sitting on bed",
        "dildo, anal object insertion, lying on side, on bed",
        "vibrator, clitoris stimulation, female masturbation, armchair, spread legs",
        "vibrator, clitoris stimulation, female masturbation, lying on back, spread legs, on bed",
        "wand vibrator, clitoris stimulation, female masturbation, lying on back, on bed",
        "vibrator, standing, foot on chair, skirt lift, female masturbation",
        "wand vibrator, butt plug, anal object insertion, lying on back, spread legs, on bed",
        "butt plug, anal object insertion, lying on back, spread legs, holding own legs, on bed",
        "butt plug, anal object insertion, kneeling, looking back, from behind",
        "butt plug, anal object insertion, all fours, from behind, on bed",
        "dragon dildo, oversized dildo, vaginal object insertion, lying on back, spread legs, on bed",
        "dragon dildo, oversized dildo, anal object insertion, all fours, from behind, on bed",
        "dragon dildo, oversized dildo, dildo riding, kneeling, on bed",
        "sex machine, fucking machine, vaginal object insertion, reclining, spread legs",
        "sex machine, fucking machine, anal object insertion, all fours, on bed",
        "sybian, ride-on vibrator, sitting, spread legs, female masturbation",
        "1girl, solo, wand vibrator, nipple pinch, lying on back, on couch",
        "1girl, solo, dildo on chair, riding, sitting",
        "1girl, solo, dildo on wall, shower, riding, wet",
        "1girl, solo, glass dildo, vaginal, lying on back, on bed",
        "1girl, solo, butt plug, all fours, looking back, on bed",
        "1girl, solo, bullet vibrator, biting lip, lying on side, on bed",
        "1girl, solo, vibrator, bathtub, sitting on edge",
        "1girl, solo, rabbit vibrator, vaginal, lying on back, on bed",
        "1girl, solo, wand vibrator, mirror, standing",
        "1girl, solo, wand vibrator, lying on stomach, on bed",
        "1girl, solo, dildo, vaginal, cross-legged, sitting on rug",
        "1girl, solo, anal beads, insertion, lying on back, on bed",
        "1girl, solo, sucking dildo, kneeling, on bed",
        "1girl, solo, suction toy, clit stimulation, lying on back, on bed",
        "1girl, solo, wand vibrator, panties, sitting on desk",
        "1girl, solo, nipple clamps, chain, fingering, lying on back, on bed",
        "1girl, solo, g-spot dildo, all fours, from behind, on rug",
        "1girl, solo, vibrating egg, clit stimulation, lying on side, on couch",
        "1girl, solo, bullet vibrator, sitting on toilet",
        "1girl, solo, spreader bar, wand vibrator, lying on back, on bed",
        "1girl, solo, panty vibrator, remote control, standing",
        "1girl, solo, double-ended dildo, vaginal, lying on back, on bed",
        "1girl, solo, dildo on stool, riding, kneeling",
        "1girl, solo, blindfold, glass dildo, lying on back, on bed",
        "1girl, solo, wand vibrator, sitting on armchair",
        "1girl, solo, tail butt plug, lying on stomach, looking back, on bed",
        "1girl, solo, bullet vibrator, panties, doorway, standing",
        "1girl, solo, vibrating dildo, vaginal, lying on back, on bed",
        "1girl, solo, anal beads, pulling out, all fours, on bed",
        "1girl, solo, wand vibrator, spreading pussy, sitting on bed",
        "1girl, solo, oiled, glass dildo, massage table, lying on back",
        "1girl, solo, wand vibrator, kitchen, standing",
        "1girl, solo, black dildo, vaginal, lying on back, on bed",
        "1girl, solo, dildo on floor, riding, yoga mat, kneeling",
        "1girl, solo, suction toy, lying on side, on bed",
        "1girl, solo, vibrator, vaginal, piano bench, sitting",
        "1girl, solo, metal butt plug, fingering, lying on back, on bed",
        "1girl, solo, wand vibrator, lingerie, stockings, standing",
        "1girl, solo, wand vibrator, nipple stimulation, fingering, lying on back, on bed",
        "1girl, solo, dildo on bed, riding, breast grab, kneeling",
        "1girl, solo, dildo, legs up, lying on back, on bed",
        "1girl, solo, bullet vibrator, car backseat, sitting",
        "1girl, solo, butt plug, lying on stomach, on rug",
        "1girl, solo, wand vibrator, shower, standing, wet",
        "1girl, solo, dual vibrator, double penetration, lying on back, on bed",
        "1girl, solo, sex machine, vaginal, all fours, on bed",
        "1girl, solo, sex machine, anal, lying on back, on bed",
        "1girl, solo, sybian, leaning forward, handlebars",
        "1girl, solo, collar, leash, wand vibrator, lying on back, on bed",
        "1girl, solo, bullet vibrator, vaginal, sitting on bed",
        "1girl, solo, butt plug, insertion, knees to chest, lying on back, on bed",
        "1girl, solo, dildo on mirror, sucking dildo, standing",
        "1girl, solo, dildo, from behind, lying on side, on bed",
        "1girl, solo, suction toy, sitting on couch",
        "1girl, solo, wand vibrator, trembling, lying on back, on bed",
        "1girl, solo, glass dildo, kneeling, on bed",
        "1girl, solo, vibrator, panties aside, lying on back, on bed",
        "1girl, solo, rabbit vibrator, sitting on chair",
        "1girl, solo, bullet vibrator, lying on stomach, on bed",
        "1girl, solo, two dildos, licking dildo, standing",
        "1girl, solo, dragon dildo, fingering, lying on back, on bed",
        "1girl, solo, glass dildo, anal, kneeling, on bed",
        "1girl, solo, wand vibrator, over sheet, lying on back, on bed",
        "1girl, solo, dildo on bathtub, riding, sitting",
        "1girl, solo, vibrating dildo, lying on side, on rug",
        "1girl, solo, bullet vibrator, balcony, night, standing",
        "1girl, solo, wand vibrator, pillow over face, lying on back, on bed",
        "1girl, solo, dildo on headboard, sucking dildo, all fours, on bed",
        "1girl, solo, suction toy, hand mirror, cross-legged, on bed",
        "1girl, solo, dildo, butt plug, double penetration, lying on back, on bed",
        "1girl, solo, glass dildo, shower, standing, wet",
        "1girl, solo, afterglow, wand vibrator, flushed, lying on back, on bed",
        "1girl, solo, bullet vibrator, breast grab, sitting on bed",
        "1girl, solo, dildo, anal, lying on back, on bed",
        "1girl, solo, vibrating egg, vaginal, kneeling, on bed",
        "1girl, solo, wand vibrator, playful, lying on back, on bed",
        "1girl, solo, glass dildo, after use, sitting on bed",
        "1girl, solo, afterglow, wand vibrator, breathless, lying on back, on bed",
        "1girl, solo, afterglow, butt plug, smiling, sitting on bed",
    ]),
    (SCENARIOS_STRAIGHT, [
        "hetero, vaginal, sex from behind, doggy style, all fours, on bed",
        "hetero, vaginal, bent over table, sex from behind, standing sex",
        "hetero, vaginal, standing sex, sex from behind, embrace",
        "hetero, vaginal, missionary, lying on back, spread legs, on bed",
        "hetero, vaginal, missionary, legs over shoulders, standing sex, on bed",
        "hetero, vaginal, mating press, legs up, missionary, on bed",
        "hetero, vaginal, cowgirl position, girl on top, on bed",
        "hetero, vaginal, reverse cowgirl, looking back, on bed",
        "hetero, vaginal, lotus position, sitting sex, straddling, on bed",
        "hetero, anal, sex from behind, doggy style, all fours, on bed",
        "hetero, anal, legs up, lying on back, on bed",
        "hetero, anal, prone bone, lying on stomach, on bed",
        "hetero, anal, top-down bottom-up, sex from behind, on bed",
        "hetero, fellatio, blowjob, kneeling, standing, hand on shaft",
        "hetero, fellatio, blowjob, lying on back, kneeling between legs, on bed",
        "hetero, cunnilingus, lying on back, spread legs, kneeling, on bed",
        "hetero, irrumatio, head hanging off bed, fellatio, on bed",
        "hetero, facesitting, cunnilingus, on bed",
        "hetero, clothed sex, skirt lift, panties aside, vaginal, on bed",
        "hetero, car interior, fingering, night, streetlight",
        "hetero, cowgirl, riding, vaginal, on bed",
        "hetero, reverse cowgirl, riding, vaginal, on bed",
        "hetero, missionary, kissing, vaginal, on bed",
        "hetero, spooning, lying on side, vaginal, from behind, on bed",
        "hetero, standing sex, against wall, legs wrapped around waist, vaginal",
        "hetero, shower, sex from behind, standing, wet, vaginal",
        "hetero, kitchen counter, standing sex, sitting on counter, vaginal",
        "hetero, bent over, sex from behind, on couch, vaginal",
        "hetero, sitting on chair, cowgirl, riding, vaginal",
        "hetero, sitting on chair, reverse cowgirl, riding, vaginal",
        "hetero, legs on shoulders, missionary, vaginal, on bed",
        "hetero, 69, lying on side, fellatio, cunnilingus, on bed",
        "hetero, titjob, paizuri, straddling, on bed",
        "hetero, handjob, lying on back, sitting between legs, on bed",
        "hetero, footjob, bare feet, lying on back, on bed",
        "hetero, doggy style, all fours, sex from behind, vaginal, on bed",
        "hetero, prone bone, lying on stomach, vaginal, on bed",
        "hetero, on desk, standing sex, lying on back, vaginal",
        "hetero, bathtub, reverse cowgirl, wet, vaginal",
        "hetero, missionary, anal, pillow under hips, on bed",
        "hetero, reverse cowgirl, anal, riding, on bed",
        "hetero, cowgirl, anal, riding, on bed",
        "hetero, staircase, sex from behind, standing, vaginal",
        "hetero, washing machine, sitting, standing sex, vaginal",
        "hetero, hot tub, steam, cunnilingus, kneeling",
        "hetero, oiled, massage table, sex from behind, vaginal",
        "hetero, balcony, night, skirt lift, sex from behind, vaginal",
        "hetero, missionary, legs wrapped around waist, vaginal, on rug",
        "hetero, fellatio, kneeling on floor, sitting on bed",
        "hetero, cum on breasts, handjob, lying on back, on bed",
        "hetero, facial, kneeling, looking up, on bed",
        "hetero, thighjob, oiled thighs, lying on back, on bed",
        "hetero, licking balls, fellatio, sitting on bed, kneeling",
        "hetero, lying on side, anal, from behind, on bed",
        "hetero, cunnilingus, kneeling on floor, on couch",
        "hetero, facesitting, handjob, on bed",
        "hetero, car backseat, cowgirl, riding, vaginal",
        "hetero, bondage, tied wrists, missionary, vaginal, on bed",
        "hetero, bondage, tied wrists, doggy style, vaginal, on bed",
        "hetero, lingerie, crotchless panties, missionary, vaginal, on bed",
        "hetero, knees to chest, standing sex, vaginal, on bed",
        "hetero, 69, reverse 69, fellatio, cunnilingus, on bed",
        "hetero, lotus position, sitting, kissing, vaginal, on bed",
        "hetero, leg on shoulder, lying on side, vaginal, on bed",
        "hetero, sauna, sweat, bent over, sex from behind, vaginal",
        "hetero, beach, sunset, missionary, vaginal",
        "hetero, tent, sleeping bag, missionary, vaginal",
        "hetero, doggy style, anal, clit rubbing, on bed",
        "hetero, fingering, breast kiss, lying on back, on bed",
        "hetero, prone bone, pillow under hips, vaginal, on bed",
        "hetero, standing sex, sitting on bed edge, vaginal",
        "hetero, squatting cowgirl, riding, vaginal, on bed",
        "hetero, squatting reverse cowgirl, riding, vaginal, on bed",
        "hetero, doorway, standing sex, leg lift, vaginal",
        "hetero, piano bench, cunnilingus, kneeling",
        "hetero, blindfold, cunnilingus, lying on back, on bed",
        "hetero, lying on top, chest to chest, grinding, on bed",
        "hetero, doggy style, hair pull, looking back, vaginal, on bed",
        "hetero, deepthroat, standing, kneeling on bed",
        "hetero, teasing, rubbing clit with penis, on bed",
        "hetero, thigh-highs, high heels, missionary, vaginal, on bed",
        "hetero, spooning, lying on side, vaginal, on couch",
        "hetero, titjob, sitting on chest, on bed",
        "hetero, fellatio, from side, lying on back, on bed",
        "hetero, doggy style, spanking, vaginal, on bed",
        "hetero, missionary, ankles crossed, vaginal, on bed",
        "hetero, fellatio, handjob, kneeling on floor, sitting on bed",
        "hetero, fingering, kissing stomach, lying on back, on bed",
        "hetero, prone bone, anal, knees tucked, on bed",
        "hetero, 69, facesitting, fellatio, cunnilingus, on bed",
        "hetero, skirt lift, cunnilingus, sitting on bed, kneeling",
        "hetero, sitting on lap, breast grab, on bed",
        "hetero, v-shaped legs, missionary, vaginal, on bed",
        "hetero, cum on butt, doggy style, pull out, on bed",
        "hetero, cum on tongue, mouth open, lying on back, on bed",
        "hetero, creampie, spread legs, lying on back, on bed",
        "hetero, afterglow, cuddling, sweat, lying on side, on bed",
        "hetero, afterglow, head on chest, sheet, on bed",
        "hetero, afterglow, shower, kissing, wet",
        "hetero, missionary, kissing neck, legs wrapped around waist, on bed",
    ]),
    (SCENARIOS_LESBIAN, [
        "yuri, 2girls, lying on top, chest to chest, nude, on bed",
        "yuri, 2girls, cuddling, lying on side, nude, on bed",
        "yuri, 2girls, cunnilingus, lying on back, spread legs, on bed",
        "yuri, 2girls, tribbing, scissoring, on bed",
        "yuri, 2girls, kissing, kneeling, fingering, on bed",
        "yuri, 2girls, cunnilingus, sitting on bed, kneeling",
        "yuri, 2girls, 69, mutual cunnilingus, lying on side, on bed",
        "yuri, 2girls, standing, tribbing, thigh grinding",
        "yuri, 2girls, standing, pinned against wall, kissing, tribbing",
        "yuri, 2girls, facesitting, cunnilingus, sitting on chair",
        "yuri, 2girls, bathtub, wet, fingering",
        "yuri, 2girls, straddling, breast sucking, nipple play, on couch",
        "yuri, 2girls, spooning, lying on side, fingering from behind, on bed",
        "yuri, 2girls, shower, wet, steam, kissing, breasts pressed together, standing",
        "yuri, 2girls, facesitting, cunnilingus, lying on back, squatting, on bed",
        "yuri, 2girls, mutual masturbation, lying on back, kissing, overhead, on bed",
        "yuri, 2girls, anilingus, all fours, kneeling, from behind, on bed",
        "yuri, 2girls, foot worship, licking foot, bare feet, kneeling, on bed",
        "yuri, 2girls, cunnilingus, sitting on desk, standing, legs over shoulders",
        "yuri, 2girls, lotus position, straddling, tribbing, kissing, sitting, on bed",
        "yuri, 2girls, cunnilingus, sitting on counter, standing, spread legs",
        "yuri, 2girls, cunnilingus, lying on stomach, from behind, on couch",
        "yuri, 2girls, car interior, fingering, kneeling, reclining",
        "yuri, 2girls, mutual fingering, lying on side, kissing, overhead, on rug",
        "yuri, 2girls, mirror, standing, fingering from behind, breast grab",
        "yuri, 2girls, cunnilingus, sitting on stairs, kneeling",
        "yuri, 2girls, cunnilingus, legs on shoulders, lying on back, on bed",
        "yuri, 2girls, swimming pool, wet, fingering, spread legs",
        "yuri, 2girls, straddling, lying on stomach, kissing back, on bed",
        "yuri, 2girls, kneeling, fingering from behind, neck kiss, on bed",
        "yuri, 2girls, washing machine, sitting, clit rubbing, kissing",
        "yuri, 2girls, facesitting, upside down, standing, on bed",
        "yuri, 2girls, breast sucking, sitting on armchair, kneeling",
        "yuri, 2girls, scissoring, tribbing, lying on side, on bed",
        "yuri, 2girls, sauna, sweat, fingering, reclining",
        "yuri, 2girls, thighjob, tribbing, kneeling, lying on back, on bed",
        "yuri, 2girls, clothed sex, skirt lift, cunnilingus, standing",
        "yuri, 2girls, breast smother, straddling, pinned wrists, on bed",
        "yuri, 2girls, balcony, night, fingering from behind, skirt lift",
        "yuri, 2girls, cunnilingus, anilingus, lying on side, leg lift, on bed",
        "yuri, 2girls, oiled, body slide, massage table, lying on stomach",
        "yuri, 2girls, fingering, sitting on bed, lying between legs",
        "yuri, 2girls, hot tub, steam, cunnilingus, kneeling",
        "yuri, 2girls, panties aside, cunnilingus, clit licking, on bed",
        "yuri, 2girls, mutual fingering, sitting, legs over lap, on couch",
        "yuri, 2girls, cunnilingus from below, all fours, lying on back, on bed",
        "yuri, 2girls, standing, legs wrapped around waist, wall, kissing",
        "yuri, 2girls, cunnilingus, fingering, knees to chest, on bed",
        "yuri, 2girls, yoga mat, backbend, fingering, kissing stomach",
        "yuri, 2girls, tribbing, grinding from behind, lying on side, on bed",
        "yuri, 2girls, armpit licking, lying on back, kissing, on bed",
        "yuri, 2girls, neck biting, lying on stomach, cuddling, on bed",
        "yuri, 2girls, inner thigh licking, sitting on bed, kneeling",
        "yuri, 2girls, navel licking, breast grab, lying on back, on bed",
        "yuri, 2girls, nipple pinching, lying on back, kneeling, on bed",
        "yuri, 2girls, bondage, tied wrists, hair pull, kissing, kneeling, on bed",
        "yuri, 2girls, clothed sex, jeans, dry humping, straddling, on couch",
        "yuri, 2girls, lingerie, lace panties, tribbing, kneeling, on bed",
        "yuri, 2girls, beach, outdoor, cunnilingus, lying on back",
        "yuri, 2girls, forest, outdoor, cunnilingus, against tree, kneeling",
        "yuri, 2girls, tent, sleeping bag, fingering, kissing, lying on side",
        "yuri, 2girls, hammock, cuddling, kissing, tribbing",
        "yuri, 2girls, office chair, reverse straddling, grinding, sitting",
        "yuri, 2girls, piano bench, breast sucking, sitting, blouse lift",
        "yuri, 2girls, gym mat, sportswear, fingering, kissing, lying on side",
        "yuri, 2girls, spreading pussy, kneeling, lying on back, on bed",
        "yuri, 2girls, breast smother, sitting on chest, lying on back, on bed",
        "yuri, 2girls, spitting, clit rubbing, fingering, lying on back, on bed",
        "yuri, 2girls, cunnilingus, leg on shoulder, inner thigh kiss, on bed",
        "yuri, 2girls, spanking, kneeling, arched back, on bed",
        "yuri, 2girls, fingering, three fingers, clit rubbing, lying on back, on bed",
        "yuri, 2girls, mutual breast sucking, sitting, cross-legged, on bed",
        "yuri, 2girls, cunnilingus, pillow under hips, lying on back, on bed",
        "yuri, 2girls, rimming, cunnilingus, from behind, kneeling, on bed",
        "yuri, 2girls, bathtub, sitting on lap, fingering from behind, wet",
        "yuri, 2girls, shower, cunnilingus from behind, kneeling, wet",
        "yuri, 2girls, kitchen table, fingering, kissing stomach, lying on back",
        "yuri, 2girls, staircase, skirt lift, cunnilingus from behind, standing",
        "yuri, 2girls, ottoman, cunnilingus, kneeling, lying on back",
        "yuri, 2girls, clit rubbing, lying on side, spooning, on bed",
        "yuri, 2girls, fingering, lying across lap, sitting on bed",
        "yuri, 2girls, tongue kiss, kneeling, breasts pressed together, on bed",
        "yuri, 2girls, tribbing, grinding, lying on top, on bed",
        "yuri, 2girls, kissing hipbones, lying on back, kneeling, on bed",
        "yuri, 2girls, fingering from underneath, lying on stomach, on bed",
        "yuri, 2girls, breast smother, standing, sitting on bed",
        "yuri, 2girls, thighjob, straddling thigh, lying on back, on bed",
        "yuri, 2girls, breast grab, all fours, lying underneath, on bed",
        "yuri, 2girls, footjob, bare feet, lying on back, on bed",
        "yuri, 2girls, 69, reverse 69, fingering, cunnilingus, on bed",
        "yuri, 2girls, collarbone biting, neck sucking, sitting, on bed",
        "yuri, 2girls, cunnilingus, labia licking, lying on back, on bed",
        "yuri, 2girls, double fingering, vaginal, anal, lying on back, on bed",
        "yuri, 2girls, breast press, kneeling, sitting, on bed",
        "yuri, 2girls, thigh grinding, from behind, lying on side, on bed",
        "yuri, 2girls, fingering, eye contact, v-shaped legs, lying on back, on bed",
        "yuri, 2girls, massage, straddling back, lying on stomach, on bed",
        "yuri, 2girls, cunnilingus, rapid licking, trembling thighs, on bed",
        "yuri, 2girls, afterglow, cuddling, flushed, sweat, lying on side, on bed",
        "yuri, 2girls, bikini aside, cunnilingus, lounge chair, sunlight",
    ]),
    (SCENARIOS_LESBIAN_TOYS, [
        "yuri, 2girls, strap-on, vaginal, doggy style, sex from behind, on bed",
        "yuri, 2girls, strap-on, vaginal, missionary, on bed",
        "yuri, 2girls, strap-on, prone bone, lying on stomach, on bed",
        "yuri, 2girls, strap-on, standing sex, sitting on bed",
        "yuri, 2girls, double-ended dildo, kneeling, facing each other, on bed",
        "yuri, 2girls, double-ended dildo, lying on back, spread legs, on bed",
        "yuri, 2girls, wand vibrator, clitoris stimulation, lying on back, on bed",
        "yuri, 2girls, vibrator, kissing, sitting on bed",
        "yuri, 2girls, dildo, vaginal object insertion, lying on back, spread legs, on bed",
        "yuri, 2girls, dildo, vaginal object insertion, all fours, from behind, on bed",
        "yuri, 2girls, butt plug, anal object insertion, all fours, from behind, on bed",
        "yuri, 2girls, strap-on, oral, blowjob, lying on back, facesitting, on bed",
        "yuri, 2girls, strap-on, oral, blowjob, sitting on bed, standing",
        "yuri, 2girls, strap-on, cowgirl, riding, vaginal, on bed",
        "yuri, 2girls, strap-on, reverse cowgirl, riding, vaginal, on bed",
        "yuri, 2girls, strap-on, standing sex, against wall, vaginal",
        "yuri, 2girls, strap-on, shower, sex from behind, standing, wet",
        "yuri, 2girls, strap-on, bent over, sex from behind, on couch",
        "yuri, 2girls, strap-on, kitchen counter, standing sex, kissing",
        "yuri, 2girls, strap-on, spooning, lying on side, sex from behind, on bed",
        "yuri, 2girls, strap-on, anal, all fours, from behind, on bed",
        "yuri, 2girls, strap-on, sitting, cowgirl, on bed",
        "yuri, 2girls, strap-on, reverse cowgirl, sitting on chair",
        "yuri, 2girls, strap-on, legs on shoulders, missionary, on bed",
        "yuri, 2girls, strap-on, lying on side, missionary, on bed",
        "yuri, 2girls, strap-on, on desk, standing sex, lying on back",
        "yuri, 2girls, double-ended dildo, kneeling, kissing, on bed",
        "yuri, 2girls, double-ended dildo, lying on back, grinding, on bed",
        "yuri, 2girls, double-ended dildo, sitting, kissing, on couch",
        "yuri, 2girls, double-ended dildo, lying on side, on bed",
        "yuri, 2girls, double-ended dildo, all fours, from behind, on bed",
        "yuri, 2girls, wand vibrator, breast licking, lying on back, on bed",
        "yuri, 2girls, wand vibrator, fingering, sitting on bed",
        "yuri, 2girls, wand vibrator, neck kiss, on couch",
        "yuri, 2girls, wand vibrator, shared, lying on side, on bed",
        "yuri, 2girls, wand vibrator, from behind, lying on stomach, on bed",
        "yuri, 2girls, wand vibrator, facesitting, cunnilingus, on bed",
        "yuri, 2girls, wand vibrator, bondage, tied wrists, on bed",
        "yuri, 2girls, wand vibrator, clothed, panties, on bed",
        "yuri, 2girls, bullet vibrator, cunnilingus, lying on back, on bed",
        "yuri, 2girls, bullet vibrator, sitting on lap, on bed",
        "yuri, 2girls, vibrator, bathtub, wet, reclining",
        "yuri, 2girls, glass dildo, vaginal, lying on back, on bed",
        "yuri, 2girls, glass dildo, all fours, from behind, on bed",
        "yuri, 2girls, dildo, sucking dildo, kneeling, on bed",
        "yuri, 2girls, dildo, lying on side, kissing, on bed",
        "yuri, 2girls, dildo, sitting on bed, kneeling",
        "yuri, 2girls, dildo, wand vibrator, lying on back, on bed",
        "yuri, 2girls, butt plug, cunnilingus, lying on back, on bed",
        "yuri, 2girls, butt plug, massage, lying on stomach, on bed",
        "yuri, 2girls, butt plug, dildo, all fours, on bed",
        "yuri, 2girls, butt plug, insertion, lying on back, on bed",
        "yuri, 2girls, anal beads, all fours, from behind, on bed",
        "yuri, 2girls, anal beads, fingering, lying on side, on bed",
        "yuri, 2girls, suction toy, clit stimulation, lying on back, on bed",
        "yuri, 2girls, sybian, riding, breast licking, on bed",
        "yuri, 2girls, sybian, riding, kissing, on bed",
        "yuri, 2girls, sex machine, vaginal, lying on back, on bed",
        "yuri, 2girls, sex machine, vaginal, all fours, from behind, on bed",
        "yuri, 2girls, nipple clamps, chain, fingering, on bed",
        "yuri, 2girls, nipple clamps, cunnilingus, lying on back, on bed",
        "yuri, 2girls, vibrating egg, remote control, sitting, on bed",
        "yuri, 2girls, panty vibrator, remote control, clothed, on couch",
        "yuri, 2girls, dragon dildo, vaginal, lying on back, on bed",
        "yuri, 2girls, dragon dildo, vaginal, all fours, from behind, on bed",
        "yuri, 2girls, strapless strap-on, cowgirl, riding, on bed",
        "yuri, 2girls, strapless strap-on, reverse cowgirl, riding, on bed",
        "yuri, 2girls, strap-on, double dildo, all fours, from behind, on bed",
        "yuri, 2girls, dildo, butt plug, double penetration, lying on back, on bed",
        "yuri, 2girls, vibrating dildo, lying on side, from behind, on bed",
        "yuri, 2girls, dildo on chair, riding, breast sucking",
        "yuri, 2girls, dildo on wall, shower, riding, clit rubbing, wet",
        "yuri, 2girls, dildo on floor, sucking dildo, fingering from behind",
        "yuri, 2girls, blindfold, feather, vibrator, lying on back, on bed",
        "yuri, 2girls, bondage, leather cuffs, dildo, lying on back, on bed",
        "yuri, 2girls, bondage, bound ankles, wand vibrator, lying on stomach, on bed",
        "yuri, 2girls, collar, leash, strap-on, from behind, on bed",
        "yuri, 2girls, spreader bar, wand vibrator, lying on back, on bed",
        "yuri, 2girls, dildo, vaginal, inner thigh kiss, lying on back, on bed",
        "yuri, 2girls, wand vibrator, mutual masturbation, holding hands, on bed",
        "yuri, 2girls, dildo, mutual penetration, sitting, on bed",
        "yuri, 2girls, facesitting, vibrator, cunnilingus, on bed",
        "yuri, 2girls, strap-on, deepthroat, standing, lying on back, on bed",
        "yuri, 2girls, strap-on, doggy style, bent over, on bed",
        "yuri, 2girls, strap-on, facesitting, handjob, on bed",
        "yuri, 2girls, strap-on, cowgirl, sitting, on couch",
        "yuri, 2girls, strap-on, missionary, on rug",
        "yuri, 2girls, rabbit vibrator, vaginal, kissing, lying on back, on bed",
        "yuri, 2girls, rabbit vibrator, all fours, rimming, on bed",
        "yuri, 2girls, g-spot dildo, vaginal, lying on back, on bed",
        "yuri, 2girls, glass dildo, lying on side, from behind, on bed",
        "yuri, 2girls, suction toy, fingering, sitting on bed, kneeling",
        "yuri, 2girls, dual vibrator, vaginal, clit stimulation, on bed",
        "yuri, 2girls, strap-on, vibrating ring, missionary, on bed",
        "yuri, 2girls, strap-on, wand vibrator, missionary, on bed",
        "yuri, 2girls, strap-on, butt plug, missionary, on bed",
        "yuri, 2girls, strap-on, butt plug, doggy style, on bed",
        "yuri, 2girls, dildo, spanking, lying on stomach, on bed",
        "yuri, 2girls, metal butt plug, anal, kissing, lying on back, on bed",
        "yuri, 2girls, afterglow, wand vibrator, cuddling, kissing, on bed",
    ]),
    (SCENARIOS_GAY, [
        "yaoi, 2boys, anal, doggy style, sex from behind, all fours, on bed",
        "yaoi, 2boys, anal, legs up, lying on back, on bed",
        "yaoi, 2boys, anal, spooning, lying on side, on bed",
        "yaoi, 2boys, anal, reverse cowboy, straddling, on bed",
        "yaoi, 2boys, fellatio, blowjob, kneeling, standing",
        "yaoi, 2boys, 69, mutual fellatio, lying on side, on bed",
        "yaoi, 2boys, anal, bent over table, standing sex, sex from behind",
        "yaoi, 2boys, shower, wet, fellatio, kneeling",
        "yaoi, 2boys, anal, prone bone, lying on stomach, on bed",
        "yaoi, 2boys, anal, sitting sex, straddling, chair",
        "yaoi, 2boys, anal, standing sex, against wall, sex from behind",
        "yaoi, 2boys, thigh sex, standing, from behind",
        "yaoi, 2boys, anal, missionary, lying on back, on bed",
        "yaoi, 2boys, anal, cowboy, riding, on bed",
        "yaoi, 2boys, anal, reverse cowboy, riding, on bed",
        "yaoi, 2boys, anal, doggy style, all fours, on bed",
        "yaoi, 2boys, anal, spooning, lying on side, on bed",
        "yaoi, 2boys, fellatio, sitting on bed, kneeling",
        "yaoi, 2boys, fellatio, standing, kneeling on floor",
        "yaoi, 2boys, anal, legs on shoulders, missionary, on bed",
        "yaoi, 2boys, handjob, sitting on couch",
        "yaoi, 2boys, mutual handjob, kissing, lying on back, on bed",
        "yaoi, 2boys, frotting, kneeling, facing each other, on bed",
        "yaoi, 2boys, anal, shower, sex from behind, standing, wet",
        "yaoi, 2boys, anal, kitchen counter, standing sex",
        "yaoi, 2boys, anal, bent over, sex from behind, on couch",
        "yaoi, 2boys, anal, reverse cowgirl, sitting on chair",
        "yaoi, 2boys, rimming, all fours, from behind, on bed",
        "yaoi, 2boys, rimming, knees to chest, lying on back, on bed",
        "yaoi, 2boys, irrumatio, head hanging off bed, fellatio, on bed",
        "yaoi, 2boys, car backseat, fellatio, kneeling",
        "yaoi, 2boys, sauna, sweat, anal, bent over, from behind",
        "yaoi, 2boys, hot tub, steam, anal, sitting on lap",
        "yaoi, 2boys, oiled, massage table, anal, from behind",
        "yaoi, 2boys, balcony, night, anal, sex from behind",
        "yaoi, 2boys, anal, missionary, legs wrapped around waist, on rug",
        "yaoi, 2boys, cum on chest, handjob, lying on back, on bed",
        "yaoi, 2boys, facial, kneeling, looking up, on bed",
        "yaoi, 2boys, fellatio, from side, lying on back, on bed",
        "yaoi, 2boys, licking balls, sitting on bed, kneeling",
        "yaoi, 2boys, 69, reverse 69, rimming, fellatio, on bed",
        "yaoi, 2boys, lotus position, anal, kissing, sitting, on bed",
        "yaoi, 2boys, anal, leg on shoulder, lying on side, on bed",
        "yaoi, 2boys, staircase, anal, sex from behind, standing",
        "yaoi, 2boys, washing machine, anal, standing sex",
        "yaoi, 2boys, doorway, handjob, kissing neck, standing",
        "yaoi, 2boys, bondage, tied wrists, anal, missionary, on bed",
        "yaoi, 2boys, bondage, tied wrists, anal, doggy style, on bed",
        "yaoi, 2boys, jockstrap, anal, doggy style, on bed",
        "yaoi, 2boys, leather harness, fellatio, standing, kneeling",
        "yaoi, 2boys, anal fingering, pillow under hips, lying on back, on bed",
        "yaoi, 2boys, anal, doggy style, spanking, on bed",
        "yaoi, 2boys, footjob, bare feet, lying on back, on bed",
        "yaoi, 2boys, anal, prone bone, pillow under hips, on bed",
        "yaoi, 2boys, anal, standing sex, sitting on bed edge",
        "yaoi, 2boys, anal, squatting cowgirl, riding, on bed",
        "yaoi, 2boys, anal, squatting reverse cowgirl, riding, on bed",
        "yaoi, 2boys, anal, on desk, standing sex",
        "yaoi, 2boys, piano bench, fellatio, kneeling",
        "yaoi, 2boys, blindfold, fellatio, lying on back, on bed",
        "yaoi, 2boys, frotting, lying on top, chest to chest, on bed",
        "yaoi, 2boys, anal, doggy style, hair pull, looking back, on bed",
        "yaoi, 2boys, deepthroat, standing, kneeling on bed",
        "yaoi, 2boys, teasing, rubbing asshole with penis, on bed",
        "yaoi, 2boys, anal, spooning, lying on side, on couch",
        "yaoi, 2boys, facesitting, rimming, handjob, on bed",
        "yaoi, 2boys, anal, missionary, ankles crossed, on bed",
        "yaoi, 2boys, fellatio, handjob, kneeling on floor, sitting on bed",
        "yaoi, 2boys, licking balls, inner thigh kiss, lying on back, on bed",
        "yaoi, 2boys, anal, prone bone, knees tucked, on bed",
        "yaoi, 2boys, 69, facesitting, fellatio, on bed",
        "yaoi, 2boys, clothed sex, pants down, fellatio, sitting on bed",
        "yaoi, 2boys, sitting on lap, kissing, on bed",
        "yaoi, 2boys, anal, v-shaped legs, missionary, on bed",
        "yaoi, 2boys, cum on butt, doggy style, pull out, on bed",
        "yaoi, 2boys, cum on tongue, mouth open, lying on back, on bed",
        "yaoi, 2boys, anal creampie, spread legs, lying on back, on bed",
        "yaoi, 2boys, tent, sleeping bag, anal, missionary",
        "yaoi, 2boys, beach, sunset, anal, missionary",
        "yaoi, 2boys, locker room, fellatio, leaning against lockers",
        "yaoi, 2boys, shower, rimming, kneeling, wet",
        "yaoi, 2boys, mutual masturbation, kissing, lying on side, on bed",
        "yaoi, 2boys, frotting, rubbing abs, lying on back, on bed",
        "yaoi, 2boys, fellatio, head on lap, sitting on bed",
        "yaoi, 2boys, anal, standing sex, against wall, legs wrapped around waist",
        "yaoi, 2boys, anal, lying on side, leg lift, on bed",
        "yaoi, 2boys, handjob, all fours, lying underneath, on bed",
        "yaoi, 2boys, anal fingering, handjob, lying on back, on bed",
        "yaoi, 2boys, mutual handjob, sitting, legs intertwined, on bed",
        "yaoi, 2boys, licking penis, lying on back, on bed",
        "yaoi, 2boys, massage, straddling back, lying on stomach, on bed",
        "yaoi, 2boys, fellatio, sitting on armchair, kneeling",
        "yaoi, 2boys, anal, legs on headboard, missionary, on bed",
        "yaoi, 2boys, fellatio, all fours, standing beside bed",
        "yaoi, 2boys, nipple sucking, handjob, lying on back, on bed",
        "yaoi, 2boys, mirror, mutual handjob, kissing, standing",
        "yaoi, 2boys, afterglow, flushed, sweat, lying on back, on bed",
        "yaoi, 2boys, afterglow, cuddling, sheet, lying on side, on bed",
        "yaoi, 2boys, afterglow, shower, kissing, wet",
        "yaoi, 2boys, double handjob, frotting, lying on back, on bed",
    ]),
    (SCENARIOS_THREESOME, [
        "threesome, FFM, vaginal, cunnilingus, facesitting, on bed",
        "threesome, MFM, spit roast, all fours, vaginal, fellatio, on bed",
        "threesome, FFM, cowgirl position, facesitting, on bed",
        "threesome, MFM, spit roast, all fours, vaginal, fellatio, on bed",
        "threesome, MFM, standing sex, kissing, sex from behind",
        "threesome, FFM, sitting sex, couch, kneeling",
        "threesome, double fellatio, kneeling, sitting on bed",
        "threesome, group sex, vaginal, oral sex, on bed",
        "threesome, FFM, double fellatio, licking balls, on bed",
        "threesome, FFM, cowgirl, kissing, on bed",
        "threesome, FFM, all fours, vaginal, cunnilingus, on bed",
        "threesome, FFM, fellatio, facesitting, on bed",
        "threesome, FFM, alternating, vaginal, lying on back, on bed",
        "threesome, FFM, handjob, kissing neck, on couch",
        "threesome, FFM, shower, double fellatio, wet",
        "threesome, FFM, missionary, breast sucking, on bed",
        "threesome, FFM, reverse cowgirl, cunnilingus, on bed",
        "threesome, FFM, facesitting, doggy style, on bed",
        "threesome, FFM, kissing, sex from behind, lying on side, on bed",
        "threesome, FFM, double fellatio, standing, kneeling on bed",
        "threesome, FFM, fingering, voyeur, masturbation, on bed",
        "threesome, FFM, double titjob, paizuri, on bed",
        "threesome, MFM, double penetration, missionary, on bed",
        "threesome, MFM, double penetration, cowgirl, on bed",
        "threesome, MFM, reverse cowgirl, fellatio, on bed",
        "threesome, MFM, spit roast, all fours, vaginal, fellatio, on bed",
        "threesome, MFM, irrumatio, vaginal, head off bed, on bed",
        "threesome, MFM, double handjob, sitting on couch",
        "threesome, MFM, double fellatio, kneeling on floor",
        "threesome, MFM, cunnilingus, handjob, lying on back, on bed",
        "threesome, MFM, shower, kissing, sex from behind, wet",
        "threesome, MFM, cuckold, watching, doggy style, on bed",
        "threesome, MFM, double facial, kneeling, on bed",
        "threesome, MFM, lying on side, vaginal, fellatio, on bed",
        "threesome, MFM, sitting on lap, anal, standing",
        "threesome, MFM, anal, fingering, all fours, on bed",
        "threesome, MFM, fellatio, handjob, lying on back, on bed",
        "threesome, FFF, yuri, daisy chain, cunnilingus, on bed",
        "threesome, FFF, yuri, 69, triangle, cunnilingus, on bed",
        "threesome, FFF, yuri, fingering, kissing, sitting on bed",
        "threesome, FFF, yuri, kissing, fingering from behind, on bed",
        "threesome, FFF, yuri, bathtub, wet, breast grab",
        "threesome, FFF, yuri, cunnilingus, breast sucking, on couch",
        "threesome, FFF, yuri, facesitting, fingering, on bed",
        "threesome, FFF, yuri, cuddling, kissing, lying on side, on bed",
        "threesome, FFF, yuri, shower, wet, kissing",
        "threesome, FFF, yuri, strap-on, cunnilingus, on bed",
        "threesome, FFF, yuri, double-ended dildo, wand vibrator, on bed",
        "threesome, FFF, yuri, rimming, fingering, all fours, on rug",
        "threesome, FFF, yuri, double breast sucking, sitting, on bed",
        "threesome, FFF, yuri, mutual masturbation, holding hands, on bed",
        "threesome, FFF, yuri, dildo, cunnilingus, lying on back, on bed",
        "threesome, MMM, yaoi, spit roast, all fours, anal, fellatio, on bed",
        "threesome, MMM, yaoi, cowboy, fellatio, on bed",
        "threesome, MMM, yaoi, 69, triangle, fellatio, on bed",
        "threesome, MMM, yaoi, double fellatio, sitting on bed",
        "threesome, MMM, yaoi, missionary, anal, kissing, on bed",
        "threesome, MMM, yaoi, handjob, kissing, on couch",
        "threesome, MMM, yaoi, shower, fellatio, wet",
        "threesome, MMM, yaoi, anal, fellatio, lying on stomach, on bed",
        "threesome, MMM, yaoi, double facial, kneeling, on bed",
        "threesome, MMM, yaoi, alternating, anal, all fours, on bed",
        "threesome, MMM, yaoi, circle jerk, mutual handjob, kneeling, on bed",
        "threesome, MMM, yaoi, rimming, fellatio, lying on back, on bed",
        "threesome, MMM, yaoi, sauna, sweat, kissing, masturbation",
        "threesome, MMM, yaoi, sitting on lap, anal, standing",
        "threesome, MMM, yaoi, afterglow, cuddling, flushed, on bed",
        "threesome, group sex, kitchen counter, kissing",
        "threesome, group sex, hot tub, steam, kissing",
        "threesome, group sex, missionary, kissing, on rug",
        "threesome, group sex, bondage, silk sash, teasing, on bed",
        "threesome, group sex, voyeur, watching, cowgirl, on bed",
        "threesome, group sex, spooning, touching, on bed",
        "threesome, group sex, balcony, night, kissing neck",
        "threesome, group sex, oiled, massage table, lying on stomach",
        "threesome, group sex, tent, sleeping bag, cuddling",
        "threesome, group sex, inner thigh licking, lying on back, on bed",
        "threesome, group sex, standing, kissing, kneeling, on bed",
        "threesome, group sex, foot massage, lying on couch",
        "threesome, group sex, spanking, all fours, on bed",
        "threesome, group sex, lingerie, kissing, on bed",
        "threesome, group sex, swimming pool, wet, embracing",
        "threesome, group sex, blindfold, teasing, lying on back, on bed",
        "threesome, group sex, staircase, kissing",
        "threesome, group sex, lying on back, kneeling, on bed",
        "threesome, group sex, cross-legged, kissing, on bed",
        "threesome, group sex, lying on stomach, looking back, on bed",
        "threesome, group sex, kneeling, kissing cheeks, on bed",
        "threesome, group sex, lotus position, embracing, on bed",
        "threesome, group sex, spooning sandwich, lying on side, on bed",
        "threesome, group sex, sitting in circle, laughing, on bed",
        "threesome, group sex, holding hands, kissing, on bed",
        "threesome, group sex, standing, kissing, looking up, on bed",
        "threesome, group sex, afterglow, flushed, sweat, on bed",
        "threesome, group sex, afterglow, cuddling, head on chest, on bed",
        "threesome, group sex, afterglow, shower, washing, wet",
        "threesome, group sex, afterglow, white sheet, smiling, on bed",
        "threesome, group sex, afterglow, sleeping, kissing, on bed",
        "threesome, group sex, afterglow, morning sunlight, on bed",
        "threesome, group sex, sitting on bed, kneeling on floor, kissing",
    ]),
    (SCENARIOS_FOURSOME, [
        "group sex, foursome, two couples, sex, on bed",
        "group sex, foursome, oral sex, sex, on bed",
        "group sex, foursome, orgy, kneeling, on bed",
        "group sex, foursome, two couples, couch, floor, living room",
        "group sex, foursome, partner swap, orgy, on bed",
        "group sex, foursome, group oral, kissing, on bed",
        "group sex, foursome, two couples, missionary, on bed",
        "group sex, foursome, two couples, doggy style, on bed",
        "group sex, foursome, two couples, cowgirl, on bed",
        "group sex, foursome, two couples, reverse cowgirl, on bed",
        "group sex, foursome, two couples, cowgirl, 69, on bed",
        "group sex, foursome, two couples, doggy style, missionary, on bed",
        "group sex, foursome, two couples, spooning, on bed",
        "group sex, foursome, two couples, cowgirl, fingering, on couch",
        "group sex, foursome, two couples, shower, wet",
        "group sex, foursome, two couples, hot tub, steam",
        "group sex, foursome, two couples, 69, on rug",
        "group sex, foursome, daisy chain, oral, on bed",
        "group sex, foursome, 4girls, yuri, fingering, scissoring, on bed",
        "group sex, foursome, 4girls, yuri, cunnilingus, on bed",
        "group sex, foursome, 4girls, yuri, kissing, breast grab, on bed",
        "group sex, foursome, 4girls, yuri, bathtub, wet",
        "group sex, foursome, 4girls, yuri, strap-on, doggy style, on bed",
        "group sex, foursome, 4girls, yuri, double-ended dildo, on bed",
        "group sex, foursome, 4girls, yuri, facesitting, kissing, on bed",
        "group sex, foursome, 4boys, yaoi, doggy style, anal, on bed",
        "group sex, foursome, 4boys, yaoi, anal, fellatio, on bed",
        "group sex, foursome, 4boys, yaoi, circle jerk, on bed",
        "group sex, foursome, 4boys, yaoi, 69, on bed",
        "group sex, foursome, 4boys, yaoi, shower, fellatio, wet",
        "group sex, foursome, 4boys, yaoi, sauna, sweat, kissing",
        "group sex, foursome, MMMF, all fours, vaginal, fellatio, on bed",
        "group sex, foursome, MMMF, double penetration, fellatio, on bed",
        "group sex, foursome, MMMF, triple fellatio, kneeling",
        "group sex, foursome, MMMF, bukkake, kneeling, on bed",
        "group sex, foursome, MMMF, double handjob, kissing, on couch",
        "group sex, foursome, FFFM, cowgirl, facesitting, on bed",
        "group sex, foursome, FFFM, triple fellatio, sitting on bed",
        "group sex, foursome, FFFM, group facial, kneeling",
        "group sex, foursome, FFFM, sitting on lap, on couch",
        "group sex, foursome, FFFM, hot tub, steam",
        "group sex, foursome, two couples, kitchen counter, floor",
        "group sex, foursome, two couples, staircase, kissing",
        "group sex, foursome, two couples, balcony, night, kissing",
        "group sex, foursome, two couples, beach, sunset",
        "group sex, foursome, tent, sleeping bag, cuddling",
        "group sex, foursome, oiled, massage table, floor",
        "group sex, foursome, two couples, swimming pool, wet",
        "group sex, foursome, bondage, silk sash, teasing, on bed",
        "group sex, foursome, voyeur, watching, threesome, on bed",
        "group sex, foursome, spooning, touching, on bed",
        "group sex, foursome, lingerie, kissing, on bed",
        "group sex, foursome, blindfold, teasing, on bed",
        "group sex, foursome, partner swap, kissing, on bed",
        "group sex, foursome, lying on stomach, looking back, on bed",
        "group sex, foursome, standing, kissing, on bed",
        "group sex, foursome, cross-legged, kissing, on bed",
        "group sex, foursome, kneeling, row, on bed",
        "group sex, foursome, two couples, lotus position, on bed",
        "group sex, foursome, group oral, inner thigh licking, on bed",
        "group sex, foursome, kissing, touching, on couch",
        "group sex, foursome, two couples, cowgirl, on bed",
        "group sex, foursome, two couples, doggy style, on bed",
        "group sex, foursome, massage, lying on stomach, on bed",
        "group sex, foursome, kissing, thigh rubbing, on bed",
        "group sex, foursome, star shape, overhead, on bed",
        "group sex, foursome, sitting on bed, kneeling on floor",
        "group sex, foursome, two couples, missionary, holding hands, on bed",
        "group sex, foursome, kneeling, standing, kissing, on bed",
        "group sex, foursome, wand vibrator, circle, on bed",
        "group sex, foursome, dildo, kissing, on bed",
        "group sex, foursome, collar, leash, kissing, on bed",
        "group sex, foursome, two couples, mirror, standing",
        "group sex, foursome, spooning chain, lying on side, on bed",
        "group sex, foursome, two couples, oral sex, on bed",
        "group sex, foursome, sitting on lap, kissing, on bed",
        "group sex, foursome, cross-legged, holding hands, on bed",
        "group sex, foursome, two couples, opposite ends, on bed",
        "group sex, foursome, fingering, kissing, on bed",
        "group sex, foursome, doorway, kissing, on bed",
        "group sex, foursome, sheer sheet, tangled, on bed",
        "group sex, foursome, afterglow, flushed, sweat, on bed",
        "group sex, foursome, afterglow, lying on back, on bed",
        "group sex, foursome, afterglow, shower, wet",
        "group sex, foursome, afterglow, white sheet, smiling, on bed",
        "group sex, foursome, afterglow, sleeping, morning sunlight, on bed",
        "group sex, foursome, afterglow, head on chest, cuddling, on bed",
        "group sex, foursome, afterglow, pillows, laughing, on bed",
        "group sex, foursome, afterglow, foreground, background, on bed",
        "group sex, foursome, afterglow, group kiss, kneeling, on bed",
        "group sex, foursome, afterglow, sitting on bed, embracing",
        "group sex, foursome, afterglow, head on lap, on bed",
        "group sex, foursome, afterglow, lying on side, two pairs, on bed",
        "group sex, foursome, afterglow, robes, standing, kissing",
        "group sex, foursome, afterglow, on rug, leaning against bed",
        "group sex, foursome, afterglow, blanket, smiling, on bed",
        "group sex, foursome, afterglow, candlelight, tangled, on bed",
        "group sex, foursome, afterglow, window, sunlight, standing",
        "group sex, foursome, afterglow, resting, on bed",
        "group sex, foursome, afterglow, holding hands, lying on back, on bed",
    ]),
)

SCENARIOS_PONY = {}
for _sc_flux_list, _sc_pony_list in _SCENARIOS_PONY_MAP_PARTS:
    _sc_items = [x for x in _sc_flux_list if x not in ("Random", "None")]
    for _fx, _pn in zip(_sc_items, _sc_pony_list):
        SCENARIOS_PONY[_fx] = _pn

# Consistent (None, Random, ...) headers while preserving logical theme grouping
SCENARIOS_SOLO = _order_dropdown(SCENARIOS_SOLO, sort_alpha=False)
SCENARIOS_SOLO_TOYS = _order_dropdown(SCENARIOS_SOLO_TOYS, sort_alpha=False)
SCENARIOS_STRAIGHT = _order_dropdown(SCENARIOS_STRAIGHT, sort_alpha=False)
SCENARIOS_LESBIAN = _order_dropdown(SCENARIOS_LESBIAN, sort_alpha=False)
SCENARIOS_LESBIAN_TOYS = _order_dropdown(SCENARIOS_LESBIAN_TOYS, sort_alpha=False)
SCENARIOS_GAY = _order_dropdown(SCENARIOS_GAY, sort_alpha=False)
SCENARIOS_THREESOME = _order_dropdown(SCENARIOS_THREESOME, sort_alpha=False)
SCENARIOS_FOURSOME = _order_dropdown(SCENARIOS_FOURSOME, sort_alpha=False)




# --- MULTI-SUBJECT COMBINING HELPERS ---

_NUM_WORDS = {2: "two", 3: "three", 4: "four"}
_ORDINAL_LABELS = ["the first", "the second", "the third", "the fourth"]
_PLURALS = {
    "woman": "women", "man": "men", "person": "people",
    "futanari woman": "futanari women",
}
_FLUX_SUBJECT_RE = re.compile(
    r"^\s*(?:an?|the)\s+(?P<pre>[^,]*?)\b(?P<noun>futanari woman|woman|man|person)\b(?P<rest>.*)$",
    re.IGNORECASE | re.DOTALL,
)
# Acts phrased as "they are <act>" when the first/second word is an -ing verb
# ("teasing", "french kissing", "making out"); the rest become
# "they are engaged in <act>". Full-sentence detailed acts are used as-is.
_ACT_NOT_VERB = {"fucking machine"}


def _act_is_verb(act):
    low = act.lower()
    if low in _ACT_NOT_VERB:
        return False
    words = low.split()
    return any(w.endswith("ing") for w in words[:2])


# Positions that read naturally as "in the <x> position".
_POSITION_NAMES = {
    "missionary", "doggy style", "cowgirl", "reverse cowgirl", "mating press",
    "spooning", "piledriver", "amazon position", "lotus position", "prone bone",
    "standing doggy", "full nelson", "bridge position", "side-by-side position",
    "pov cowgirl", "pov doggy", "legs up missionary",
}


def _parse_flux_subject(text):
    """Split a flux subject string into (noun, description_without_noun, description_with_noun)."""
    t = str(text).strip().rstrip(".").strip()
    m = _FLUX_SUBJECT_RE.match(t)
    if m:
        noun = m.group("noun").lower()
        pre = m.group("pre").strip()
        rest = m.group("rest").strip()
        no_noun = " ".join(x for x in (pre, rest) if x)
        with_noun = t[0].lower() + t[1:] if t else t
        # "a 25-year-old woman with ..." -> "a 25-year-old woman with ..."
        return noun, no_noun, with_noun
    # Pony-style tag subject wired into a flux master
    low = t.lower()
    for tag, noun in (("1girl", "woman"), ("1boy", "man")):
        if low.startswith(tag):
            rest = t[len(tag):].lstrip(" ,")
            return noun, rest, f"a {noun}, {rest}" if rest else f"a {noun}"
    fallback = (t[0].lower() + t[1:]) if t else t
    return "person", fallback, fallback


def _group_phrase(nouns):
    """['woman','woman','man'] -> 'two women and a man'"""
    order, counts = [], {}
    for n in nouns:
        if n not in counts:
            order.append(n)
            counts[n] = 0
        counts[n] += 1
    parts = []
    for n in order:
        c = counts[n]
        if c == 1:
            parts.append(("an " if n[0] in "aeiou" else "a ") + n)
        else:
            parts.append(f"{_NUM_WORDS.get(c, str(c))} {_PLURALS.get(n, n + 's')}")
    if len(parts) == 1:
        return parts[0]
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def _act_phrase(act):
    if act in DETAILED_SEX_ACT_NAMES:
        return act
    if _act_is_verb(act):
        return f"they are {act}"
    return f"they are engaged in {act}"


def _interaction_phrase(acts, pos):
    """Build 'they are engaged in <act> in the <pos> position' (or '' if neither).
    `acts` may be a single act string or a list of acts (one per category dropdown)."""
    if isinstance(acts, str):
        acts = [acts]
    acts = [a.strip() for a in (acts or []) if a and a.strip()]
    pos = (pos or "").strip()
    if not acts and not pos:
        return ""
    pos_phrase = ""
    if pos:
        pos_phrase = f"in the {pos} position" if pos.lower() in _POSITION_NAMES else pos
    detailed_pos = pos in DETAILED_SEX_POSITION_NAMES
    if detailed_pos and not acts:
        return pos  # already a full description of how the subjects are arranged
    if acts:
        phrase = "; ".join(_act_phrase(a) for a in acts)
        last = acts[-1]
        if pos_phrase:
            if detailed_pos:
                phrase += f"; {pos_phrase}"
            elif pos_phrase.startswith("in ") and last not in DETAILED_SEX_ACT_NAMES:
                phrase += f" {pos_phrase}"
            else:
                phrase += f", {pos_phrase}"
        return phrase
    return f"they are {pos_phrase}" if pos_phrase.startswith("in ") else f"they are posed {pos_phrase}"


def _combine_flux_subjects(subjects, acts, pos, use_break=False):
    """Merge several flux subject strings into one sentence, e.g.
    'two women, one 25-year-old ... ; the second 30-year-old ... ; they are engaged in ...'"""
    parsed = [_parse_flux_subject(s) for s in subjects]
    nouns = [p[0] for p in parsed]
    mixed = len(set(nouns)) > 1
    def _lc_lead(s):
        s = (s or "").strip()
        if not s:
            return s
        # "A 30-year-old woman..." -> "a 30-year-old woman..."
        return s[0].lower() + s[1:] if s[0].isupper() else s
    pieces = []
    for i, (_, no_noun, with_noun) in enumerate(parsed):
        label = _ORDINAL_LABELS[i] if i < len(_ORDINAL_LABELS) else f"number {i + 1}"
        if mixed:
            pieces.append(f"{label} is {_lc_lead(with_noun)}")
        else:
            pieces.append(f"{label} {_lc_lead(no_noun)}")
    sep = " BREAK " if use_break else "; "
    text = _group_phrase(nouns) + ", " + sep.join(pieces)
    inter = _interaction_phrase(acts, pos)
    if inter:
        text += "; " + inter
    return text


def _pony_group_counts(subjects):
    """Strip per-subject 1girl/1boy tags and return (count_tag, cleaned_subjects).
    e.g. two '1girl' subjects -> ('2girls', [...])"""
    girls = boys = 0
    cleaned = []
    for s in subjects:
        tokens = [t.strip() for t in str(s).split(",")]
        if tokens and tokens[0].lower() == "1girl":
            girls += 1
            tokens = tokens[1:]
        elif tokens and tokens[0].lower() == "1boy":
            boys += 1
            tokens = tokens[1:]
        cleaned.append(", ".join(t for t in tokens if t))
    parts = []
    if girls:
        parts.append("1girl" if girls == 1 else f"{girls}girls")
    if boys:
        parts.append("1boy" if boys == 1 else f"{boys}boys")
    return ", ".join(parts), cleaned



# Scenarios that require genital/anal access → force no obstructive bottoms
_BOTTOM_ACCESS_KEYWORDS = (
    "finger", "fingering", "vulva", "clitoris", "clit", "pussy", "vagina", "anus", "anal",
    "penis inserted", "inserted into", "penetration", "penetrat", "dildo", "vibrator",
    "butt plug", "buttplug", "anal beads", "strap-on", "sybian", "sex machine", "thrusting machine",
    "dragon dildo", "wand vibrator",
    "oral sex", "mouth against", "mouth on her vulva", "mouth around his", "sixty-nine",
    "scissoring", "tribbing", "intercrural", "hand between her thighs", "hand between his",
    "rubbing her clitoris", "between her legs", "between his legs",
    "peeing", "pee", "urine",
)

_BOTTOM_GARMENT_RE = re.compile(
    r"\b("
    r"jeans|pants|trousers|leggings|tights|pantyhose|stockings|thighhighs|thigh-highs|"
    r"shorts|hot pants|booty shorts|skirt|miniskirt|micro skirt|dress|gown|"
    r"panties|underwear|briefs|thong|g-string|knickers|boy shorts|"
    r"yoga pants|sweatpants|joggers|culottes|capris|chaps|"
    r"bodysuit|catsuit|leotard|unitard|onesie|overalls|romper"
    r")\b",
    re.IGNORECASE,
)

_CLOTHED_SCENARIO_KEYWORDS = (
    "skirt pulled up", "skirt pushed up", "skirt bunched", "underneath the skirt",
    "panties pulled", "wedged deep into her cleft", "underwear pulled aside",
    "inside her underwear", "jeans unbuttoned", "pants open", "pants unzipped",
    "mostly dressed", "keeps her top on",
)

_SCENARIO_SELF_CONTAINED_ROOMS = (
    "shower stall", "bathtub", "bathroom sink", "bath mat", "kitchen counter",
    "car driver's seat", "parked car", "office chair", "washing machine",
    "living room", "cracked-open door",
)

_SCENARIO_BED_KEYWORDS = ("on a bed", "edge of a bed", "mattress", "headboard", "bedroom mirror")
_SCENARIO_INDOOR_EQUIPMENT = (
    "armchair", "sofa", "couch", "padded leather bench", "wooden table",
    "wooden chair", "sybian", "sex machine", "thrusting machine", "on a rug",
    "full-length mirror", "in a room", "against a wall",
)

_BED_COMPATIBLE_LOCS = ("bedroom", "hotel", "motel")
_INDOOR_COMPATIBLE_LOCS = ("living room", "apartment", "loft", "penthouse", "lounge", "suite", "indoor", "studio", "room")
_INDOOR_CLASH_LOCS = (
    "outdoor", "outdoors", "wooded", "garden", "rooftop", "pool", "beach",
    "street", "urban", "alley", "forest", "park", "elevator", "locker",
    "industrial", "bathroom", "shower", "kitchen", "car", "office",
    "balcony", "patio", "bedroom", "headboard", "bed", "dining table",
)


def _scenario_keeps_clothes(scenarios):
    for sc in scenarios or []:
        low = sc.lower()
        if any(k in low for k in _CLOTHED_SCENARIO_KEYWORDS):
            return True
    return False


def _scenario_conflicts_with_location(scenarios, loc_text):
    """Return True when a scenario's built-in room/furniture clashes with a random location."""
    if not scenarios or not loc_text:
        return False
    sc_blob = " ".join(scenarios).lower()
    loc_low = str(loc_text).lower()
    if any(k in sc_blob for k in _SCENARIO_SELF_CONTAINED_ROOMS):
        return True
    if any(k in sc_blob for k in _SCENARIO_BED_KEYWORDS):
        is_bed_room = any(k in loc_low for k in _BED_COMPATIBLE_LOCS)
        has_bad = any(k in loc_low for k in ("bathroom", "shower", "pool", "balcony", "rooftop", "outdoor", "lobby"))
        return not (is_bed_room and not has_bad)
    if any(k in sc_blob for k in _SCENARIO_INDOOR_EQUIPMENT):
        is_indoor = any(k in loc_low for k in _INDOOR_COMPATIBLE_LOCS)
        has_clash = any(k in loc_low for k in _INDOOR_CLASH_LOCS)
        return not (is_indoor and not has_clash)
    return False


def _scenario_needs_bottom_access(scenarios):
    if _scenario_keeps_clothes(scenarios):
        return False
    for sc in scenarios or []:
        low = sc.lower()
        if any(k in low for k in _BOTTOM_ACCESS_KEYWORDS):
            return True
    return False


def _strip_bottom_garments_from_text(text):
    """Remove bottom-garment phrases from a subject description without gutting identity."""
    if not text:
        return text
    t = str(text)

    # Color/material adjectives that may precede a garment
    adj = (
        r"(?:(?:light|dark|pale|bright|deep|hot|neon|matte|shiny|sheer|transparent|"
        r"opaque|wet|dry|tight|loose|ripped|torn|mini|micro|high[- ]waisted|"
        r"low[- ]rise|skinny|baggy|pleated|lace|silk|satin|cotton|leather|latex|"
        r"denim|wool|knit|black|white|red|blue|green|pink|purple|yellow|orange|"
        r"brown|grey|gray|beige|gold|silver|nude|matching|striped|floral|plaid)\s+)*"
    )
    garment = (
        r"(?:jeans|pants|trousers|leggings|tights|pantyhose|stockings|thighhighs|thigh-highs|"
        r"shorts|hot\s+pants|booty\s+shorts|skirt|miniskirt|micro\s+skirt|dress|gown|"
        r"panties|underwear|briefs|thong|g-string|knickers|boy\s+shorts|"
        r"yoga\s+pants|sweatpants|joggers|culottes|capris|chaps|"
        r"bodysuit|catsuit|leotard|unitard|onesie|overalls|romper)"
    )
    # Remove adj+garment sequences
    t = re.sub(rf"\b{adj}{garment}\b", " ", t, flags=re.I)
    # Remove "matching" left dangling
    t = re.sub(r"\bmatching\b", " ", t, flags=re.I)
    # Clean "wearing" / "in" empties
    t = re.sub(r"\bwearing\s+(?=,|[.]|$)", "", t, flags=re.I)
    t = re.sub(r"\bin\s+(?=,|[.]|$)", "", t, flags=re.I)
    # Tidy conjunctions and whitespace
    t = re.sub(r"\b(and|with|plus)\s+(and|with|plus)\b", r"\1", t, flags=re.I)
    t = re.sub(r"\s+and\s*,", ",", t, flags=re.I)
    t = re.sub(r",\s*and\b", ",", t, flags=re.I)
    # Tidy conjunctions and whitespace
    for _ in range(3):
        t = re.sub(r"\b(and|with|plus)\s+(and|with|plus)\b", r"\1", t, flags=re.I)
        t = re.sub(r"\bwearing\s+(a|an)\s+(and|,)\s*", "wearing ", t, flags=re.I)
        t = re.sub(r"\bwearing\s+and\b", "wearing", t, flags=re.I)
        t = re.sub(r"\band\s*,", ",", t, flags=re.I)
        t = re.sub(r",\s*and\b", ",", t, flags=re.I)
        t = re.sub(r"\s+and\s*$", "", t, flags=re.I)
        t = re.sub(r",\s*and\s*$", "", t, flags=re.I)
        t = re.sub(r"\bwearing\s*$", "", t, flags=re.I)
        t = re.sub(r"\bwearing\s*\.", ".", t, flags=re.I)
        t = re.sub(r",\s*,+", ",", t)
        t = re.sub(r"\s{2,}", " ", t)
        t = re.sub(r"\s+,", ",", t)
        t = t.strip(" ,.")
        if t and not t.endswith("."):
            pass
    return t.strip(" ,")





def _bottom_access_clause(style="flux"):
    if style == "pony":
        return "bottomless, no pants, no panties"
    return "bottomless, lower body undressed for clear access between the legs"




# --- Reference image helpers (subject slots + auto toy from /images/<word>/) ---
_TOY_TRIGGER_FOLDERS = {
    "dildo": "dildo",
    "double-ended dildo": "double_ended_dildo",
    "double ended dildo": "double_ended_dildo",
    "dragon dildo": "dragon_dildo",
    "dragon_dildo": "dragon_dildo",
    "vibrator": "vibrator",
    "wand vibrator": "vibrator",
    "butt plug": "buttplug",
    "buttplug": "buttplug",
    "butt-plug": "buttplug",
    "anal beads": "anal_beads",
    "strap-on": "strapon",
    "strap on": "strapon",
    "sybian": "sybian",
    "sex machine": "sex_machine",
    "thrusting machine": "sex_machine",
    "fucking machine": "sex_machine",
}

# Concise per-toy orientation hints so Flux knows how each reference image is oriented
_TOY_PART_HINTS = {
    "dildo": "insertable end at top, base at bottom",
    "dragon dildo": "sculpted insertable end at top, wide flared base at bottom",
    "dragon_dildo": "sculpted insertable end at top, wide flared base at bottom",
    "vibrator": "vibrating head at top, handle at bottom",
    "wand vibrator": "rounded vibrating head at top, handle at bottom",
    "butt plug": "narrow insertable end at top, wide flared base at bottom",
    "buttplug": "narrow insertable end at top, wide flared base at bottom",
    "butt-plug": "narrow insertable end at top, wide flared base at bottom",
    "double-ended dildo": "insertable ends on both sides of the shared shaft",
    "double ended dildo": "insertable ends on both sides of the shared shaft",
    "anal beads": "beaded chain at top, pull ring at bottom",
    "strap-on": "harness worn around hips with attachment pointing forward",
    "strap on": "harness worn around hips with attachment pointing forward",
    "sybian": "vibrating saddle pad on top, boxy machine base underneath",
    "sex machine": "motorized base with piston arm and attachment extending forward",
    "thrusting machine": "motorized base with piston arm and attachment extending forward",
    "fucking machine": "motorized base with piston arm and attachment extending forward",
}

def _node_dir():
    return os.path.dirname(os.path.abspath(__file__))


def _list_image_files(folder):
    """List image files in folder (non-recursive). Supports common extensions incl. uppercase."""
    if not folder or not os.path.isdir(folder):
        return []
    exts = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
    files = []
    try:
        names = os.listdir(folder)
    except OSError as e:
        print(f"[RealisticPrompt] cannot list folder {folder}: {e}")
        return []
    for name in names:
        p = os.path.join(folder, name)
        if os.path.isfile(p) and os.path.splitext(name)[1].lower() in exts:
            files.append(p)
    return sorted(files)


def _resolve_images_dir(object_name, create=False):
    """Find images/<object_name> that actually contains image files.

    Search order (first folder WITH images wins):
      1) <this node dir>/images/<object>
      2) <parent of node dir>/images/<object>  (custom_nodes package root)
      3) <cwd>/images/<object>                 (ComfyUI root when launched normally)
      4) ./images/<object>
      5) /images/<object>

    Only creates an empty folder when create=True and none of the candidates exist.
    Never prefers an empty folder over one that has files.
    """
    node = _node_dir()
    cwd = os.getcwd()
    candidates = [
        os.path.normpath(os.path.join(node, "images", object_name)),
        os.path.normpath(os.path.join(node, "..", "images", object_name)),
        os.path.normpath(os.path.join(node, "..", "..", "images", object_name)),
        os.path.normpath(os.path.join(cwd, "images", object_name)),
        os.path.normpath(os.path.join("images", object_name)),
        os.path.normpath(os.path.join("/images", object_name)),
    ]
    # de-dupe while preserving order
    seen = set()
    uniq = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    candidates = uniq

    with_files = []
    existing_empty = []
    for c in candidates:
        if os.path.isdir(c):
            files = _list_image_files(c)
            if files:
                with_files.append((c, len(files)))
            else:
                existing_empty.append(c)

    if with_files:
        chosen, n = with_files[0]
        print(f"[RealisticPrompt] using images/{object_name} -> {chosen} ({n} file(s))")
        return chosen

    if create:
        # Prefer creating next to the node; fall back to cwd
        for target in (candidates[0], os.path.normpath(os.path.join(cwd, "images", object_name))):
            try:
                os.makedirs(target, exist_ok=True)
                print(f"[RealisticPrompt] created empty image folder (add files here): {target}")
                return target
            except Exception as e:
                print(f"[RealisticPrompt] could not create {target}: {e}")

    if existing_empty:
        print(f"[RealisticPrompt] images/{object_name} exists but has no images: {existing_empty[0]}")
        return existing_empty[0]

    print(f"[RealisticPrompt] images/{object_name} not found. Searched: {candidates}")
    return candidates[0]


def _resolve_body_category(choice, seed):
    """Resolve subject_N_random dropdown to a concrete body category or None.

    Returns one of: None, 'thin', 'fit', 'chubby', 'obese'.
    """
    if choice is None:
        return None
    s = str(choice).strip().lower()
    if s in ("", "none", "null", "false", "0", "undefined"):
        return None
    if s == "random":
        opts = ["thin", "fit", "chubby", "obese"]
        return get_smart_random(["Random"] + opts, seed) or "fit"
    if s in BODY_CATEGORY_MAP:
        return s
    # Legacy boolean True from old workflows
    if s in ("true", "1", "yes"):
        opts = ["thin", "fit", "chubby", "obese"]
        return get_smart_random(["Random"] + opts, seed) or "fit"
    return None


def _apply_body_category_to_subject(subject_text, category):
    """Force body_type + breast_size matching the random-folder category.

    Rewrites the subject into natural Flux prose, e.g.
    "A 30-year-old woman with a chubby body and large breasts, ..."
    rather than prepending raw tags.
    """
    if not category or category not in BODY_CATEGORY_MAP:
        return subject_text or ""
    body, bsize = BODY_CATEGORY_MAP[category]
    text = subject_text or ""

    # Strip old body-type phrases
    body_patterns = [
        r"\b(?:slim|skinny|thin|athletic|fit|toned|muscular|curvy|voluptuous|hourglass|"
        r"petite|plus[\s-]?size|overweight|obese|chubby|plump|thicc|soft thick|"
        r"petite curvy|curvy thick|slim thick|medium build|average build|"
        r"dad bod|bodybuilder|bear|stocky|lean)\s*(?:body|figure|build)?\b",
        r"\b(?:slim body|athletic body|fit body|curvy body|voluptuous body|"
        r"hourglass figure|obese body|chubby body|plump body|plus size body|"
        r"overweight body|petite body)\b",
    ]
    for pat in body_patterns:
        text = re.sub(pat, " ", text, flags=re.IGNORECASE)

    # Strip old breast-size phrases
    breast_patterns = [
        r"\b(?:flat chest|tiny breasts?|petite breasts?|small breasts?|medium breasts?|"
        r"large breasts?|big breasts?|huge breasts?|massive breasts?|enormous breasts?|"
        r"gigantic breasts?|colossal breasts?|hyper breasts?|hyper gigantic breasts?|"
        r"impossibly large breasts?|extreme hyper breasts?)\b",
        r"\bbreasts?\s+(?:larger than her head|twice as large as her head|"
        r"so large they rest on her thighs when standing)\b",
        r"\bwith\s+(?:flat chest|tiny|petite|small|medium|large|big|huge|massive|"
        r"enormous|gigantic|colossal|hyper(?:\s+gigantic)?|impossibly large|extreme hyper)\s+breasts?\b",
    ]
    for pat in breast_patterns:
        text = re.sub(pat, " ", text, flags=re.IGNORECASE)

    # Clean broken grammar left by stripping (orphaned articles / with)
    text = re.sub(r"\bwith\s*,", ",", text, flags=re.IGNORECASE)
    text = re.sub(r"\bwith\s+with\b", "with", text, flags=re.IGNORECASE)
    text = re.sub(r"\ba\s+with\b", "with", text, flags=re.IGNORECASE)
    text = re.sub(r"\ban\s+with\b", "with", text, flags=re.IGNORECASE)
    text = re.sub(r"\bwith\s+(?:an?|the)\s*,", ",", text, flags=re.IGNORECASE)
    text = re.sub(r",\s*(?:an?|the)\s*,", ",", text, flags=re.IGNORECASE)
    text = re.sub(r"\b(?:an?|the)\s*,", ",", text, flags=re.IGNORECASE)
    text = re.sub(r",\s*,+", ", ", text)
    text = re.sub(r"\s{2,}", " ", text).strip(" ,.")

    body_art = ("an " if body[0].lower() in "aeiou" else "a ") + body
    inject = f"with {body_art} and {bsize}"

    if not text:
        return f"a woman {inject}"

    # Prefer: "... woman with a chubby body and large breasts, ..."
    # Replace an existing leading "with ..." or insert after the noun phrase.
    low = text.lower()
    m = re.match(
        r"^(a\s+\d+-year-old\s+(?:\w+\s+)?(?:woman|man|person|futanari woman)"
        r"|an?\s+(?:woman|man|person|futanari woman)"
        r"|a\s+(?:MILF|mature)\s+(?:\w+\s+)?(?:woman|man|person))"
        r"\b",
        text, flags=re.IGNORECASE,
    )
    if m:
        head = text[:m.end()]
        rest = text[m.end():].lstrip(" ,")
        # Drop a leftover leading "with ..." fragment
        rest = re.sub(r"^with\s+", "", rest, count=1, flags=re.IGNORECASE).lstrip(" ,")
        out = f"{head} {inject}"
        if rest:
            out += f", {rest}"
        out = re.sub(r"\s{2,}", " ", out).strip(" ,")
        if out and out[0].islower():
            out = out[0].upper() + out[1:]
        return out

    # Fallback: put inject after first comma-separated chunk
    if "," in text:
        head, rest = text.split(",", 1)
        return f"{head.strip()} {inject},{rest}"
    return f"{text} {inject}"


def _pick_random_image(folder, seed):
    files = _list_image_files(folder)
    if not files:
        print(f"[RealisticPrompt] no images in folder: {folder}")
        return None
    rng = random.Random(seed)
    chosen = rng.choice(files)
    print(f"[RealisticPrompt] picked ref image: {chosen}")
    return chosen


def _load_image_tensor(path):
    """Load image to ComfyUI IMAGE tensor (1,H,W,3) float 0..1. Returns None on failure."""
    if not path or not os.path.isfile(path):
        print(f"[RealisticPrompt] ref image path missing: {path}")
        return None
    try:
        import torch
        from PIL import Image
        import numpy as np
        img = Image.open(path)
        # Handle palette / alpha
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGBA")
            background = Image.new("RGB", img.size, (0, 0, 0))
            background.paste(img, mask=img.split()[-1] if img.mode == "RGBA" else None)
            img = background
        else:
            img = img.convert("RGB")
        arr = np.array(img).astype(np.float32) / 255.0
        if arr.ndim != 3 or arr.shape[2] != 3:
            print(f"[RealisticPrompt] unexpected image shape {arr.shape} for {path}")
            return None
        # ComfyUI IMAGE: batch, height, width, channels
        tensor = torch.from_numpy(arr)[None,]
        print(f"[RealisticPrompt] loaded ref image {path} shape={tuple(tensor.shape)}")
        return tensor
    except Exception as e:
        print(f"[RealisticPrompt] failed to load ref image {path}: {e}")
        return None


def _blank_image_tensor():
    try:
        import torch
        return torch.zeros((1, 64, 64, 3), dtype=torch.float32)
    except Exception:
        return None


def _gender_word_from_subject(text):
    low = (text or "").lower()
    if any(w in low for w in ("1boy", " man", " a man", "male")) and "woman" not in low:
        return "man"
    if "futanari" in low:
        return "woman"
    return "woman"


def _detect_toy_triggers(text):
    """Return deduplicated trigger keys found. Longer phrases win, and composite toys
    (strap-on, sex machine, sybian) do not also emit redundant standalone dildo/vibrator triggers."""
    low = (text or "").lower()
    found = []
    seen_folders = set()
    # sort by phrase length descending
    words = sorted(_TOY_TRIGGER_FOLDERS.keys(), key=lambda w: len(w), reverse=True)
    matched_spans = []
    for word in words:
        for m in re.finditer(rf"\b{re.escape(word)}\b", low):
            span = m.span()
            # skip if overlaps an already matched longer phrase
            if any(not (span[1] <= s[0] or span[0] >= s[1]) for s in matched_spans):
                continue
            folder = _TOY_TRIGGER_FOLDERS.get(word, word.replace(" ", "_"))
            if folder not in seen_folders:
                found.append(word)
                seen_folders.add(folder)
            matched_spans.append(span)
    # Suppress redundant sub-part triggers when a composite device is already present
    if "strapon" in seen_folders or "sex_machine" in seen_folders:
        found = [w for w in found if _TOY_TRIGGER_FOLDERS.get(w) != "dildo"]
    if "sybian" in seen_folders:
        found = [w for w in found if _TOY_TRIGGER_FOLDERS.get(w) != "vibrator"]
    return found


def _build_subject_ref_lines(subjects, use_flags, keep_face_hair):
    """use_flags: list of bool for slots 1..n matching subjects."""
    lines = []
    for i, subj in enumerate(subjects):
        if i >= len(use_flags) or not use_flags[i]:
            continue
        slot = i + 1
        gender = _gender_word_from_subject(subj)
        if keep_face_hair:
            lines.append(f"image {slot} is {gender} {slot}; keep face and hair identical.")
        else:
            lines.append(f"image {slot} is {gender} {slot}.")
    return lines



# --- PONY TAG COMPRESSION HELPERS ---

_PONY_PHRASE_MAPS = sorted(
    [
        *BREAST_SIZE_PONY.items(),
        *BREAST_SHAPE_PONY.items(),
        *BODY_TYPE_PONY.items(),
        *BUTT_FEATURE_PONY.items(),
        *SOLO_NSFW_PONY.items(),
        *CLOTHING_STATE_PONY.items(),
        *AROUSAL_PONY.items(),
        *SKIN_SHEEN_PONY.items(),
        *GENITAL_VISIBILITY_PONY.items(),
        *VIEWER_RELATION_PONY.items(),
        *TEASE_ACTION_PONY.items(),
    ],
    key=lambda kv: len(kv[0]),
    reverse=True,
)

_PONY_LOC_PATTERNS = (
    (r"\blove hotel\b", "love hotel"),
    (r"\bhotel\b", "hotel room"),
    (r"\bbedroom\b", "bedroom"),
    (r"\bdressing room\b", "dressing room"),
    (r"\bbathroom\b", "bathroom"),
    (r"\bshower\b", "shower"),
    (r"\bbathtub\b", "bathtub"),
    (r"\bkitchen\b", "kitchen"),
    (r"\bliving room\b", "living room"),
    (r"\bdining\b", "dining room"),
    (r"\boffice\b", "office"),
    (r"\blocker room\b", "locker room"),
    (r"\bwhite backdrop\b|\bseamless white\b|\bwhite background\b", "white background"),
    (r"\bplain backdrop\b|\bsimple background\b", "simple background"),
    (r"\bstudio\b", "photo studio"),
    (r"\belevator\b", "elevator"),
    (r"\bcar\b|\bback seat\b|\bdriver's seat\b", "car interior"),
    (r"\brooftop\b", "rooftop"),
    (r"\bpoolside\b|\bpool\b", "poolside"),
    (r"\bbeach\b", "beach"),
    (r"\bwooded\b|\bforest\b|\bwoods\b", "forest"),
    (r"\bgarden\b", "garden"),
    (r"\bpark\b", "park"),
    (r"\burban\b|\bcity\b|\bstreet\b", "city street"),
    (r"\bindustrial\b", "industrial"),
    (r"\bwindow\b", "window"),
    (r"\bmirror\b", "mirror"),
    (r"\bbed\b|\bmattress\b|\bheadboard\b", "bed"),
    (r"\bcouch\b|\bsofa\b", "couch"),
    (r"\bnight\b", "night"),
    (r"\bdaylight\b|\bsunlight\b", "daylight"),
    (r"\boutdoors?\b", "outdoors"),
    (r"\bindoors?\b", "indoors"),
)

_PONY_POSE_PATTERNS = (
    (r"\ball fours\b|\bhands and knees\b", "all fours"),
    (r"\bsquatt(?:ing|ed)\b|\bcrouching\b", "squatting"),
    (r"\bpeeing\b|\burinat", "peeing"),
    (r"\blying on (?:her |his |their )?stomach\b|\bface down\b|\bprone\b", "lying on stomach"),
    (r"\b(?:lying (?:flat )?)?on (?:her |his |their )?back\b|\bsupine\b", "lying on back"),
    (r"\blying on (?:her |his |their )?side\b", "lying on side"),
    (r"\blying\b", "lying"),
    (r"\bkneeling\b", "kneeling"),
    (r"\bsitting\b|\bseated\b", "sitting"),
    (r"\bstanding\b", "standing"),
    (r"\bbent (?:forward|over)\b", "bent over"),
    (r"\bleaning against\b|\bleaning on\b", "leaning"),
    (r"\bleaning back\b", "leaning back"),
    (r"\bleaning forward\b", "leaning forward"),
    (r"\bleaning\b", "leaning"),
    (r"\bbound\b|\btied\b", "bound"),
    (r"\bselfie\b", "selfie"),
    (r"\bmirror\b", "mirror"),
    (r"\brear view\b|\bfrom behind\b", "from behind"),
    (r"\blooking back\b|\bover (?:her |his |their )?shoulder\b", "looking back"),
    (r"\blooking at (?:the )?(?:viewer|camera)\b|\bfacing (?:the )?camera\b", "looking at viewer"),
    (r"\bspread(?:ing)? (?:her |his |their )?legs\b|\blegs spread\b|\bknees (?:open|spread|apart)\b|\bopen thighs\b", "spread legs"),
    (r"\bspread(?:ing)? (?:her )?pussy\b", "spread pussy"),
    (r"\bpresenting (?:her )?ass\b|\bspread(?:ing)? (?:her )?buttocks\b", "presenting, spread ass"),
    (r"\blegs (?:raised|up)\b|\bone leg raised\b", "legs up"),
    (r"\bknees bent\b|\bknees up\b", "knees up"),
    (r"\barched back\b|\bback arched\b", "arched back"),
    (r"\barms? (?:raised|above|extended upwards)\b|\bhand(?:s)? above\b", "arms up"),
    (r"\bhead tilted back\b|\bhead tilt\b", "head tilt"),
    (r"\bmouth (?:is )?open\b|\bopen mouth\b", "open mouth"),
    (r"\btongue\b", "tongue out"),
    (r"\bhand(?:s)? (?:on|over) (?:her |his |their )?chest\b", "hand on chest"),
    (r"\bhand(?:s)? on (?:her |his |their )?hip", "hand on hip"),
    (r"\bhand in hair\b", "hand in hair"),
    (r"\bon (?:a |the )?bed\b", "on bed"),
    (r"\bon (?:a |the )?(?:sofa|couch)\b", "on couch"),
    (r"\bon (?:a |the )?floor\b|\bfur rug\b|\btowel\b", "on floor"),
    (r"\bmasturbat", "masturbation"),
    (r"\bfingering\b", "fingering"),
    (r"\bdildo\b", "dildo"),
    (r"\bvibrator\b", "vibrator"),
    (r"\bbutt ?plug\b", "butt plug"),
    (r"\bholding (?:a )?phone\b|\bholding (?:the )?camera\b", "holding phone"),
    (r"\bholding\b", "holding object"),
    (r"\bposing\b", "posing"),
)

_PONY_CLOTHING_PATTERNS = (
    (r"\bcompletely naked\b|\bcompletely nude\b|\bnude\b", "nude"),
    (r"\bmicro bikini\b", "micro bikini"),
    (r"\bstring bikini\b|\bstrappy bikini\b", "string bikini"),
    (r"\bsling bikini\b", "sling bikini"),
    (r"\banimal print bikini\b", "animal print bikini"),
    (r"\blace bikini\b", "lace bikini"),
    (r"\bbikini\b", "bikini"),
    (r"\blingerie\b", "lingerie"),
    (r"\bbodysuit\b", "bodysuit"),
    (r"\bleotard\b", "leotard"),
    (r"\bcatsuit\b", "catsuit"),
    (r"\bcorset\b", "corset"),
    (r"\bbralette\b", "bralette"),
    (r"\bstrapless bra\b", "strapless bra"),
    (r"\bsports bra\b", "sports bra"),
    (r"\bbra\b", "bra"),
    (r"\bthong\b|\bg-string\b", "thong"),
    (r"\bpanties\b|\bunderwear\b|\bbriefs\b", "panties"),
    (r"\bswimsuit\b|\bone-piece\b", "one-piece swimsuit"),
    (r"\bmini ?dress\b|\bshort dress\b", "minidress"),
    (r"\bsundress\b", "sundress"),
    (r"\bdress\b", "dress"),
    (r"\bmini ?skirt\b", "miniskirt"),
    (r"\bpleated skirt\b", "pleated skirt"),
    (r"\bskirt\b", "skirt"),
    (r"\bshort shorts\b|\bbooty shorts\b|\bdenim shorts\b", "short shorts"),
    (r"\bshorts\b", "shorts"),
    (r"\bjeans\b", "jeans"),
    (r"\bleggings\b|\byoga pants\b", "leggings"),
    (r"\bpants\b|\btrousers\b", "pants"),
    (r"\bcrop top\b", "crop top"),
    (r"\btank top\b", "tank top"),
    (r"\btube top\b", "tube top"),
    (r"\bhalter\b", "halterneck"),
    (r"\bturtleneck\b", "turtleneck"),
    (r"\bhoodie\b", "hoodie"),
    (r"\bsweater\b|\bcardigan\b", "sweater"),
    (r"\bflannel\b", "plaid shirt"),
    (r"\bt-shirt\b|\btee\b", "t-shirt"),
    (r"\bblouse\b|\bshirt\b", "shirt"),
    (r"\bjacket\b|\bcoat\b|\bblazer\b", "jacket"),
    (r"\bpantyhose\b|\btights\b", "pantyhose"),
    (r"\bfishnet\b", "fishnets"),
    (r"\bthigh-?high stockings\b|\bthigh-?highs\b", "thighhighs"),
    (r"\bthigh-?high socks\b|\bknee-?high socks\b", "thighhighs"),
    (r"\bstockings\b", "stockings"),
    (r"\bgarter\b", "garter belt"),
    (r"\bhigh heels\b|\bheels\b", "high heels"),
    (r"\bthigh-?high boots\b", "thigh boots"),
    (r"\bboots\b", "boots"),
    (r"\bchoker\b", "choker"),
    (r"\bcollar\b", "collar"),
    (r"\bbunny ears\b", "rabbit ears"),
    (r"\bcat ears\b", "cat ears"),
    (r"\bheadband\b", "headband"),
    (r"\bsun hat\b|\bhat\b|\bcap\b|\bbeanie\b", "hat"),
    (r"\bsunglasses\b", "sunglasses"),
    (r"\bglasses\b", "glasses"),
    (r"\bnecklace\b|\bpendant\b", "necklace"),
    (r"\bbracelet\b", "bracelet"),
    (r"\bgloves\b", "gloves"),
    (r"\blace\b", "lace"),
    (r"\bsee-through\b|\bsheer\b|\btransparent\b", "see-through"),
    (r"\blatex\b", "latex"),
    (r"\bleather\b", "leather"),
    (r"\bcutout\b", "clothing cutout"),
    (r"\bform-fitting\b|\btight\b", "tight clothes"),
    (r"\btop\b", "top"),
)


def _pony_dedupe_tags(items):
    """Flatten comma-separated tag chunks and deduplicate in order, preserving BREAK tokens."""
    out = []
    seen = set()
    for item in items:
        if not item:
            continue
        s = str(item).strip()
        if s == "BREAK":
            out.append("BREAK")
            seen.clear()
            continue
        for part in s.split(","):
            t = re.sub(r"\s{2,}", " ", part).strip(" .,")
            if not t:
                continue
            key = t.lower()
            if key in seen:
                continue
            seen.add(key)
            out.append(t)
    # Rejoin preserving BREAK without trailing commas around BREAK
    res = []
    for t in out:
        if t == "BREAK":
            if res:
                res[-1] = res[-1].rstrip(", ") + " BREAK "
        else:
            if res and res[-1].endswith(" BREAK "):
                res[-1] += t
            else:
                res.append(t)
    return ", ".join(res)


def _pony_location_tags(loc):
    """Compress long caption-style location prose into short Pony/Danbooru tags."""
    s = str(loc or "").strip().rstrip(".")
    if not s:
        return ""
    low = s.lower()
    if len(s) <= 36 and "." not in s and not any(w in low for w in (" with a ", " with ", " there is ", " possibly ", " visible in ")):
        return s
    hits = []
    for pat, tag in _PONY_LOC_PATTERNS:
        if re.search(pat, low) and tag not in hits:
            hits.append(tag)
            if len(hits) >= 4:
                break
    if hits:
        return ", ".join(hits)
    # Clean fallback: first clause without trailing verbose description
    head = re.split(r"[.;]|,\s*(?:with|there is|and)\b", s, maxsplit=1, flags=re.I)[0].strip(" ,")
    return head[:42].rsplit(" ", 1)[0] if len(head) > 42 else head


def _pony_pose_tags(pose):
    """Compress long Flux/caption pose sentences into short Pony/Danbooru tags."""
    s = str(pose or "").strip().rstrip(".")
    if not s:
        return ""
    low = s.lower()
    if len(s) <= 34 and "." not in s and not any(w in low for w in (" with their ", " with one ", " allowing ", " revealing ", " wearing ")):
        return s
    hits = []
    for pat, tag in _PONY_POSE_PATTERNS:
        if tag == "lying" and any(h.startswith("lying on ") for h in hits):
            continue
        if tag == "leaning" and any(h.startswith("leaning ") for h in hits):
            continue
        if tag == "holding object" and any(h.startswith("holding ") for h in hits):
            continue
        if re.search(pat, low) and tag not in hits:
            hits.append(tag)
            if len(hits) >= 4:
                break
    if hits:
        return ", ".join(hits)
    head = re.split(r"[.;]|,\s*(?:with|wearing|allowing|revealing)\b|\bwith\s+(?:a|one|their|her|his)\b", s, maxsplit=1, flags=re.I)[0].strip(" ,")
    return head[:36].rsplit(" ", 1)[0] if len(head) > 36 else head


def _pony_clothing_tags(clothing):
    """Compress long Flux garment prose into concise Pony/Danbooru clothing tags."""
    s = str(clothing or "").strip().rstrip(".")
    if not s:
        return ""
    low = s.lower()
    if low in ("completely naked", "completely nude", "bedding only (nude on sheets)"):
        return "nude"
    if len(s) <= 34 and " / " not in s and " with " not in low and " matching " not in low and " that " not in low:
        return s.lower() if s[0].isupper() else s
    # Extract clean canonical garment/accessory tags for long caption-style clothing entries
    hits = []
    for pat, tag in _PONY_CLOTHING_PATTERNS:
        if tag == "bikini" and any("bikini" in h for h in hits):
            continue
        if tag == "dress" and any("dress" in h for h in hits):
            continue
        if tag == "skirt" and any("skirt" in h for h in hits):
            continue
        if tag == "shorts" and any("shorts" in h for h in hits):
            continue
        if tag == "bra" and any("bra" in h for h in hits):
            continue
        if tag == "stockings" and "thighhighs" in hits:
            continue
        if tag == "boots" and "thigh boots" in hits:
            continue
        if re.search(pat, low) and tag not in hits:
            hits.append(tag)
            if len(hits) >= 4:
                break
    if hits:
        return ", ".join(hits)
    t = re.sub(r"\band\s+matching\s+[^,]+", "", s, flags=re.I)
    t = re.sub(r"\s*/\s*", ", ", t)
    t = re.sub(r"\b(?:with|and)\b", ",", t, flags=re.I)
    parts = []
    for p in t.split(","):
        p = re.sub(r"\s{2,}", " ", p).strip(" .,")
        if p and len(p) <= 30:
            parts.append(p.lower() if p[0].isupper() else p)
    return _pony_dedupe_tags(parts[:4])


def _flux_subject_to_pony_tags(subject_text):
    """Turn Flux prose subjects into short Pony-style Danbooru/e621 tags.

    Example in:
      "A 30-year-old woman with a chubby body and breasts so large they rest on her thighs when standing, long hair, with a big smile, wearing a lace corset."
    Example out:
      "30-year-old, chubby, plump, hyper breasts, gigantic breasts, heavy breasts, sagging breasts, long hair, smile, lace corset"
    """
    if not subject_text or not str(subject_text).strip():
        return ""
    text = str(subject_text).strip().rstrip(".")

    # Drop leading article + age + ethnicity + noun wrapper
    text = re.sub(
        r"^(?:an?\s+|the\s+)?(?:(\d+)\s*[- ]?year[- ]old\s+)?(?:milf\s+|mature\s+)?"
        r"(?:[A-Za-z]+\s+)?(?:futanari\s+)?(?:woman|man|girl|boy|person|female|male)\b[, ]*",
        lambda m: (f"{m.group(1)}-year-old, " if m.group(1) else ""),
        text,
        count=1,
        flags=re.IGNORECASE,
    )

    # Translate long Flux anatomy / size / solo descriptions to canonical Pony tags (longest first)
    for phrase, pony_tag in _PONY_PHRASE_MAPS:
        if phrase.lower() in text.lower():
            text = re.sub(rf"\b{re.escape(phrase)}\b", pony_tag, text, flags=re.IGNORECASE)

    # Normalize connectors Flux prose uses
    text = re.sub(r"\bwith\s+an?\s+", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\bwith\s+", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\bwearing\s+(?:an?\s+)?", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\band\s+", ", ", text, flags=re.IGNORECASE)

    # Common phrase cleanups → compact tags
    replacements = [
        (r"\ba\s+big\s+smile\b", "smile"),
        (r"\bbig\s+smile\b", "smile"),
        (r"\bsmiling\b", "smile"),
        (r"\bcompletely\s+(?:nude|naked)\b", "nude"),
        (r"\bnude\b", "nude"),
        (r"\bsaggy\s+in\s+shape\b", "sagging breasts"),
        (r"\bbouncy\s+in\s+shape\b", "bouncing breasts"),
        (r"\b(natural|perky|heavy|round|teardrop|firm|hanging|perfect|asymmetrical)\s+in\s+shape\b", r"\1 breasts"),
        (r"\barms?\s+above\s+(?:her\s+|his\s+)?head\b", "arms above head"),
        (r"\blooking\s+at\s+(?:the\s+)?viewer\b", "looking at viewer"),
    ]
    for pat, rep in replacements:
        text = re.sub(pat, rep, text, flags=re.IGNORECASE)

    # Split on commas / semicolons and compress any leftover long prose clauses
    parts = re.split(r"[,;]+", text)
    out = []
    drop_exact = {
        "a", "an", "the", "woman", "man", "girl", "boy", "person",
        "female", "male", "she", "he", "her", "his", "and",
    }
    for p in parts:
        p = re.sub(r"\s{2,}", " ", p).strip(" .,")
        p = re.sub(r"^(?:an?|the)\s+", "", p, flags=re.IGNORECASE).strip()
        if not p:
            continue
        low = p.lower()
        if low in drop_exact or re.fullmatch(r"(?:an?|the)", low):
            continue
        if len(p) > 40:
            p = _pony_pose_tags(p)
        out.append(p)

    return _pony_dedupe_tags(out)



# Targets selectable in Master's custom_reference_target dropdown (all existing trigger words)
CUSTOM_REFERENCE_TARGETS = [
    "None",
    # Subjects
    "subject 1", "subject 2",
    # Toy triggers
    "anal beads", "butt plug", "dildo", "double-ended dildo", "dragon dildo",
    "sex machine", "strap-on", "sybian", "thrusting machine", "vibrator", "wand vibrator",
    # Facial / cum triggers
    "facial", "cum in mouth", "cum on tongue", "bukkake",
]


class RealisticPromptMaster:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
                "prompt_style": (["flux", "pony"], {"default": "flux"}),
                "location": (LOCATIONS, {"default": "Random"}),
                "lighting": (LIGHTING, {"default": "Random"}),
                "camera": (CAMERAS, {"default": "Random"}),
                "use_break": ("BOOLEAN", {"default": False}),
            },
            "optional": {
                # Subjects (wired inputs)
                "subject_1": ("STRING", {"forceInput": True}),
                "subject_2": ("STRING", {"forceInput": True}),
                "subject_3": ("STRING", {"forceInput": True}),
                "subject_4": ("STRING", {"forceInput": True}),
                # Style & Atmosphere
                "style_preset": (["None", "photorealistic", "raw photo", "cinematic", "studio glamour"], {"default": "photorealistic"}),
                "source_bias": (["None", "photorealistic", "anime style", "illustration"], {"default": "photorealistic"}),
                "scenario_preset": (SCENARIO_PRESETS, {"default": "None"}),
                "scene_intensity": (INTENSITY_LEVELS, {"default": "None"}),
                "location_pool": (LOCATION_POOL_OPTIONS, {"default": "all"}),
                # Framing & Camera
                "shot_framing": (SHOT_FRAMING, {"default": "None"}),
                "camera_angle": (CAMERA_ANGLES, {"default": "None"}),
                "composition": (COMPOSITIONS, {"default": "None"}),
                # Detailed Scenarios (solo → couples → groups)
                "scenario_solo": (SCENARIOS_SOLO, {"default": "None"}),
                "scenario_solo_toys": (SCENARIOS_SOLO_TOYS, {"default": "None"}),
                "scenario_straight": (SCENARIOS_STRAIGHT, {"default": "None"}),
                "scenario_lesbian": (SCENARIOS_LESBIAN, {"default": "None"}),
                "scenario_lesbian_toys": (SCENARIOS_LESBIAN_TOYS, {"default": "None"}),
                "scenario_gay": (SCENARIOS_GAY, {"default": "None"}),
                "scenario_threesome": (SCENARIOS_THREESOME, {"default": "None"}),
                "scenario_foursome": (SCENARIOS_FOURSOME, {"default": "None"}),
                # Short Acts & Positions (same solo → couples → groups order)
                "sex_act_solo": (SEX_ACTS_SOLO, {"default": "None"}),
                "sex_act_straight": (SEX_ACTS_STRAIGHT, {"default": "None"}),
                "sex_act_lesbian": (SEX_ACTS_LESBIAN, {"default": "None"}),
                "sex_act_gay": (SEX_ACTS_GAY, {"default": "None"}),
                "sex_act_threesome": (SEX_ACTS_THREESOME, {"default": "None"}),
                "sex_act_foursome": (SEX_ACTS_FOURSOME, {"default": "None"}),
                "sex_position": (SEX_POSITIONS, {"default": "None"}),
                # Reference Images (Flux)
                # subject_N_random: None | Random | thin | fit | chubby | obese
                "subject_1_random": (BODY_CATEGORY_OPTIONS, {"default": "None"}),
                "subject_2_random": (BODY_CATEGORY_OPTIONS, {"default": "None"}),
                "use_image_1": ("BOOLEAN", {"default": False}),
                "use_image_2": ("BOOLEAN", {"default": False}),
                "use_image_3": ("BOOLEAN", {"default": False}),
                "keep_face_hair": ("BOOLEAN", {"default": True}),
                "facial_reference": (["None", "Random", "facial", "cum in mouth", "cum on tongue", "bukkake"], {"default": "None"}),
                "user_custom_reference": ("IMAGE",),
                "custom_reference_target": (CUSTOM_REFERENCE_TARGETS, {"default": "None"}),
                "user_custom_reference_2": ("IMAGE",),
                "custom_reference_target_2": (CUSTOM_REFERENCE_TARGETS, {"default": "None"}),
                "user_custom_reference_3": ("IMAGE",),
                "custom_reference_target_3": (CUSTOM_REFERENCE_TARGETS, {"default": "None"}),
                "user_custom_reference_4": ("IMAGE",),
                "custom_reference_target_4": (CUSTOM_REFERENCE_TARGETS, {"default": "None"}),
                "user_custom_reference_5": ("IMAGE",),
                "custom_reference_target_5": (CUSTOM_REFERENCE_TARGETS, {"default": "None"}),
                # Extra
                "extra_text": ("STRING", {"multiline": True, "default": "", "dynamicPrompts": False}),
            }
        }

    # image_1..image_5 = ordered Flux-only reference slots matching prompt "image 1".."image 5".
    # Wire these once into TextEncoder / reference inputs; no re-patching when toggles change.
    RETURN_TYPES = ("STRING", "STRING", "INT",
                    "IMAGE", "IMAGE", "IMAGE", "IMAGE", "IMAGE")
    RETURN_NAMES = ("positive_prompt",
                    "negative_prompt (pony only)",
                    "images_used (flux only)",
                    "image_1 (flux only)",
                    "image_2 (flux only)",
                    "image_3 (flux only)",
                    "image_4 (flux only)",
                    "image_5 (flux only)")
    FUNCTION = "generate_master"
    CATEGORY = "Realistic Prompt Generator"

    def _apply_image_refs(self, positive, subjects, seed,
                          use_image_1, use_image_2, use_image_3, keep_face_hair,
                          facial_reference=False,
                          subject_1_random="None", subject_2_random="None",
                          custom_refs=None):
        """Append subject/toy/facial image instructions.

        subject_N_random is a body-category dropdown:
          None | Random | thin | fit | chubby | obese
        When set, loads from images/random_girl/<cat>/ (or random_man/<cat>/)
        and rewrites that subject's body_type + breast_size to match the category.

        custom_refs: list of (image_tensor, target_word, label) built from
        user_custom_reference[_2.._5] / custom_reference_target[_2.._5]. Each replaces
        directory lookup for its selected trigger word, using ONLY the provided image.
        """
        subjects = list(subjects or [])
        use_flags = [bool(use_image_1), bool(use_image_2), bool(use_image_3)]
        used_log = []
        slot_tensors = {}

        _FACIAL_REF_OPTIONS = ["facial", "cum in mouth", "cum on tongue", "bukkake"]
        _FACIAL_REF_FOLDERS = {
            "facial": "facial",
            "cum in mouth": "cum_in_mouth",
            "cum on tongue": "cum_on_tongue",
            "bukkake": "bukkake",
        }

        # Collect user-supplied custom reference overrides (bypass disk folders for those targets)
        custom_subject = {}  # {1|2: (tensor, label)}
        custom_toy = {}      # {folder_name: (trigger_word, tensor, label)}
        custom_facial = {}   # {facial_key: (tensor, label)}
        for img_in, tgt_in, label in (custom_refs or []):
            tgt = (tgt_in or "None").strip().lower()
            if img_in is None or not tgt or tgt == "none":
                continue
            if tgt == "subject 1":
                custom_subject[1] = (img_in, label)
            elif tgt == "subject 2":
                custom_subject[2] = (img_in, label)
            elif tgt in _FACIAL_REF_FOLDERS:
                custom_facial[tgt] = (img_in, label)
            elif tgt in _TOY_TRIGGER_FOLDERS:
                custom_toy[_TOY_TRIGGER_FOLDERS[tgt]] = (tgt, img_in, label)

        cat1 = _resolve_body_category(subject_1_random, seed + 51)
        cat2 = _resolve_body_category(subject_2_random, seed + 52)

        if cat1 or 1 in custom_subject:
            use_flags[0] = True
        if cat2 or 2 in custom_subject:
            use_flags[1] = True

        n_subject_slots = 0
        for i, flag in enumerate(use_flags):
            if flag and i < max(len(subjects), 3):
                n_subject_slots += 1
        if (cat1 or 1 in custom_subject) and n_subject_slots < 1:
            n_subject_slots = max(n_subject_slots, 1)
        if (cat2 or 2 in custom_subject) and n_subject_slots < 2:
            n_subject_slots = max(n_subject_slots, 2)

        # Overwrite body_type + breast_size on subject strings to match folder category
        if cat1:
            if len(subjects) < 1:
                subjects.append("")
            subjects[0] = _apply_body_category_to_subject(subjects[0], cat1)
            print(f"[RealisticPrompt] subject_1 body category '{cat1}' -> forced body/breast on subject text")
        if cat2:
            while len(subjects) < 2:
                subjects.append("")
            subjects[1] = _apply_body_category_to_subject(subjects[1], cat2)
            print(f"[RealisticPrompt] subject_2 body category '{cat2}' -> forced body/breast on subject text")

        def _subject_folder_for(idx, category):
            subj_text = subjects[idx] if idx < len(subjects) else ""
            gender = _gender_word_from_subject(subj_text) if subj_text else "woman"
            base = "random_man" if gender == "man" else "random_girl"
            if category:
                return f"{base}/{category}"
            return base

        if 1 in custom_subject:
            c_img, c_label = custom_subject[1]
            slot_tensors[1] = c_img
            used_log.append(f"slot 1 [subject 1]: ({c_label} — directory skipped)")
            print(f"[RealisticPrompt] slot 1 overridden by {c_label}")
        elif cat1:
            folder_key = _subject_folder_for(0, cat1)
            print(f"[RealisticPrompt] subject_1_random -> folder key '{folder_key}'")
            folder = _resolve_images_dir(folder_key, create=True)
            p = _pick_random_image(folder, seed + 51)
            loaded = _load_image_tensor(p) if p else None
            if loaded is not None:
                slot_tensors[1] = loaded
                used_log.append(f"slot 1 [{folder_key}]: {p}")
            else:
                used_log.append(f"slot 1 [{folder_key}]: (none — folder empty or missing: {folder})")
                print(f"[RealisticPrompt] slot 1 is blank — put images in images/{folder_key}/")

        if 2 in custom_subject:
            c_img, c_label = custom_subject[2]
            slot_tensors[2] = c_img
            used_log.append(f"slot 2 [subject 2]: ({c_label} — directory skipped)")
            print(f"[RealisticPrompt] slot 2 overridden by {c_label}")
        elif cat2:
            folder_key = _subject_folder_for(1, cat2)
            print(f"[RealisticPrompt] subject_2_random -> folder key '{folder_key}'")
            folder = _resolve_images_dir(folder_key, create=True)
            p = _pick_random_image(folder, seed + 52)
            loaded = _load_image_tensor(p) if p else None
            if loaded is not None:
                slot_tensors[2] = loaded
                used_log.append(f"slot 2 [{folder_key}]: {p}")
            else:
                used_log.append(f"slot 2 [{folder_key}]: (none — folder empty or missing: {folder})")
                print(f"[RealisticPrompt] slot 2 is blank — put images in images/{folder_key}/")

        ref_lines = _build_subject_ref_lines(subjects, use_flags, keep_face_hair)
        if (cat1 or 1 in custom_subject) and use_flags[0]:
            if not any("image 1 is" in (ln or "").lower() for ln in ref_lines):
                gender = _gender_word_from_subject(subjects[0]) if subjects else "woman"
                line = (f"image 1 is {gender} 1; keep face and hair identical." if keep_face_hair else f"image 1 is {gender} 1.")
                ref_lines.insert(0, line)
        if (cat2 or 2 in custom_subject) and use_flags[1]:
            if not any("image 2 is" in (ln or "").lower() for ln in ref_lines):
                gender = _gender_word_from_subject(subjects[1]) if len(subjects) > 1 else "woman"
                line = (f"image 2 is {gender} 2; keep face and hair identical." if keep_face_hair else f"image 2 is {gender} 2.")
                if ref_lines and "image 1 is" in ref_lines[0].lower():
                    ref_lines.insert(1, line)
                else:
                    ref_lines.insert(0, line)

        # Detect toy triggers in the full positive so far, and include any user-specified custom toy target
        triggers = _detect_toy_triggers(positive)
        detected_toy_folders = {_TOY_TRIGGER_FOLDERS.get(w, w.replace(" ", "_")) for w in triggers}
        for folder_name, (tgt_word, _, _) in custom_toy.items():
            if folder_name not in detected_toy_folders:
                triggers.append(tgt_word)
                detected_toy_folders.add(folder_name)

        for ti, word in enumerate(triggers):
            toy_slot = n_subject_slots + 1 + ti
            folder_name = _TOY_TRIGGER_FOLDERS.get(word, word.replace(" ", "_"))
            if folder_name in custom_toy:
                tgt_word, c_img, c_label = custom_toy[folder_name]
                slot_tensors[toy_slot] = c_img
                used_log.append(f"slot {toy_slot} [{folder_name}]: ({c_label} — directory skipped)")
                print(f"[RealisticPrompt] slot {toy_slot} [{folder_name}] overridden by {c_label}")
                display = tgt_word.replace("_", " ")
                hint = _TOY_PART_HINTS.get(tgt_word, _TOY_PART_HINTS.get(word, "insertable end at top, base at bottom"))
            else:
                folder = _resolve_images_dir(folder_name, create=True)
                path = _pick_random_image(folder, seed + 99 + ti)
                loaded = _load_image_tensor(path) if path else None
                if loaded is not None:
                    slot_tensors[toy_slot] = loaded
                if path:
                    used_log.append(f"slot {toy_slot} [{folder_name}]: {path}")
                else:
                    used_log.append(f"slot {toy_slot} [{folder_name}]: (none — folder empty or missing: {folder})")
                display = word.replace("_", " ")
                hint = _TOY_PART_HINTS.get(word, "insertable end at top, base at bottom")
            # Keep toy refs concise — Flux weights early tokens; use per-toy orientation hints
            line = (
                f"image {toy_slot} is the {display} reference ({hint}); "
                f"match its exact design and shape in the scene."
            )
            ref_lines.append(line)

        # Cum / facial reference: last image slot, random from images/<type> (or overridden by user_custom_reference)
        # Dropdown: None | Random | facial | cum in mouth | cum on tongue | bukkake
        _FACIAL_REF_PROMPTS = {
            "facial": (
                "she has a facial, a heavy load of cum on her face. "
                "image {slot} is strictly a reference for the cum only, not the person — "
                "match the exact cum pattern from image {slot} onto her face: "
                "the same placement on the forehead, eyelids and eyes, cheeks, nose, lips, chin and hairline; "
                "the same amount, the same shapes of the splatters and drips, and the same strands running down. "
                "copy only the cum distribution from image {slot} as closely as possible; "
                "do not invent a different pattern."
            ),
            "cum in mouth": (
                "she is looking directly into the camera with her mouth open, "
                "showing cum in her mouth, a visible load of cum inside and at her lips. "
                "image {slot} is strictly a reference for the cum-in-mouth look only, not the person — "
                "match the exact amount and placement of cum in the mouth from image {slot}: "
                "the same fill level, the same spill at the lips and corners of the mouth, "
                "and the same strings or drips if present. "
                "copy only the cum-in-mouth look from image {slot} as closely as possible; "
                "do not invent a different pattern. "
                "her eyes face the camera, mouth open."
            ),
            "cum on tongue": (
                "she is looking directly into the camera with her mouth open and her tongue out, "
                "showing cum on her tongue, a visible load of cum resting on the tongue surface. "
                "image {slot} is strictly a reference for the cum-on-tongue look only, not the person — "
                "match the exact amount and shape of cum on the tongue from image {slot}: "
                "the same placement on the tongue surface, the same thickness and pools, "
                "and any spill toward the lips. "
                "copy only the cum-on-tongue look from image {slot} as closely as possible; "
                "do not invent a different pattern. "
                "her eyes face the camera, mouth open, tongue out."
            ),
            "bukkake": (
                "tight head-and-shoulders portrait, camera aimed at her face from a flattering slightly-above or eye-level angle, "
                "she is looking into the camera with her mouth wide open, "
                "bukkake: a large amount of thick cum filling her mouth and spilling over her lips, chin and cheeks. "
                "image {slot} is strictly a reference for the bukkake cum only, not the person — "
                "match the exact heavy cum load from image {slot}: "
                "the same volume of cum in the mouth, the same overflow on the lips and chin, "
                "the same streaks and pools on the face. "
                "copy only the cum amount and placement from image {slot} as closely as possible; "
                "do not invent a lighter or different pattern. "
                "focus on the head and face, mouth open, eyes toward the camera."
            ),
        }
        _FACIAL_REF_GUARD = (
            "ignore the person in image {slot} completely: "
            "do not copy the hair, face, facial expression, clothes, or body from image {slot}; "
            "keep the subject's own hair, face, facial expression, clothes, and body {source_clause}."
        )
        n_facial = 0
        fr = (facial_reference or "None").strip().lower()
        if fr in ("none", "null", "", "false", "0") and custom_facial:
            fr = next(iter(custom_facial.keys()))
        elif fr == "random":
            if custom_facial:
                fr = next(iter(custom_facial.keys()))
            else:
                fr = get_smart_random(["Random"] + _FACIAL_REF_OPTIONS, seed + 776) or "facial"
                if fr in ("Random", "None"):
                    fr = "facial"
        if fr and fr not in ("none", "null", "", "false", "0"):
            folder_name = _FACIAL_REF_FOLDERS.get(fr)
            prompt_tmpl = _FACIAL_REF_PROMPTS.get(fr)
            if folder_name and prompt_tmpl:
                n_facial = 1
                facial_slot = n_subject_slots + len(triggers) + 1
                if fr in custom_facial:
                    c_img, c_label = custom_facial[fr]
                    slot_tensors[facial_slot] = c_img
                    used_log.append(f"slot {facial_slot} [{folder_name} / {fr}]: ({c_label} — directory skipped)")
                    print(f"[RealisticPrompt] slot {facial_slot} [{fr}] overridden by {c_label}")
                else:
                    folder = _resolve_images_dir(folder_name, create=True)
                    path = _pick_random_image(folder, seed + 777)
                    loaded = _load_image_tensor(path) if path else None
                    if loaded is not None:
                        slot_tensors[facial_slot] = loaded
                    if path:
                        used_log.append(f"slot {facial_slot} [{folder_name} / {fr}]: {path}")
                    else:
                        used_log.append(f"slot {facial_slot} [{folder_name} / {fr}]: (none — folder empty or missing: {folder})")
                active_subject_slots = [i + 1 for i, flag in enumerate(use_flags) if flag and i < max(len(subjects), 3)]
                if len(active_subject_slots) == 1:
                    source_clause = f"from the prompt and image {active_subject_slots[0]}"
                elif len(active_subject_slots) > 1:
                    source_clause = "from the prompt and the subject reference images"
                else:
                    source_clause = "from the prompt"
                ref_lines.append(
                    prompt_tmpl.format(slot=facial_slot)
                    + " "
                    + _FACIAL_REF_GUARD.format(slot=facial_slot, source_clause=source_clause)
                )

        image_count = n_subject_slots + len(triggers) + n_facial

        if ref_lines:
            positive = positive.rstrip()
            if not positive.endswith("."):
                positive += "."
            positive += " " + " ".join(ref_lines)

        if used_log:
            images_used = f"image_count={image_count}\n" + "\n".join(used_log)
        else:
            images_used = f"image_count={image_count}\n(no reference images selected)"
        print(f"[RealisticPrompt] images_used:\n{images_used}")

        blank = _blank_image_tensor()
        image_1 = slot_tensors.get(1, blank)
        image_2 = slot_tensors.get(2, blank)
        image_3 = slot_tensors.get(3, blank)
        image_4 = slot_tensors.get(4, blank)
        image_5 = slot_tensors.get(5, blank)

        return (
            positive, int(image_count),
            image_1, image_2, image_3, image_4, image_5,
        )


    def generate_master(self, seed, prompt_style, location, lighting, camera, use_break,
                       sex_act_lesbian="None", sex_act_gay="None", sex_act_straight="None",
                       sex_act_threesome="None", sex_act_foursome="None", sex_act_solo="None",
                       sex_position="None",
                       scenario_solo="None", scenario_solo_toys="None",
                       scenario_straight="None", scenario_lesbian="None",
                       scenario_lesbian_toys="None",
                       scenario_gay="None", scenario_threesome="None", scenario_foursome="None",
                       source_bias="photorealistic", style_preset="photorealistic",
                       location_pool="all", camera_angle="None", shot_framing="None", composition="None",
                       scenario_preset="None", scene_intensity="None",
                       use_image_1=False, use_image_2=False, use_image_3=False, keep_face_hair=True,
                       subject_1_random="None", subject_2_random="None",
                       facial_reference="None",
                       user_custom_reference=None, custom_reference_target="None",
                       user_custom_reference_2=None, custom_reference_target_2="None",
                       user_custom_reference_3=None, custom_reference_target_3="None",
                       user_custom_reference_4=None, custom_reference_target_4="None",
                       user_custom_reference_5=None, custom_reference_target_5="None",
                       subject_1=None, subject_2=None, subject_3=None, subject_4=None,
                       extra_text=""):

        random.seed(seed)
        style = (prompt_style or "flux").lower().strip()

        subjects = [
            s for s in [subject_1, subject_2, subject_3, subject_4]
            if s and str(s).strip() and str(s).strip().lower() not in ("none", "null", "undefined")
        ]

        # Body-category folders (thin/fit/chubby/obese): force matching body_type + breast_size
        # onto the subject text BEFORE the prompt is assembled, so the phrases actually appear.
        cat1_early = _resolve_body_category(subject_1_random, seed + 51)
        cat2_early = _resolve_body_category(subject_2_random, seed + 52)
        if cat1_early:
            if len(subjects) < 1:
                subjects.append("")
            subjects[0] = _apply_body_category_to_subject(subjects[0], cat1_early)
            print(f"[RealisticPrompt] early subject_1 category '{cat1_early}' -> {BODY_CATEGORY_MAP[cat1_early]}")
        if cat2_early:
            while len(subjects) < 2:
                subjects.append("")
            subjects[1] = _apply_body_category_to_subject(subjects[1], cat2_early)
            print(f"[RealisticPrompt] early subject_2 category '{cat2_early}' -> {BODY_CATEGORY_MAP[cat2_early]}")

        count = len(subjects)

        loc_source = LOCATION_GROUPS.get(location_pool, LOCATIONS) if location_pool != "all" else LOCATIONS
        r_loc = get_smart_random(loc_source, seed) if location == "Random" else location
        r_light = get_smart_random(LIGHTING, seed + 1) if lighting == "Random" else lighting
        r_cam = get_smart_random(CAMERAS, seed + 2) if camera == "Random" else camera

        def _ok(v):
            return v and str(v).strip().lower() not in ("none", "null", "", "undefined")

        r_angle = get_smart_random(CAMERA_ANGLES, seed + 5) if camera_angle == "Random" else camera_angle
        r_frame = get_smart_random(SHOT_FRAMING, seed + 6) if shot_framing == "Random" else shot_framing
        r_comp = get_smart_random(COMPOSITIONS, seed + 7) if composition == "Random" else composition

        scenario = scenario_preset if scenario_preset and str(scenario_preset) not in ("None", "none", "") else ""
        if scenario == "Random":
            pool = [x for x in SCENARIO_PRESETS if x not in ("Random", "None")]
            scenario = get_smart_random(["Random"] + pool, seed + 41) or ""
            if scenario in ("Random", "None"):
                scenario = ""
        if scenario and scenario in SCENARIO_HINTS:
            loc_hint, light_hint, mood_hint = SCENARIO_HINTS[scenario]
            # Prefer preset location when user left Random
            if location == "Random":
                r_loc = loc_hint
            if lighting == "Random":
                r_light = light_hint

        # One act per category dropdown; every category that isn't None contributes.
        r_acts = []
        for _i, (_choice, _pool) in enumerate((
                (sex_act_lesbian, SEX_ACTS_LESBIAN), (sex_act_gay, SEX_ACTS_GAY),
                (sex_act_straight, SEX_ACTS_STRAIGHT), (sex_act_threesome, SEX_ACTS_THREESOME),
                (sex_act_foursome, SEX_ACTS_FOURSOME), (sex_act_solo, SEX_ACTS_SOLO))):
            if _choice and str(_choice) not in ("None", "none", ""):
                _act = get_smart_random(_pool, seed + 3 + 100 * _i) if _choice == "Random" else _choice
                if _ok(_act) and _act not in r_acts:
                    r_acts.append(_act)
        r_pos = ""
        if sex_position and str(sex_position) not in ("None", "none", ""):
            r_pos = get_smart_random(SEX_POSITIONS, seed + 4) if sex_position == "Random" else sex_position
            if not _ok(r_pos):
                r_pos = ""

        # Detailed Flux spatial scenarios (preferred over short act names when set)
        def _resolve_scenario(choice, pool, offset):
            if not choice or str(choice) in ("None", "none", ""):
                return ""
            if choice == "Random":
                options = [x for x in pool if x not in ("Random", "None")]
                if not options:
                    return ""
                return get_smart_random(["Random"] + options, seed + offset) or ""
            return str(choice).strip()

        r_scenarios = []
        for i, (ch, pool) in enumerate((
            (scenario_solo, SCENARIOS_SOLO),
            (scenario_solo_toys, SCENARIOS_SOLO_TOYS),
            (scenario_straight, SCENARIOS_STRAIGHT),
            (scenario_lesbian, SCENARIOS_LESBIAN),
            (scenario_lesbian_toys, SCENARIOS_LESBIAN_TOYS),
            (scenario_gay, SCENARIOS_GAY),
            (scenario_threesome, SCENARIOS_THREESOME),
            (scenario_foursome, SCENARIOS_FOURSOME),
        )):
            sc = _resolve_scenario(ch, pool, 50 + i)
            if sc and sc not in ("Random", "None") and sc not in r_scenarios:
                r_scenarios.append(sc)

        # Suppress conflicting random locations when a scenario already defines its room/furniture
        if r_scenarios and location == "Random" and not scenario:
            if _scenario_conflicts_with_location(r_scenarios, r_loc):
                r_loc = ""

        # Sex/fingering/toy scenarios: strip obstructive bottoms from subjects + force access clause
        # (unless the scenario explicitly describes keeping clothes/underwear on or pulled aside)
        keeps_clothes = _scenario_keeps_clothes(r_scenarios)
        need_access = _scenario_needs_bottom_access(r_scenarios)
        _toy_keys = (
            "dildo", "vibrator", "butt plug", "buttplug", "sybian", "sex machine",
            "thrusting machine", "wand", "anal beads", "strap-on", "dragon",
        )
        # Toy keywords in scenarios or extra_text force access (vaginal/anal toys imply no bottoms)
        if not need_access and not keeps_clothes:
            blob = (" ".join(r_scenarios) + " " + str(extra_text or "")).lower()
            if any(k in blob for k in _toy_keys):
                need_access = True
        # Also check short sex acts
        if not need_access and not keeps_clothes:
            for a in (r_acts or []):
                if any(k in str(a).lower() for k in _BOTTOM_ACCESS_KEYWORDS):
                    need_access = True
                    break
            if r_pos and any(k in str(r_pos).lower() for k in ("sex", "penetration", "doggy", "missionary", "cowgirl", "anal")):
                need_access = True
        if need_access and subjects:
            subjects = [_strip_bottom_garments_from_text(s) for s in subjects]

        # ===== PONY MODE =====
        if style == "pony":
            si = scene_intensity
            if not si or str(si) in ("None", "none", ""):
                si = ""
            elif si == "Random":
                pool = [x for x in INTENSITY_LEVELS if x not in ("Random", "None")]
                si = get_smart_random(["Random"] + pool, seed + 40) or ""
                if si in ("Random", "None"):
                    si = ""

            tags = ["score_9", "score_8_up", "score_7_up"]
            if source_bias == "anime style":
                tags += ["source_anime"]
            else:
                tags += ["source_pony"]
            if si != "sfw":
                tags += ["rating_lewd", "rating_explicit"]

            if si and si in INTENSITY_PONY:
                tags.extend(INTENSITY_PONY[si])
            if scenario and scenario not in ("None", ""):
                tags.append(scenario.replace(" ", "_"))

            if count == 1:
                low = subjects[0].lower()
                if not any(t in low for t in ("1girl", "1boy", "1other")):
                    tags.append("1girl" if any(w in low for w in ("woman", "girl", "female", "she ", "1girl")) or "1girl" in low else "1boy")
            elif count > 1:
                count_tag, subjects = _pony_group_counts(subjects)
                tags.append(count_tag if count_tag else f"{count}girls")

            for _a in r_acts:
                tags.append(DETAILED_SEX_ACTS_PONY.get(_a, _a))
            if r_pos:
                tags.append(DETAILED_SEX_POSITIONS_PONY.get(r_pos, r_pos))
            for sc in r_scenarios:
                # Pony gets canonical Danbooru/e621 tags instead of long Flux spatial prose
                pony_sc = SCENARIOS_PONY.get(sc) or _pony_pose_tags(sc)
                if pony_sc:
                    tags.append(pony_sc)
            if need_access:
                tags.append(_bottom_access_clause("pony"))
            if subjects:
                pony_subjects = [_flux_subject_to_pony_tags(s) for s in subjects]
                pony_subjects = [s for s in pony_subjects if s]
                if use_break and count > 1:
                    for i, subj in enumerate(pony_subjects):
                        tags.append(subj)
                        if i < count - 1:
                            tags.append("BREAK")
                else:
                    tags.extend(pony_subjects)
            if _ok(r_loc):
                tags.append(_pony_location_tags(r_loc))
            if _ok(r_light):
                tags.append(str(r_light))
            if _ok(r_cam):
                tags.append(str(r_cam))
            if _ok(r_angle):
                tags.append(str(r_angle))
            if _ok(r_frame):
                tags.append(str(r_frame))
            if _ok(r_comp):
                tags.append(str(r_comp))

            positive = _pony_dedupe_tags(tags)
            if extra_text and str(extra_text).strip():
                positive += ", " + str(extra_text).strip()
            neg = "score_6_up, score_5_up, score_4_up, score_6, score_5, score_4, ugly, deformed, bad anatomy, bad hands, extra limbs, extra arms, extra legs, missing limbs, fused limbs, mutated hands, extra fingers, missing fingers, fused fingers, too many fingers, malformed hands, blurry, low quality, watermark, text"
            # Pony is text-only: no reference images, no toy/facial image slots, no "use image N" lines.
            # Body-category text overrides still applied earlier; image loading is Flux-only.
            blank = _blank_image_tensor()
            image_count = 0
            return {
                "ui": {
                    "mode": ["pony"],
                    "negative_active": [True],
                    "image_count": [0],
                    "active_images": [False, False, False, False, False],
                },
                "result": (
                    positive, neg, image_count,
                    blank, blank, blank, blank, blank,
                ),
            }

        # ===== FLUX MODE (natural prose, subject-forward) =====
        if style_preset == "cinematic":
            medium = "Cinematic photograph"
        elif style_preset == "studio glamour":
            medium = "Studio glamour photograph"
        elif style_preset == "raw photo":
            medium = "Raw photo"
        elif source_bias == "anime style":
            medium = "Anime-style illustration"
        elif source_bias == "illustration":
            medium = "Digital illustration"
        else:
            medium = "Photorealistic photograph"

        subject_text = ""
        if subjects:
            # Lowercase leading capitals inside multi-subject merges (Flux prose, not titles)
            def _soft_subject(s):
                s = (s or "").rstrip(".").strip()
                if not s:
                    return s
                # Keep age pattern readable but avoid ALLCAPS words mid-sentence later
                return s
            cleaned_subjects = [_soft_subject(s) for s in subjects]
            if count == 1:
                subject_text = cleaned_subjects[0]
            else:
                # If we have detailed spatial scenarios, keep subjects as appearance only
                # and let scenarios carry geometry; otherwise merge acts into the sentence.
                if r_scenarios:
                    subject_text = _combine_flux_subjects(cleaned_subjects, [], "", use_break)
                else:
                    subject_text = _combine_flux_subjects(cleaned_subjects, r_acts, r_pos, use_break)

        # Detailed scenarios first (Flux spatial geometry). Short acts only if no scenario.
        def _trim_scenario_subject(sc):
            """If we already described the subject(s), drop leading subject/group wrapper."""
            if not subjects:
                return sc
            low = sc.lower()
            prefixes = (
                "two men and one woman ", "two women and one man ",
                "a man and a woman ",
                "three people: ", "three people ",
                "four people: ", "four people ",
                "two women ", "two men ", "two people ",
                "one woman ", "one man ", "one person ",
                "a woman ", "a man ", "a person ",
            )
            for p in prefixes:
                if low.startswith(p):
                    return sc[len(p):]
            return sc

        if r_scenarios:
            action_bits = [_trim_scenario_subject(sc) for sc in r_scenarios]
        elif count > 1:
            action_bits = []
        else:
            action_bits = [x for x in (r_acts + [r_pos]) if x]
        if need_access:
            action_bits.append(_bottom_access_clause("flux"))
        setting = ""
        if _ok(r_loc):
            loc = str(r_loc).strip()
            # Strip a leading article so we never get "in an A kitchen..."
            loc = re.sub(r"^(an?|the)\s+", "", loc, count=1, flags=re.IGNORECASE)
            low = loc.lower()
            if low.startswith(("in ", "on ", "at ", "inside ", "under ", "beside ", "against ")):
                setting = loc
            else:
                article = "an" if loc[:1].lower() in "aeiou" else "a"
                setting = f"in {article} {loc}"

        tech = []
        if _ok(r_light):
            tech.append(str(r_light))
        if _ok(r_cam):
            cam = str(r_cam)
            if not cam.lower().startswith("shot on ") and any(k in cam.lower() for k in ("mm", "lens", "film", "format")):
                tech.append(f"shot on {cam}")
            else:
                tech.append(cam)
        if _ok(r_angle):
            tech.append(str(r_angle))
        if _ok(r_frame):
            tech.append(str(r_frame))
        if _ok(r_comp):
            tech.append(str(r_comp))

        # medium + subject + action + setting + tech → one flowing prompt
        # Build: "Photorealistic photograph of a woman with ..., in a room, soft light, shot on 85mm"
        positive = medium
        if subject_text:
            st = subject_text[0].lower() + subject_text[1:] if subject_text else subject_text
            positive = f"{medium} of {st}"
            if action_bits:
                positive += ", " + ", ".join(action_bits)
        elif action_bits:
            positive = f"{medium} of " + ", ".join(action_bits)
        if setting:
            positive += f", {setting}"
        if tech:
            positive += ", " + ", ".join(tech)

        si = scene_intensity
        if not si or str(si) in ("None", "none", ""):
            si = ""
        elif si == "Random":
            pool = [x for x in INTENSITY_LEVELS if x not in ("Random", "None")]
            si = get_smart_random(["Random"] + pool, seed + 40) or ""
            if si in ("Random", "None"):
                si = ""
        if si and si in INTENSITY_FLUX:
            positive += ", " + ", ".join(INTENSITY_FLUX[si])
        if scenario and scenario in SCENARIO_HINTS:
            mood = SCENARIO_HINTS[scenario][2]
            if mood:
                positive += f", {mood} atmosphere"

        # Flux does not use negative prompts (BFL official). Keep quality short —
        # long boilerplate at the end dilutes the scene for Flux 2.
        quality_bits = [
            "sharp focus",
            "natural skin texture",
            "correct anatomy with two arms and two legs per person",
            "five fingers per hand",
        ]
        sc_join_low = " ".join(r_scenarios).lower()
        is_multi_subject = count >= 2 or any(
            k in sc_join_low for k in (
                "two women", "two men", "a man and a woman", "three people",
                "four people", "two men and one woman", "two women and one man",
                "second person",
            )
        )
        if is_multi_subject:
            quality_bits.append("clear separation between bodies")
        positive += ", " + ", ".join(quality_bits)

        positive = positive.replace("..", ".").replace("  ", " ").strip()
        if positive and not positive.endswith("."):
            positive += "."
        if extra_text and str(extra_text).strip():
            positive += " " + str(extra_text).strip()

        # Flux ignores negatives; keep empty so Comfy graphs still wire cleanly.
        # Pony mode still uses a real negative list above.
        neg = ""
        custom_refs = [
            (user_custom_reference, custom_reference_target, "user_custom_reference"),
            (user_custom_reference_2, custom_reference_target_2, "user_custom_reference_2"),
            (user_custom_reference_3, custom_reference_target_3, "user_custom_reference_3"),
            (user_custom_reference_4, custom_reference_target_4, "user_custom_reference_4"),
            (user_custom_reference_5, custom_reference_target_5, "user_custom_reference_5"),
        ]
        positive, image_count, image_1, image_2, image_3, image_4, image_5 = self._apply_image_refs(
            positive, subjects, seed,
            use_image_1, use_image_2, use_image_3, keep_face_hair,
            facial_reference=facial_reference,
            subject_1_random=subject_1_random, subject_2_random=subject_2_random,
            custom_refs=custom_refs,
        )
        active_images = [i < image_count for i in range(5)]
        return {
            "ui": {
                "mode": ["flux"],
                "negative_active": [False],
                "image_count": [int(image_count)],
                "active_images": active_images,
            },
            "result": (positive, neg, image_count, image_1, image_2, image_3, image_4, image_5),
        }


class RealisticPromptReferenceEncode:
    """Multi-reference text/image conditioning encoder paired with RealisticPromptMaster.

    Processes up to `max_images_allowed` (0-5) reference images in slot order, skipping
    unused placeholder slots cleanly. Supports both Vision-Language (Qwen-VL) image tokens
    when `vl_megapixels > 0` and VAE `reference_latents` when `vae` is connected.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "clip": ("CLIP",),
                "prompt": ("STRING", {"multiline": True, "dynamicPrompts": True}),
                "vl_megapixels": ("FLOAT", {
                    "default": 0.0,
                    "min": 0.0,
                    "max": 4.0,
                    "step": 0.01,
                    "display": "number",
                    "tooltip": "Target megapixels for Vision-Language model (Qwen2.5-VL recommended: 0.2-1.0 MP). Set to 0 to disable VL image feeding.",
                }),
                "max_images_allowed": ("INT", {
                    "default": 3,
                    "min": 0,
                    "max": 5,
                    "step": 1,
                    "tooltip": "Maximum number of reference images to encode (0-5). Wire Master's 'image_count (flux only)' output here.",
                }),
            },
            "optional": {
                "vae": ("VAE",),
                "image_1": ("IMAGE",),
                "image_2": ("IMAGE",),
                "image_3": ("IMAGE",),
                "image_4": ("IMAGE",),
                "image_5": ("IMAGE",),
            },
        }

    RETURN_TYPES = ("CONDITIONING",)
    RETURN_NAMES = ("conditioning",)
    FUNCTION = "encode"
    CATEGORY = "Realistic Prompt Generator"

    def encode(self, clip, prompt, vl_megapixels=0.0, max_images_allowed=3, vae=None,
               image_1=None, image_2=None, image_3=None, image_4=None, image_5=None):
        import comfy.utils
        import node_helpers

        max_images_allowed = max(0, min(5, int(max_images_allowed)))
        images = [image_1, image_2, image_3, image_4, image_5]
        active_images = [False, False, False, False, False]

        ref_latents = []
        images_vl = []
        llama_template = (
            "<|im_start|>system\n"
            "Describe the key features of the input image (color, shape, size, texture, objects, background), "
            "then explain how the user's text instruction should alter or modify the image. "
            "Generate a new image that meets the user's requirements while maintaining consistency "
            "with the original input where appropriate.<|im_end|>\n"
            "<|im_start|>user\n{}<|im_end|>\n"
            "<|im_start|>assistant\n"
        )
        image_prompt = ""
        vl_disabled = float(vl_megapixels) <= 0.0

        for i, image in enumerate(images[:max_images_allowed]):
            if image is None:
                continue
            active_images[i] = True
            samples = image.movedim(-1, 1)

            if not vl_disabled:
                total = int(float(vl_megapixels) * 1_000_000)
                scale_by = math.sqrt(total / max(1, samples.shape[3] * samples.shape[2]))
                width = max(1, round(samples.shape[3] * scale_by))
                height = max(1, round(samples.shape[2] * scale_by))
                scaled = comfy.utils.common_upscale(samples, width, height, "area", "disabled")
                images_vl.append(scaled.movedim(1, -1))
                image_prompt += f"Picture {i + 1}: <|vision_start|><|image_pad|><|vision_end|>"

            if vae is not None:
                ref_latents.append(vae.encode(samples.movedim(1, -1)[:, :, :, :3]))

        if not vl_disabled and images_vl:
            tokens = clip.tokenize(
                image_prompt + prompt,
                images=images_vl,
                llama_template=llama_template,
            )
        elif not vl_disabled:
            try:
                tokens = clip.tokenize(prompt, llama_template=llama_template)
            except TypeError:
                tokens = clip.tokenize(prompt)
        else:
            tokens = clip.tokenize(prompt)

        conditioning = clip.encode_from_tokens_scheduled(tokens)
        if ref_latents:
            conditioning = node_helpers.conditioning_set_values(
                conditioning,
                {"reference_latents": ref_latents},
                append=True,
            )

        print(f"[RealisticPrompt] reference_encode active_images={active_images} (max={max_images_allowed}, vl_mp={vl_megapixels})")
        return {
            "ui": {
                "active_images": active_images,
                "max_images_allowed": [max_images_allowed],
                "encoded_count": [sum(active_images)],
            },
            "result": (conditioning,),
        }


# --- MAPPINGS ---


NODE_CLASS_MAPPINGS = {
    "RealisticPromptMaster": RealisticPromptMaster,
    "RealisticPromptSubjectFemale": RealisticPromptSubjectFemale,
    "RealisticPromptSubjectMale": RealisticPromptSubjectMale,
    "RealisticPromptReferenceEncode": RealisticPromptReferenceEncode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RealisticPromptMaster": "Realistic Master Prompt",
    "RealisticPromptSubjectFemale": "Realistic Female Subject",
    "RealisticPromptSubjectMale": "Realistic Male Subject",
    "RealisticPromptReferenceEncode": "Realistic Reference Encode",
}
