#!/usr/bin/env python3
"""Deterministic original artwork for the Phuc Apps Windows theme collection.

The illustrations are rendered from geometric primitives and sampled curves.  No
external images, fonts, logos, or stock assets are used.  A 1920x1080 working
canvas is enlarged with Lanczos to produce smooth 3840x2160 desktop wallpapers.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
W, H = 1920, 1080
FINAL = (3840, 2160)

THEMES = [
    {
        "slug": "saigon-rainlight",
        "name": "Saigon Rainlight",
        "accent": "#72d8c5",
        "palette": ["#061b23", "#0b313b", "#176072", "#72d8c5", "#f2c98b"],
        "description": "Teal night city studies with monsoon rain, luminous windows and wet reflections.",
    },
    {
        "slug": "lotus-paper-garden",
        "name": "Lotus Paper Garden",
        "accent": "#586e50",
        "palette": ["#faf5eb", "#e8dfd0", "#b9c3aa", "#586e50", "#ad756d"],
        "description": "Ivory paper gardens drawn with sage lotus, seed pod and pond forms.",
    },
    {
        "slug": "indigo-orbit-lines",
        "name": "Indigo Orbit Lines",
        "accent": "#b9b2ff",
        "palette": ["#10142f", "#191d42", "#34315b", "#756fd1", "#b9b2ff"],
        "description": "Deep indigo orbital studies with restrained starlight and lavender geometry.",
    },
    {
        "slug": "terracotta-horizon",
        "name": "Terracotta Horizon",
        "accent": "#944e38",
        "palette": ["#faefe1", "#e3c3a4", "#d69670", "#944e38", "#55322b"],
        "description": "Warm horizon studies made from sun-washed dunes, mesas and clay strata.",
    },
    {
        "slug": "jade-bamboo-mist",
        "name": "Jade Bamboo Mist",
        "accent": "#b5d99c",
        "palette": ["#0c211e", "#122e29", "#294b3a", "#6d9274", "#b5d99c"],
        "description": "Layered jade mountain mist with original bamboo and quiet water scenes.",
    },
]


def rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def gradient(top: str, bottom: str, horizontal: tuple[str, float] | None = None) -> Image.Image:
    a = np.array(rgb(top), dtype=np.float32)
    b = np.array(rgb(bottom), dtype=np.float32)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    arr = a[None, None, :] * (1 - y) + b[None, None, :] * y
    arr = np.repeat(arr, W, axis=1)
    if horizontal:
        c = np.array(rgb(horizontal[0]), dtype=np.float32)
        strength = horizontal[1]
        x = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
        arr = arr * (1 - x * strength) + c[None, None, :] * (x * strength)
    return Image.fromarray(np.uint8(np.clip(arr, 0, 255)), "RGB").convert("RGBA")


def paper_texture(image: Image.Image, seed: int, amount: float = 6.0) -> Image.Image:
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, amount, (H, W, 1)).astype(np.float32)
    base = np.asarray(image.convert("RGB"), dtype=np.float32)
    base += noise
    return Image.fromarray(np.uint8(np.clip(base, 0, 255)), "RGB").convert("RGBA")


def glow(image: Image.Image, xy: tuple[int, int], radius: int, color: str, alpha: int) -> None:
    layer = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(layer)
    x, y = xy
    d.ellipse((x - radius // 5, y - radius // 5, x + radius // 5, y + radius // 5), fill=rgb(color) + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius // 2))
    image.alpha_composite(layer)


def curve_points(x0: int, x1: int, base: float, amp: float, freq: float, phase: float, n: int = 120):
    xs = np.linspace(x0, x1, n)
    return [(int(x), int(base + amp * math.sin(phase + freq * (x - x0) / max(1, x1 - x0)))) for x in xs]


def smooth_layer(draw: ImageDraw.ImageDraw, base: int, amp: int, color, phase: float, freq: float = 4.0, x0: int = 0):
    # Landscape strata must enter naturally from the canvas edge.  Earlier
    # studies intentionally delayed some layers with x0, but that creates a
    # visible vertical seam on wide desktops; taper the phase instead while
    # keeping the layer continuous across the full width.
    pts = curve_points(0, W, base, amp, freq, phase)
    draw.polygon([(0, H), *pts, (W, H)], fill=color)


def polyline(draw: ImageDraw.ImageDraw, pts, fill, width=3):
    draw.line(pts, fill=fill, width=width, joint="curve")


def rain_layer(seed: int, density: int, x_min: int = 520) -> Image.Image:
    rng = np.random.default_rng(seed)
    layer = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(layer)
    for _ in range(density):
        x = int(rng.integers(x_min, W + 100))
        y = int(rng.integers(-100, H))
        length = int(rng.integers(22, 75))
        alpha = int(rng.integers(20, 85))
        d.line((x, y, x - length * 0.18, y + length), fill=(178, 236, 232, alpha), width=int(rng.integers(1, 3)))
    return layer.filter(ImageFilter.GaussianBlur(0.35))


def building(draw, x, ground, w, h, color, rng, windows=True, roof="flat"):
    y = ground - h
    if roof == "step":
        draw.polygon([(x, ground), (x, y + 25), (x + w * 0.22, y + 25), (x + w * 0.22, y), (x + w * 0.8, y), (x + w * 0.8, y + 16), (x + w, y + 16), (x + w, ground)], fill=color)
    else:
        draw.rectangle((x, y, x + w, ground), fill=color)
    if windows:
        wx, wy = max(10, w // 7), 18
        for ix in range(x + 10, x + w - 5, wx):
            for iy in range(int(y + 18), ground - 15, wy):
                if rng.random() < 0.34:
                    col = (102, 214, 203, int(rng.integers(70, 150))) if rng.random() < 0.72 else (247, 199, 127, int(rng.integers(75, 150)))
                    draw.rectangle((ix, iy, ix + max(2, wx // 5), iy + 4), fill=col)


def draw_saigon(index: int) -> Image.Image:
    rng = np.random.default_rng(6100 + index)
    variants = [
        ("#061821", "#0b3440", "#176070"),
        ("#071a22", "#123a42", "#4a6e69"),
        ("#07161d", "#10343e", "#7e4752"),
        ("#061820", "#123c46", "#27616c"),
    ]
    top, bottom, light = variants[index]
    im = gradient(top, bottom, ("#174956", 0.22))
    glow(im, (1510, 310 if index != 3 else 250), 520, light, 150)
    scene = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(scene)

    if index == 0:  # river skyline and long reflections
        ground = 622
        d.rectangle((0, ground, W, H), fill=(5, 27, 34, 125))
        x = 850
        while x < W:
            bw = int(rng.integers(58, 120)); bh = int(rng.integers(135, 360))
            building(d, x, ground, bw, bh, (5, 27, 35, 245), rng, True, "step")
            x += bw + int(rng.integers(8, 23))
        building(d, 1475, ground, 86, 455, (4, 24, 31, 255), rng, True, "step")
        d.polygon([(1513, 167), (1520, 100), (1528, 167)], fill=(91, 209, 200, 170))
        for x in range(900, 1900, 18):
            if rng.random() < 0.58:
                y0 = int(ground + rng.integers(15, 80)); length = int(rng.integers(90, 390))
                col = (76, 197, 193, int(rng.integers(18, 58))) if rng.random() < .75 else (242, 178, 111, 48)
                d.rectangle((x, y0, x + int(rng.integers(2, 7)), min(H, y0 + length)), fill=col)
        for y in range(670, H, 45):
            d.line((680, y, W, y + int(rng.integers(-8, 8))), fill=(99, 180, 179, 18), width=2)
    elif index == 1:  # elevated bridge at blue hour
        ground = 710
        x = 1030
        while x < W:
            bw = int(rng.integers(50, 105)); bh = int(rng.integers(120, 280))
            building(d, x, ground, bw, bh, (7, 31, 37, 225), rng, True)
            x += bw + int(rng.integers(6, 20))
        d.polygon([(690, 785), (1920, 575), (1920, 665), (720, 845)], fill=(8, 28, 33, 255))
        d.line((690, 775, 1920, 565), fill=(111, 200, 188, 80), width=5)
        for x in [940, 1230, 1510, 1770]:
            y = int(785 - (x - 690) * 210 / 1230)
            d.rectangle((x, y, x + 15, H), fill=(7, 27, 31, 235))
        for t in np.linspace(0.12, .92, 9):
            x = int(690 + 1230*t); y = int(785 - 210*t)
            d.ellipse((x-8,y-10,x+8,y+6), fill=(240,196,124,190))
        d.polygon([(770, H), (1405, 640), (1690, 640), (1915, H)], fill=(5, 24, 29, 190))
        for k in range(16):
            x = int(1040 + k*52); d.line((x, 760, x + 90, H), fill=(99,194,184,20), width=4)
    elif index == 2:  # wet street vanishing toward a lantern district
        horizon = 505; van = (1490, horizon)
        d.polygon([(540,H), van, (1920,H)], fill=(7, 29, 34, 205))
        d.polygon([(950,H), van, (1290,550), (1150,H)], fill=(10,38,45,170))
        d.polygon([(1690,H), van, (1720,540), (1920,650), (1920,H)], fill=(5,22,28,235))
        for x, w, h in [(1250,120,300),(1390,80,250),(1570,130,390),(1740,170,470)]:
            building(d,x,650,w,h,(5,25,31,240),rng,True,"step")
        for k, col in enumerate([(102,224,208,75),(229,111,120,65),(242,183,114,60)]):
            x = 1370 + k*170
            d.ellipse((x, 430+k*20, x+20, 450+k*20), fill=col)
            d.polygon([(x+8,455+k*20),(x-90,H),(x+120,H)], fill=col[:-1]+(18,))
        for t in np.linspace(.1,.9,9):
            x=int(540+(1490-540)*t); y=int(H+(horizon-H)*t)
            d.line((x,y,1910-(420*t),y), fill=(141,219,211,20), width=2)
    else:  # river bridge and mist bands
        horizon = 610
        d.rectangle((0,horizon,W,H), fill=(5,28,35,135))
        x=1040
        while x<W:
            bw=int(rng.integers(45,95)); bh=int(rng.integers(90,230))
            building(d,x,horizon,bw,bh,(6,31,38,220),rng,True)
            x += bw+int(rng.integers(8,18))
        # cable-stayed bridge as a clean silhouette
        d.polygon([(1080,650),(1100,310),(1125,650)], fill=(7,29,34,245))
        d.line((700,690,1920,640), fill=(8,26,31,255), width=22)
        for x in range(720,1900,70):
            y=int(690-(x-700)*50/1220)
            d.line((1112,340,x,y), fill=(112,191,187,70), width=2)
        for x in range(760,1900,120):
            y=int(690-(x-700)*50/1220); d.ellipse((x-5,y-7,x+5,y+3),fill=(240,198,130,160))
        for x in range(820,1880,24):
            if rng.random()<.5:
                d.rectangle((x,710,x+3,int(rng.integers(800,1050))),fill=(83,186,182,int(rng.integers(20,55))))
        mist=Image.new("RGBA",(W,H)); md=ImageDraw.Draw(mist)
        md.rectangle((400,500,W,760),fill=(113,199,195,30)); mist=mist.filter(ImageFilter.GaussianBlur(55)); scene.alpha_composite(mist)

    im.alpha_composite(scene)
    im.alpha_composite(rain_layer(6300 + index, 380 if index != 2 else 520))
    return paper_texture(im, 6400 + index, 1.5)


def petal(cx, cy, rx, ry, angle_deg, steps=32):
    angle=math.radians(angle_deg); pts=[]
    for t in np.linspace(0,2*math.pi,steps):
        # tapered petal: pointed at both ends along local y axis
        x=rx*math.sin(t)*(.55+.45*abs(math.sin(t)))
        y=ry*math.cos(t)
        pts.append((cx+x*math.cos(angle)-y*math.sin(angle), cy+x*math.sin(angle)+y*math.cos(angle)))
    return pts


def lotus(draw, cx, cy, size, line, fill=(255,255,255,25), seed=0):
    for ang, dx, dy, s in [(-38,-.23,.05,.78),(38,.23,.05,.78),(-20,-.12,-.04,.92),(20,.12,-.04,.92),(0,0,-.14,1.0)]:
        pts=petal(cx+dx*size,cy+dy*size,size*.24*s,size*.55*s,ang)
        draw.polygon(pts,fill=fill); draw.line(pts+[pts[0]],fill=line,width=max(2,int(size*.018)),joint="curve")
    draw.arc((cx-size*.55,cy-size*.05,cx+size*.55,cy+size*.5),15,165,fill=line,width=max(2,int(size*.016)))


def leaf(draw, cx, cy, length, angle, color, fill):
    a=math.radians(angle); nx=-math.sin(a); ny=math.cos(a); ux=math.cos(a); uy=math.sin(a)
    p0=(cx-length*.5*ux,cy-length*.5*uy); p1=(cx+length*.5*ux,cy+length*.5*uy)
    pts=[p0,(cx+nx*length*.25,cy+ny*length*.25),p1,(cx-nx*length*.25,cy-ny*length*.25)]
    draw.polygon(pts,fill=fill); draw.line(pts+[p0],fill=color,width=max(2,int(length*.015)),joint="curve"); draw.line((p0,p1),fill=color,width=max(1,int(length*.01)))


def draw_lotus(index: int) -> Image.Image:
    im=paper_texture(gradient("#fffaf1","#e9e2d5",("#dce3d5",.25)),7100+index,4.0)
    glow(im,(1490,350),520,"#f5d9c7",80)
    layer=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(layer)
    sage=(74,99,75,210); pale=(116,139,111,90); rose=(166,100,102,125)
    if index==0:  # three large flowers, ascending
        for cx,cy,s in [(1520,730,320),(1750,390,210),(1150,870,180)]:
            d.line((cx,cy+50,cx-30,H),fill=pale,width=7)
            lotus(d,cx,cy,s,sage,(255,250,241,120))
        leaf(d,1330,865,300,-12,sage,(118,145,112,45)); leaf(d,1690,820,340,22,sage,(118,145,112,38))
        for r in [145,190,240]: d.arc((1460-r,670-r/3,1460+r,670+r/3),5,165,fill=(94,122,92,45),width=3)
    elif index==1:  # pond horizon and floating pads
        for y,a in [(690,55),(745,38),(820,25)]:
            d.line(curve_points(620,W,y,8,8,index+y),fill=(92,121,93,a),width=3)
        for cx,cy,rx in [(1120,810,210),(1500,745,260),(1810,900,190),(1390,960,170)]:
            d.ellipse((cx-rx,cy-rx*.24,cx+rx,cy+rx*.24),fill=(102,132,101,38),outline=(82,111,84,120),width=3)
            d.polygon([(cx,cy),(cx+rx*.95,cy-rx*.04),(cx+rx*.45,cy+rx*.1)],fill=(235,229,216,210))
        lotus(d,1510,610,250,sage,(255,250,241,145)); d.line((1510,660,1490,750),fill=sage,width=5)
        lotus(d,1100,690,145,rose,(255,250,241,95)); d.line((1100,730,1120,810),fill=pale,width=4)
    elif index==2:  # seedpod botanical study
        for cx,base,h,bend in [(1220,1030,680,-70),(1510,1030,820,40),(1780,1030,610,-55)]:
            pts=[]
            for t in np.linspace(0,1,45): pts.append((cx+bend*math.sin(t*math.pi/2),base-h*t))
            d.line(pts,fill=sage,width=7)
            top=pts[-1]
            d.ellipse((top[0]-48,top[1]-32,top[0]+48,top[1]+30),fill=(103,128,94,55),outline=sage,width=4)
            for a in np.linspace(0,2*math.pi,7,endpoint=False):
                x=top[0]+25*math.cos(a); y=top[1]+14*math.sin(a); d.ellipse((x-4,y-4,x+4,y+4),fill=sage)
            leaf(d,cx-20,base-h*.43,220,-25 if bend<0 else 25,sage,(105,137,102,35))
        lotus(d,1740,790,170,rose,(255,250,241,80))
    else:  # layered paper-cut bloom and circular garden frame
        for r,col,w in [(390,(74,99,75,55),5),(330,(116,139,111,55),3),(265,(166,100,102,45),3)]:
            d.arc((1420-r,540-r,1420+r,540+r),-80,225,fill=col,width=w)
        for j,(cx,cy,s) in enumerate([(1430,670,380),(1740,800,210),(1170,860,170)]):
            shadow=petal(cx+15,cy+20,s*.3,s*.55,0)
            d.polygon(shadow,fill=(70,80,65,22))
            lotus(d,cx,cy,s,sage if j==0 else rose,(252,247,236,220))
        for ang in range(-70,220,36):
            a=math.radians(ang); leaf(d,1420+410*math.cos(a),540+410*math.sin(a),120,ang+15,sage,(99,133,99,28))
    im.alpha_composite(layer)
    return im


def stars(draw, rng, n=100, xmin=650):
    for _ in range(n):
        x=int(rng.integers(xmin,W)); y=int(rng.integers(40,H-80)); r=float(rng.choice([1,1,1,1.5,2.2]))
        a=int(rng.integers(45,150)); draw.ellipse((x-r,y-r,x+r,y+r),fill=(211,216,255,a))


def draw_indigo(index: int) -> Image.Image:
    rng=np.random.default_rng(8100+index)
    im=gradient("#090d25","#22244a",("#3d356c",.22)); glow(im,(1500,470),650,"#7269c7",110)
    layer=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(layer); stars(d,rng,95+index*15)
    lavender=(185,178,255,150); faint=(142,135,229,70); silver=(225,229,255,110)
    if index==0:  # ringed planet
        d.ellipse((1250,230,1810,790),fill=(31,32,73,255),outline=lavender,width=4)
        glow(layer,(1500,430),280,"#7169c6",100)
        d.arc((1000,350,2020,680),8,172,fill=silver,width=10); d.arc((1000,350,2020,680),188,352,fill=(101,95,181,130),width=5)
        d.arc((1110,390,1900,630),10,170,fill=(185,178,255,65),width=3)
        d.ellipse((1580,330,1640,390),fill=(189,181,255,50)); d.ellipse((1370,570,1435,625),fill=(9,12,39,90))
    elif index==1:  # orbital instrument, multiple eccentric tracks
        center=(1510,540)
        d.ellipse((1430,460,1590,620),fill=(89,83,159,160),outline=silver,width=3)
        for j,(rx,ry,rot) in enumerate([(510,150,0),(420,260,0),(300,410,0),(560,390,0)]):
            box=(center[0]-rx,center[1]-ry,center[0]+rx,center[1]+ry)
            d.ellipse(box,outline=(174,166,246,50+j*15),width=2+j%2)
            a=.35+j*1.45; x=center[0]+rx*math.cos(a); y=center[1]+ry*math.sin(a)
            d.ellipse((x-8,y-8,x+8,y+8),fill=(220,217,255,170))
        for r in range(120,620,90): d.arc((center[0]-r,center[1]-r,center[0]+r,center[1]+r),205,320,fill=(122,115,215,28),width=2)
    elif index==2:  # eclipse and constellation sweep
        glow(im,(1540,430),520,"#857ade",130)
        d.ellipse((1270,160,1810,700),fill=(8,12,37,255),outline=(189,182,255,105),width=5)
        d.arc((1185,75,1895,785),-65,65,fill=(232,231,255,210),width=12)
        pts=[(970,780),(1110,670),(1260,760),(1440,620),(1630,730),(1810,570)]
        d.line(pts,fill=(179,173,248,65),width=2)
        for x,y in pts: d.ellipse((x-5,y-5,x+5,y+5),fill=(223,224,255,170))
        for k in range(6): d.arc((900-k*30,380-k*16,1900+k*45,1080+k*30),195,350,fill=(134,126,229,35),width=2)
    else:  # spiral orbital field / nebula
        center=(1530,550)
        glow(im,center,590,"#5f58b3",125)
        for arm in range(5):
            pts=[]
            for t in np.linspace(.3,6.8,180):
                r=36+68*t; a=t+arm*2*math.pi/5
                pts.append((center[0]+r*math.cos(a),center[1]+r*.55*math.sin(a)))
            d.line(pts,fill=(155+arm*8,148+arm*7,238,42+arm*11),width=2+arm%2)
        for _ in range(55):
            a=rng.uniform(0,2*math.pi); r=rng.uniform(50,500); x=center[0]+r*math.cos(a); y=center[1]+r*.55*math.sin(a)
            rad=rng.uniform(1,4); d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=(207,202,255,int(rng.integers(60,170))))
        d.ellipse((1465,485,1595,615),fill=(15,17,50,235),outline=lavender,width=3)
    im.alpha_composite(layer)
    return paper_texture(im,8200+index,1.2)


def draw_terracotta(index: int) -> Image.Image:
    variants=[("#fae9d4","#dfab82"),("#f8e4ce","#c98563"),("#f7dec4","#d59670"),("#f9ead9","#d5a077")]
    im=paper_texture(gradient(*variants[index],("#b75f48",.12)),9100+index,2.2)
    layer=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(layer)
    if index==0:  # classic dune sunset
        d.ellipse((1460,180,1710,430),fill=(151,72,51,180))
        smooth_layer(d,690,80,(211,150,110,255),1.0,4.4,400)
        smooth_layer(d,785,120,(181,101,73,255),3.0,4.9,250)
        smooth_layer(d,900,150,(132,70,55,255),5.3,5.6,150)
        smooth_layer(d,1010,105,(77,45,40,255),2.2,4.0,420)
        d.line(curve_points(820,W,780,120,4.9,3.0),fill=(244,194,150,50),width=5)
    elif index==1:  # canyon arch / strata
        d.ellipse((1570,170,1785,385),fill=(175,91,61,150))
        for y,col,amp in [(650,(208,141,101,255),38),(730,(181,106,76,255),50),(820,(145,78,59,255),70),(930,(94,52,45,255),85)]:
            smooth_layer(d,y,amp,col,y/90,3.2,500)
        # foreground natural arch on right
        d.polygon([(1260,H),(1280,610),(1360,430),(1510,360),(1770,405),(1920,570),(1920,H)],fill=(104,54,45,255))
        d.ellipse((1430,525,1810,980),fill=(189,117,82,255))
        d.rectangle((1430,750,1810,H),fill=(189,117,82,255))
        d.ellipse((1485,570,1765,950),fill=(229,172,127,255))
        d.rectangle((1485,760,1765,H),fill=(229,172,127,255))
        for y in [505,550,600,650]: d.arc((1320,y,1900,y+280),190,342,fill=(226,155,109,45),width=4)
    elif index==2:  # abstract aerial dune ribbons
        colors=[(232,186,143,255),(211,146,105,255),(178,99,74,255),(126,65,53,255)]
        for j,col in enumerate(colors):
            pts=[]
            for t in np.linspace(0,1,110):
                x=720+t*1320; y=260+j*190+150*math.sin(t*4.1+j*.9)+120*t
                pts.append((x,y))
            lower=[(x,y+220+55*math.sin(x/240+j)) for x,y in reversed(pts)]
            d.polygon(pts+lower,fill=col)
            d.line(pts,fill=(255,224,189,70),width=5)
        d.ellipse((1580,120,1785,325),fill=(151,72,51,130))
    else:  # mesas and grass in low sun
        d.ellipse((1370,220,1610,460),fill=(160,74,51,170))
        d.polygon([(850,720),(1100,680),(1170,530),(1450,520),(1510,690),(1710,720),(1920,750),(1920,H),(700,H)],fill=(174,102,74,255))
        d.polygon([(1165,530),(1450,520),(1430,555),(1190,565)],fill=(231,167,122,100))
        smooth_layer(d,820,55,(131,70,57,255),1.7,5.4,400)
        smooth_layer(d,960,85,(74,45,40,255),4.2,4.2,500)
        for x in range(950,1920,36):
            h=35+30*abs(math.sin(x*.037)); d.line((x,1000,x-9,1000-h),fill=(72,48,40,150),width=3)
    im.alpha_composite(layer)
    return im


def bamboo(draw, x, base, height, width, color, lean=0, leaves=True, seed=0):
    rng=np.random.default_rng(seed); topx=x+lean
    draw.line((x,base,topx,base-height),fill=color,width=width)
    for t in np.linspace(.12,.9,7):
        xx=x+lean*t; yy=base-height*t
        draw.line((xx-width*.55,yy,xx+width*.55,yy),fill=(160,196,145,color[3] if len(color)>3 else 180),width=max(2,width//6))
        if leaves and rng.random()<.82:
            side=-1 if rng.random()<.5 else 1; branch=70+rng.integers(0,60)
            ex=xx+side*branch; ey=yy-rng.integers(20,85)
            draw.line((xx,yy,ex,ey),fill=color,width=max(2,width//5))
            for k in range(2,5):
                lx=xx+(ex-xx)*k/5; ly=yy+(ey-yy)*k/5
                leaf(draw,lx,ly,65+rng.integers(0,30),-20 if side>0 else 200,color,(91,133,87,95))


def mountain(draw, base, peakx, peaky, color, seed):
    rng=np.random.default_rng(seed); pts=[]
    xs=np.linspace(0,W,110)
    for x in xs:
        y=base-(base-peaky)*math.exp(-((x-peakx)/(250+rng.uniform(-15,15)))**2)
        y += 15*math.sin(x/75+seed)
        pts.append((int(x),int(y)))
    draw.polygon(pts+[(W,H),(0,H)],fill=color)


def mist_band(width=80, alpha=60):
    layer=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(layer)
    d.rectangle((350,430,W,760),fill=(206,230,205,alpha))
    return layer.filter(ImageFilter.GaussianBlur(width))


def draw_jade(index: int) -> Image.Image:
    im=gradient("#0a211f","#365c49",("#6d8b71",.18)); glow(im,(1480,320),600,"#b5d99c",100)
    scene=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(scene)
    if index==0:  # bamboo grove framing mist mountain
        mountain(d,800,1500,310,(55,91,71,170),1); mountain(d,880,1260,470,(36,75,60,220),2)
        scene.alpha_composite(mist_band(65,48))
        d=ImageDraw.Draw(scene)
        for j,(x,h,w,l) in enumerate([(1260,930,34,-70),(1430,1050,42,55),(1620,970,30,-35),(1810,1100,46,70)]):
            bamboo(d,x,H,h,w,(16,53,42,235),l,True,101+j)
    elif index==1:  # layered valley, sparse bamboo
        mountain(d,690,1680,260,(93,128,98,105),3); mountain(d,780,1350,390,(54,91,71,150),4); mountain(d,900,1650,520,(29,67,53,225),5)
        scene.alpha_composite(mist_band(90,65)); d=ImageDraw.Draw(scene)
        d.polygon([(720,H),(1080,760),(1320,820),(1550,700),(1920,850),(1920,H)],fill=(16,49,40,230))
        bamboo(d,1780,H,780,28,(18,57,44,220),-45,True,111)
        bamboo(d,1880,H,980,36,(12,46,37,235),35,True,112)
    elif index==2:  # moonlit bamboo silhouettes
        glow(im,(1530,300),420,"#d6e4c5",135)
        d.ellipse((1370,140,1690,460),fill=(202,220,185,115),outline=(217,232,203,120),width=3)
        mountain(d,790,1250,410,(43,77,61,140),6); mountain(d,900,1650,530,(22,57,46,235),7)
        scene.alpha_composite(mist_band(75,42)); d=ImageDraw.Draw(scene)
        for j,(x,h,w,l) in enumerate([(1180,820,27,60),(1360,1040,36,-50),(1590,900,30,45),(1780,1080,40,-65)]):
            bamboo(d,x,H,h,w,(10,43,35,240),l,True,121+j)
    else:  # reflective terraces and bamboo edge
        mountain(d,660,1580,260,(79,113,87,115),8); mountain(d,770,1230,420,(39,80,63,190),9)
        scene.alpha_composite(mist_band(80,50)); d=ImageDraw.Draw(scene)
        for y in [720,790,865,950]:
            pts=curve_points(0,W,y,28,5.2,y/80)
            d.line(pts,fill=(167,204,157,95),width=5)
            d.polygon(pts+[(W,min(H,y+95)),(0,min(H,y+100))],fill=(32,78,61,80))
        for j,(x,h,w,l) in enumerate([(1680,900,32,-65),(1815,1080,44,35)]):
            bamboo(d,x,H,h,w,(12,48,38,245),l,True,131+j)
        for x in range(1050,1650,35):
            d.line((x,900,x-10,840),fill=(46,92,64,100),width=3)
    im.alpha_composite(scene)
    return paper_texture(im,10100+index,1.3)


RENDERERS = {
    "saigon-rainlight": draw_saigon,
    "lotus-paper-garden": draw_lotus,
    "indigo-orbit-lines": draw_indigo,
    "terracotta-horizon": draw_terracotta,
    "jade-bamboo-mist": draw_jade,
}


def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()


def make_contact(theme_dir: Path, files: list[Path], title_slug: str) -> Path:
    canvas=Image.new("RGB",(1600,900),rgb("#11161b"))
    positions=[(0,0),(800,0),(0,450),(800,450)]
    for path,pos in zip(files,positions):
        with Image.open(path) as src:
            thumb=src.convert("RGB").resize((800,450),Image.Resampling.LANCZOS)
        canvas.paste(thumb,pos)
    out=theme_dir/"previews"/f"{title_slug}-contact-sheet.jpg"
    out.parent.mkdir(parents=True,exist_ok=True)
    canvas.save(out,"JPEG",quality=92,subsampling=0,optimize=True,progressive=True)
    return out


def render_theme(theme: dict) -> dict:
    slug=theme["slug"]; out_dir=ROOT/slug; wall_dir=out_dir/"wallpapers"; wall_dir.mkdir(parents=True,exist_ok=True)
    files=[]
    for index in range(4):
        working=RENDERERS[slug](index).convert("RGB")
        final=working.resize(FINAL,Image.Resampling.LANCZOS)
        path=wall_dir/f"{slug}-{index+1:02d}.jpg"
        final.save(path,"JPEG",quality=94,subsampling=0,optimize=True,progressive=True,dpi=(96,96))
        files.append(path)
    preview=make_contact(out_dir,files,slug)
    item={k:theme[k] for k in ("name","slug","accent","palette","description")}
    item["wallpapers"]=[str(p.relative_to(ROOT)) for p in files]
    item["preview"]=str(preview.relative_to(ROOT))
    item["dimensions"]={"width":FINAL[0],"height":FINAL[1]}
    item["files"]=[{"path":str(p.relative_to(ROOT)),"sha256":sha256(p),"bytes":p.stat().st_size} for p in files]
    item["preview_sha256"]=sha256(preview)
    return item


def main() -> None:
    parser=argparse.ArgumentParser(); parser.add_argument("--theme",choices=[t["slug"] for t in THEMES]); args=parser.parse_args()
    selected=[t for t in THEMES if not args.theme or t["slug"]==args.theme]
    rendered=[render_theme(t) for t in selected]
    catalog_path=ROOT/"catalog.json"
    if args.theme and catalog_path.exists():
        old=json.loads(catalog_path.read_text())
        existing = old if isinstance(old, list) else old.get("themes", [])
        by_slug={t["slug"]:t for t in existing}
        by_slug.update({t["slug"]:t for t in rendered})
        rendered=[by_slug[t["slug"]] for t in THEMES if t["slug"] in by_slug]
    # Keep the root schema as a simple list so packaging tools can iterate it
    # directly. Provenance, dimensions, palette and hashes live on each item.
    for item in rendered:
        item["source"]="tools/art.py"
        item["artwork"]="Original procedural illustration; no external assets."
        item["format"]="JPEG, 3840x2160, sRGB"
    catalog_path.write_text(json.dumps(rendered,indent=2)+"\n")
    print(json.dumps({"rendered":[t["slug"] for t in selected],"catalog":str(catalog_path)},indent=2))


if __name__=="__main__":
    main()
