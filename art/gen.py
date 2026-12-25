#!/usr/bin/env python3
"""產圖：python3 art/gen.py [id…]；清單 art/shots.json（prompt、refs、size），一律走 tools/gen11.py（.11 排隊）。已有成品就跳過，--force 重畫。"""
import json, subprocess, sys, os, threading, queue
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = json.load(open(f"{R}/art/shots.json"))
STYLE = "手繪不透明水彩遊戲插畫，造型圓潤簡潔，深咖啡色的清楚輪廓線，色盤是可可棕、奶油白、濃縮咖啡黑與深沉的藍綠，櫻桃紅只當小小的重點色，看得到紙紋與顏料顆粒，現代台灣老街，帶一點幽默的偵探故事氣氛。"
args = [a for a in sys.argv[1:] if not a.startswith("--")]; ids = args or list(S); q = queue.Queue()
for i in ids: q.put(i)
def path(i): return f"{R}/art/{'ref' if S[i].get('ref') else 'cg'}/{i}.png"
def work():
    while True:
        try: i = q.get_nowait()
        except queue.Empty: return
        s = S[i]; out = path(i)
        if os.path.exists(out) and "--force" not in sys.argv: continue
        refs = [path(r) for r in s.get("refs", [])]
        miss = [r for r in refs if not os.path.exists(r)]
        if miss: print("缺參考", i, miss, flush=True); continue
        p = s["prompt"] + "\n畫風：" + STYLE + ("" if s.get("text") else "畫面裡沒有任何文字。") + ("\n附圖是定裝與場景參考，人物的臉、髮型、衣服和場景的格局都照附圖。" if refs else "")
        r = subprocess.run([sys.executable, f"{R}/tools/gen11.py", p, out, *refs, "--size", s.get("size", "1536x1024")], capture_output=True, text=True)
        print(i, (r.stdout + r.stderr).strip()[-200:], flush=True)
ts = [threading.Thread(target=work) for _ in range(3)]; [t.start() for t in ts]; [t.join() for t in ts]
