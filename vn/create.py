# -*- coding: utf-8 -*-
"""建立 Larch 專案（只做一次：vn/larch.json 已存在就停）。平台沒有刪除專案的端點，不可重跑出第二個。"""
import json, os, urllib.request
V = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(V, "larch.json"); NAME = "提拉米蘇格拉底"
if os.path.exists(F): raise SystemExit("已經建過了：" + open(F).read())
H = {"Authorization": "Bearer " + open(os.path.expanduser("~/.config/larch/key")).read().strip(), "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
def call(m, b=None): return json.load(urllib.request.urlopen(urllib.request.Request("https://larch.ink/api/agent/projects", method=m, headers=H, data=json.dumps(b).encode() if b else None), timeout=300))
r = call("GET"); L = r.get("projects", r); hit = [p for p in L if p.get("name") == NAME]
print("現有專案", len(L), "同名", len(hit))
p = hit[0] if hit else (lambda x: x.get("project", x))(call("POST", {"name": NAME, "tags": ["提拉米蘇格拉底"]}))
json.dump({"projectId": p["id"]}, open(F, "w")); print(p["id"])
