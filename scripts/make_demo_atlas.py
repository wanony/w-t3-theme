#!/usr/bin/env python3
"""Build original geometric winter demo artwork, without external images."""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from process_borders import draw_snow_ledge, generate_fx_strips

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

def border(light, right):
    w,h=640,1400
    im=Image.new("RGBA",(w,h)); d=ImageDraw.Draw(im)
    rng=random.Random(921 if right else 711)
    colors=("#345c61","#497772","#70958c") if not light else ("#5f9088","#84b0a1","#a4c7b9")
    for x,y,s in [(-66,60,205),(16,370,180),(-85,699,201),(-55,1045,163)]:
        for dy in (0,90,175):
            for _ in range(35):
                u=rng.uniform(-.45,1.3); v=rng.uniform(-.2,.9)
                tx=x+u*s; ty=y+dy+v*s
                d.line([(x-30,y+dy-22),(tx,ty)],fill=rng.choice(colors),width=rng.randrange(6,15))
                d.line([(tx,ty),(tx+23,ty-10)],fill=colors[2],width=5)
    for x,y,r,col in ((230,200,39,"#d4b28b"),(136,590,26,"#b9798a"),(184,891,32,"#bba5d6")):
        d.line((x,y-110,x,y-r),fill="#9b866f",width=4)
        d.rounded_rectangle((x-9,y-r-10,x+9,y-r+8),radius=3,fill="#c9af87")
        d.ellipse((x-r,y-r,x+r,y+r),fill=col,outline="#8d7783",width=4)
        d.arc((x-r+8,y-r+8,x+r-8,y+r-8),190,285,fill="#fff2d6",width=6)
    for _ in range(68):
        x=rng.randint(8,380); y=rng.randint(10,h-20); r=rng.randint(2,8)
        d.ellipse((x-r,y-r,x+r,y+r),fill=(235,229,206,rng.randint(100,230)))
    return ImageOps.mirror(im) if right else im

def main():
    atlas = Image.new("RGBA",(3840,3500))
    for row,color in enumerate(COLORS):
        for frame in range(20):
            atlas.paste(fox(color,frame),(frame*192,row*192))
        for frame in range(4):
            atlas.paste(companion(color,frame),((row*4+frame)*96,1920))
    for idx in range(4):
        atlas.paste(border(idx>=2,idx%2),(idx*640,2100))
    for i,mode in enumerate(("dark","light")):
        atlas.paste(draw_snow_ledge(mode),(i*1920,2030))
    for i,strip in enumerate(generate_fx_strips("winter-xmas")):
        atlas.paste(strip,(2560,2100+192*i))
    atlas.save(OUT/"w-winter-demo.webp",lossless=True,method=4)

if __name__ == "__main__":
    main()
