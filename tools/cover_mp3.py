# -*- coding: utf-8 -*-
"""把曲子出場的 CG 裁成正方形嵌進 mp3 當封面，並寫曲名標籤；音訊原樣複製。用法：python3 tools/cover_mp3.py"""
import os, subprocess, tempfile
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = f"{R}/vn/local/audio"
M = {"shop": ("招牌少一個蘇", "su_think", .7), "night": ("半夜的鹹粥", "porridge", .35), "dawn": ("雨停以後", "dawn", .4), "think": ("再問一次", "su_slip", .7), "truth": ("剛剛好", "ending_shop", .35)}
for k, (t, cg, cx) in M.items():
    im = Image.open(f"{R}/art/cg/{cg}.png").convert("RGB"); s = im.height; x = min(max(0, int(im.width * cx - s / 2)), im.width - s)
    with tempfile.TemporaryDirectory() as d:
        im.crop((x, 0, x + s, s)).resize((800, 800), Image.LANCZOS).save(d + "/c.jpg", quality=88)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{A}/bgm-{k}.mp3", "-i", d + "/c.jpg", "-map", "0:a", "-map", "1:v", "-c", "copy", "-id3v2_version", "3", "-metadata", "title=" + t, "-metadata", "album=提拉米蘇格拉底 原聲", "-disposition:v", "attached_pic", d + "/o.mp3"], check=True)
        os.replace(d + "/o.mp3", f"{A}/bgm-{k}.mp3") if os.stat(d).st_dev == os.stat(A).st_dev else subprocess.run(["cp", d + "/o.mp3", f"{A}/bgm-{k}.mp3"], check=True)
    print(k, t, os.path.getsize(f"{A}/bgm-{k}.mp3") // 1024, "KB")
