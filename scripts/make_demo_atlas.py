#!/usr/bin/env python3
"""Pack the generated mascot and companion art with the four seasonal effects."""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "themes"
SEASONS = {
    "winter": ("chibi-winter-xmas", "W · Winter", "snow"),
    "spring": ("chibi-sakura-spring", "W · Spring", "petals"),
    "summer": ("chibi-starlight-clean", "W · Summer", "fireflies"),
    "autumn": ("chibi-autumn-maple", "W · Autumn", "leaves"),
}


def summer_ledge(mode):
    """Original grass and firefly detail for the composer edge."""
    im = Image.new("RGBA", (1920,70))
    d = ImageDraw.Draw(im)
    rng = random.Random(901)
    green = "#83a98a" if mode == "dark" else "#8bb79a"
    gold = "#f4d893" if mode == "dark" else "#b18332"
    for x in range(0,1920,4):
        y = 52 + int(3*math.sin(x/31)) + rng.randint(-1,1)
        d.line((x,y,x+4,y),fill=green,width=4)
        if rng.random()<.30:
            d.line((x,y,x+rng.randint(-6,6),y-rng.randint(3,10)),fill=green,width=2)
        if rng.random()<.04:
            d.ellipse((x-2,y-14,x+2,y-10),fill=gold)
    return im


def autumn_ledge(mode):
    """Amber edge with miniature pointed leaves, not star silhouettes."""
    im = Image.new("RGBA", (1920,70))
    d = ImageDraw.Draw(im)
    rng = random.Random(675)
    colors = ("#d99849","#ca724d","#d4ab65")
    for x in range(0,1920,4):
        y = 52 + int(2*math.sin(x/22))
        d.line((x,y,x+4,y),fill=("#af7349" if mode=="dark" else "#bd7e46"),width=3)
        if rng.random()<.14:
            d.polygon([(x-6,y-2),(x-2,y-9),(x+6,y-11),(x+4,y-4),(x,y-1)],fill=rng.choice(colors))
            d.line((x-6,y,x+3,y-9),fill="#8d522f",width=1)
    return im


def main():
    import json
    from build_themes import SEASONS as BASE, build_theme_css, strip_palette_extras, validate_theme
    from process_borders import make_ledge
    OUT.mkdir(exist_ok=True)
    sprites = Image.new("RGBA",(3840,3500))
    from build_themes import MASCOTS
    for name,row,_,_ in MASCOTS:
        with Image.open(ROOT/"assets"/"processed"/"mascots"/f"{name}.png") as strip:
            assert strip.size == (3840,192)
            sprites.paste(strip.convert("RGBA"),(0,row*192))
    with Image.open(ROOT/"assets"/"processed"/"pets"/"all-pets.png") as pets:
        assert pets.size == (3840,96)
        sprites.paste(pets.convert("RGBA"),(0,1920))
    for season,(original_id,name,kind) in SEASONS.items():
        tid = "w-winter-demo" if season == "winter" else "w-" + season
        cfg = dict(BASE[original_id],name=name,particle_kind=kind,side_art=False,action_fx=False,
                   frost_corners=False,drift_snow=False,falling_snow=(season=="winter"),
                   gentle_fall=kind)
        if season=="summer":
            cfg["dark"] = dict(cfg["dark"], particle_a="#f6db95", particle_b="#b6d5aa", particle_c="#ecd286")
            cfg["light"] = dict(cfg["light"], particle_a="#8d7131", particle_b="#518263", particle_c="#92773f")
        atlas=sprites.copy()
        if season == "winter":
            winter_raw = ROOT / "assets" / "raw" / "mascots-winter"
            winter_processed = ROOT / "assets" / "processed" / "mascots-winter"
            for mascot, row, _, _ in MASCOTS:
                if not (winter_raw / f"{mascot}.png").exists():
                    continue  # Keep the standard outfit when no winter sheet is supplied.
                with Image.open(winter_processed / f"{mascot}.png") as strip:
                    assert strip.size == (3840, 192)
                    atlas.paste(strip.convert("RGBA"), (0, row * 192))
        for i,mode in enumerate(("dark","light")):
            ledge = summer_ledge(mode) if season=="summer" else autumn_ledge(mode) if season=="autumn" else make_ledge(cfg["season_dir"], mode)
            atlas.paste(ledge,(i*1920,2030))
        webp=OUT/f"{tid}.webp"
        out=OUT/f"{tid}.json"
        atlas.save(webp,lossless=True,method=4)
        theme={"version":1,"name":name,"appearance":cfg["appearance"],"canvas":cfg["canvas"],"accent":cfg["accent"],
               "colors":strip_palette_extras(cfg["dark"]),
               "variants":{mode:strip_palette_extras(cfg[mode]) for mode in ("dark","light")},
               "css":build_theme_css(tid,cfg)}
        out.write_text(json.dumps(theme,indent=2)+"\n",encoding="utf-8")
        validate_theme(tid,theme,out,webp)

if __name__ == "__main__":
    main()
