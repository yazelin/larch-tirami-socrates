# -*- coding: utf-8 -*-
"""把 vn/assets.json 用到的本機檔案（local/…）上傳到《提拉米蘇格拉底》Larch 專案，網址記在 vn/media.json（鍵＝assets.json 的本機路徑）。
擋關：圖不是 WebP 或超過 250 KB 就整批不上傳。冪等：內容沒變（sha1 相同）就跳過。429 從 30 秒起加倍等待；每次成功停 5 秒。金鑰 ~/.config/larch/key，只在記憶體裡。
用法：python3 vn/upload.py && python3 vn/build.py --remote && python3 vn/push.py"""
import base64, hashlib, json, mimetypes, os, sys, time, urllib.request, urllib.error
V = os.path.dirname(os.path.abspath(__file__))
PID = json.load(open(os.path.join(V, "larch.json")))["projectId"]   # vn/create.py 建立時寫入
KEY = open(os.path.expanduser("~/.config/larch/key")).read().strip()
DB = os.path.join(V, "media.json"); SH = os.path.join(V, "media_sha.json")
db = json.load(open(DB)) if os.path.exists(DB) else {}; sh = json.load(open(SH)) if os.path.exists(SH) else {}
A = json.load(open(os.path.join(V, "assets.json"), encoding="utf-8"))
STORE = "--store" in sys.argv   # 商店封面與截圖（vn/local/store/）另記在 vn/store_media.json
LOCAL = sorted({v for v in A.values() if isinstance(v, str) and v.startswith("local/")})
if STORE: LOCAL = sorted("local/store/" + f for f in os.listdir(os.path.join(V, "local/store")))
# 擋關：圖一律 WebP 且 ≤250 KB；有一張不合格就整批不上傳
MAX_IMG = 250 * 1024; bad = []
for v in LOCAL:
    src = os.path.realpath(os.path.join(V, v)); ext = os.path.splitext(src)[1].lower()
    if ext in (".mp3", ".ogg", ".wav", ".m4a"): continue
    if ext != ".webp" or open(src, "rb").read(12)[8:12] != b"WEBP": bad.append(f"{v}：不是 WebP")
    elif os.path.getsize(src) > MAX_IMG: bad.append(f"{v}：{os.path.getsize(src)//1024} KB 超過 250 KB")
if bad: raise SystemExit("擋關，不上傳：\n" + "\n".join(bad))
done = 0
for v in LOCAL:
    src = os.path.realpath(os.path.join(V, v)); data = open(src, "rb").read(); sha = hashlib.sha1(data).hexdigest()
    if sh.get(v) == sha and v in db: continue
    mime = mimetypes.guess_type(src)[0] or ("audio/mpeg" if src.endswith(".mp3") else "image/webp")
    body = json.dumps({"name": os.path.basename(src), "mimeType": mime, "category": "audio" if mime.startswith("audio") else "scene", "base64": base64.b64encode(data).decode()}).encode()
    wait = 30
    while True:
        try:
            req = urllib.request.Request(f"https://larch.ink/api/agent/projects/{PID}/media", method="POST", data=body,
                                         headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
            a = json.load(urllib.request.urlopen(req, timeout=300))["asset"]
            db[v] = a["url"]; sh[v] = sha
            json.dump(db, open(DB, "w"), ensure_ascii=False, indent=1); json.dump(sh, open(SH, "w"), indent=1)
            done += 1; print(done, v, flush=True); time.sleep(12); break
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(int(e.headers.get("Retry-After") or 0) + wait); wait = min(wait * 2, 600); continue
            if e.code in (502, 503, 504):   # 502 不等於沒寫入：先查雲端素材庫，有就用那一筆，沒有才重送
                time.sleep(20); g = json.load(urllib.request.urlopen(urllib.request.Request(f"https://larch.ink/api/agent/projects/{PID}", headers={"Authorization": "Bearer " + KEY, "User-Agent": "Mozilla/5.0"}), timeout=300)); g = g.get("project", g)
                hit = [m for m in g.get("media", []) if m.get("name") == os.path.basename(src) and m["url"] not in db.values()]
                if hit: db[v] = hit[-1]["url"]; sh[v] = sha; json.dump(db, open(DB, "w"), ensure_ascii=False, indent=1); json.dump(sh, open(SH, "w"), indent=1); done += 1; print(done, v, "（502 但已寫入）", flush=True); break
                continue
            raise SystemExit(f"失敗 {v} {e.code} {e.read()[:200]}")
if STORE: json.dump({os.path.basename(v): {"url": db[v]} for v in LOCAL}, open(os.path.join(V, "store_media.json"), "w"), ensure_ascii=False, indent=1)
print("完成，本次上傳", done, "，總計", len(db), flush=True)
