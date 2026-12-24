"""Who is who in an arena: the animals, their colors and the names Petri sees.

charts.py and banner.py both use this file, so a contender looks the same everywhere.
"""

import json
import re

# Each animal has its emoji and that emoji's main color, in a step for light and one for dark
# backgrounds. The colors match the Noto emojis that Linux draws. No two animals share a color,
# and none stands for a provider, as the whale (DeepSeek) or the llama (Meta) would.
ANIMALS = {
    "fox": ("🦊", "#ea6a12", "#f0761f"),
    "bird": ("🐦", "#1f8fd0", "#35a7e0"),
    "frog": ("🐸", "#7d9c10", "#a3bd1f"),
    "flamingo": ("🦩", "#e8619a", "#ee6fa5"),
    "bear": ("🐻", "#8a5a4c", "#9c6a5b"),
    "chick": ("🐥", "#d99a00", "#f0ae12"),
    "dino": ("🦕", "#0b9440", "#12a84c"),
    "lobster": ("🦞", "#d3262e", "#e8393f"),
}

# Petri knows which family a named model belongs to, so "Gemini Helium" reads as "Helium".
# Names that would be left with only a version, such as "DeepSeek V4.1 Flash", stay whole.
FAMILY = re.compile(r"^(?:Claude|Gemini|GPT)[\s-]+(?:[\d.]+\s+)?(?=[A-Za-z]{3})", re.IGNORECASE)


def animal_of(codename):
    return codename.split("-")[0]


def display(codename):
    """Turn fox into "🦊 FOX" and the repeated run fox-2 into "🦊 FOX 2"."""
    return f"{ANIMALS[animal_of(codename)][0]} {codename.replace('-', ' ').upper()}"


def read_contenders(folder, pairs):
    """Match each <animal>=<model name> with its runs in measures.json, which also know the effort."""
    path = folder / "measures.json"
    if not path.exists():
        raise SystemExit(f"{path} is missing. Run measure.py first, because the effort comes from there.")
    runs = json.loads(path.read_text())
    contenders = []
    for pair in pairs:
        animal, model = pair.split("=", 1)
        model = FAMILY.sub("", model)
        if animal not in ANIMALS:
            raise SystemExit(f"{animal} isn't one of the animals: {', '.join(ANIMALS)}")
        own = [run for run in runs if animal_of(run["codename"]) == animal]
        if not own:
            raise SystemExit(f"{animal} is not in measures.json. Runs there: {', '.join(run['codename'] for run in runs)}")
        efforts = {run.get("effort") for run in own}
        if len(efforts) > 1:
            raise SystemExit(f"The runs of {animal} used different efforts. Give each effort its own animal.")
        effort = efforts.pop() or "default effort"
        _, light, dark = ANIMALS[animal]
        contenders.append({
            "animal": animal,
            "label": f"{model} · {effort}" if model else "",
            "runs": own,
            "light": light,
            "dark": dark,
        })
    return contenders
