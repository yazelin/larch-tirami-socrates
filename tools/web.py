#!/usr/bin/env python3
"""art/cg、art/ref 的 PNG → vn/local/cg/<id>.webp（1600 寬、250 KB 內；證物 900 寬）。只重做來源較新的。"""
import io;from pathlib import Path;from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/"vn/local/cg";O.mkdir(parents=True,exist_ok=True)
for p in sorted([*(R/"art/cg").glob("*.png"),*(R/"art/ref").glob("loc_*.png")]):
    o=O/(p.stem+".webp")
    if o.exists() and o.stat().st_mtime>p.stat().st_mtime: continue
    im=Image.open(p).convert("RGB");W=900 if p.stem.startswith("it_") else 1600
    if not p.stem.startswith("it_") and p.stem!="porridge_photo":
        w,h=im.size;th=round(w*9/16)
        if th<=h: im=im.crop((0,(h-th)//2,w,(h-th)//2+th))
        else: tw=round(h*16/9);im=im.crop(((w-tw)//2,0,(w-tw)//2+tw,h))
    if im.width>W: im=im.resize((W,round(im.height*W/im.width)),Image.LANCZOS)
    for q in (86,80,74,68,60,50,44,38):
        b=io.BytesIO();im.save(b,"WEBP",quality=q,method=6)
        if b.tell()<250_000: break
    o.write_bytes(b.getvalue());print(o.name,im.size,b.tell()//1024,"KB",q)
