#!/usr/bin/env python3
"""Build original geometric winter demo artwork, without external images."""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

OUT = Path(__file__).resolve().parents[1] / "themes"
COLORS = ('#dca1fd','#eaa26a','#81c9bd','#e58dc0','#83bfff','#e9926f','#a896f1','#ded4ce','#81c7c7','#e2a8e7')
INK = "#26304b"
CREAM = "#fff3de"

def fox(color, frame):
    im = Image.new("RGBA", (192,192))
    d = ImageDraw.Draw(im)
    typing = frame >= 16
    hop = (-8, -14, -8, 0)[frame % 4] if 12 <= frame < 16 else (-3,0,-2,0)[frame % 4]
    y = (10 if typing else 0) + hop
    d.ellipse((26,157,165,178),fill=(34,50,82,70))
    d.ellipse((109,111+y,178,164+y), fill=color,outline=INK,width=4)
    d.ellipse((138,117+y,175,149+y), fill=CREAM)
    d.rounded_rectangle((53,99+y,133,170+y),radius=29,fill=color,outline=INK,width=4)
    d.polygon([(43,78+y),(48,30+y),(79,56+y),(107,54+y),(135,29+y),(144,80+y)],fill=color,outline=INK,width=4)
    d.polygon([(54,43+y),(55,68+y),(70,56+y)],fill=CREAM)
    d.polygon([(128,43+y),(130,68+y),(115,56+y)],fill=CREAM)
    d.ellipse((41,53+y,145,129+y),fill=color,outline=INK,width=4)
    d.ellipse((56,78+y,130,124+y),fill=CREAM)
    for x in (74,111):
        if frame % 4 == 3:
            d.line((x-4,89+y,x+4,89+y),fill=INK,width=3)
        else:
            d.ellipse((x-4,84+y,x+4,95+y),fill=INK)
    d.polygon([(88,97+y),(98,97+y),(93,102+y)],fill=INK)
    d.arc((85,98+y,101,110+y),0,180,fill=INK,width=2)
    d.rounded_rectangle((54,122+y,130,135+y),radius=6,fill="#46638c",outline=INK,width=2)
    d.rounded_rectangle((103,125+y,118,153+y),radius=4,fill="#587ca8")
    if typing:
        d.polygon([(94,137+y),(154,137+y),(146,164+y),(87,164+y)],fill="#abbcd7",outline=INK,width=3)
        d.rounded_rectangle((83,163+y,150,168+y),radius=2,fill=INK)
        d.ellipse((118,147+y,125,154+y),fill="#f7fcff")
    else:
        step = (3,-2,-4,1)[frame % 4] if 4 <= frame < 12 else 0
        d.ellipse((56,157+y+step,85,172+y+step),fill=CREAM,outline=INK,width=3)
        d.ellipse((99,157+y-step,128,172+y-step),fill=CREAM,outline=INK,width=3)
    return ImageOps.mirror(im) if 8 <= frame < 12 else im

def companion(color, frame):
    im=Image.new("RGBA",(96,96)); d=ImageDraw.Draw(im)
    cy=44+(-3,0,3,0)[frame]
    pts=[(48+math.sin(i*math.pi/5)*(34 if i%2==0 else 20),cy-math.cos(i*math.pi/5)*(34 if i%2==0 else 20)) for i in range(10)]
    d.polygon(pts,fill=color,outline=INK,width=4)
    for x in (41,54): d.ellipse((x-2,cy-2,x+2,cy+3),fill=INK)
    d.arc((43,cy+3,53,cy+11),0,180,fill=INK,width=2)
    return im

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
    for row,color in enumerate(COLORS):
        for frame in range(20):
            sprites.paste(fox(color,frame),(frame*192,row*192))
        for frame in range(4):
            sprites.paste(companion(color,frame),((row*4+frame)*96,1920))
    for season,(original_id,name,kind) in SEASONS.items():
        tid = "w-winter-demo" if season == "winter" else "w-" + season
        cfg = dict(BASE[original_id],name=name,particle_kind=kind,side_art=False,action_fx=False,
                   frost_corners=False,drift_snow=False,falling_snow=(season=="winter"),
                   gentle_fall=kind)
        if season=="summer":
            cfg["dark"] = dict(cfg["dark"], particle_a="#f6db95", particle_b="#b6d5aa", particle_c="#ecd286")
            cfg["light"] = dict(cfg["light"], particle_a="#8d7131", particle_b="#518263", particle_c="#92773f")
        atlas=sprites.copy()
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
