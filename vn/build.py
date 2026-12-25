#!/usr/bin/env python3
"""script/script.md ＋ vn/games.py → Larch 專案 JSON。python3 vn/build.py [--remote]
本機版 vn/project.json（素材 local/…，larch-preview 從 vn/ 供檔）；--remote 用 vn/media.json 的雲端網址，輸出 vn/project_remote.json。"""
import json, os, re, sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]; V=R/"vn"; sys.path.insert(0,str(V)); import games
REMOTE="--remote" in sys.argv
TITLE="提拉米蘇格拉底"
DESC="一間甜點店、一隻貓，和一個只問問題的偵探。拿放大鏡找線索，把互相矛盾的兩句話夾在一起，讓說謊的人自己講出真相。"
IDS={"蘇格的聲音":"suv","蘇格":"su","白老闆":"bai","何師傅":"he","白宗翰":"han","高文彬":"gao","林秀霞":"xia","洪警員":"hong"}
M=json.loads((V/"media.json").read_text()) if REMOTE else {}
used=set()
def url(kind,k):
    p={"cg":f"local/cg/{k}.webp","bgm":f"local/audio/bgm-{k}.mp3"}[kind]
    if not (V/p).exists():
        missing.add(p); 
    used.add(p)
    return M.get(p,p) if REMOTE else p
missing=set()
def walk(o,pre=""):
    if isinstance(o,dict): return {k:walk(v,pre) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [walk(v,pre) for v in o]
    if isinstance(o,str) and o.startswith("cg:"):
        u=url("cg",o[3:]); return u if REMOTE else pre+u
    return o
NB=walk(games.NB,"/files/")
ENGINE=(V/"ui/game.html").read_text()
def js(o): return json.dumps(o,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")
def game_html(g): return ENGINE.replace("/*CFG*/null",js(walk(games.G[g],"/files/"))).replace("/*NB*/null",js(NB))
VARS=[("miss",0),("cat",0),("hud",0)]+[(f"done_{x}",0) for x in ("han","gao","xia","he")]+[("c_"+c["id"],0) for c in games.CLUES]
VN=[v for v,_ in VARS]+["go"]
def parse():
    sc=[]
    for n,raw in enumerate((R/"script/script.md").read_text().splitlines(),1):
        s=raw.strip()
        if not s or re.match(r"# ",s): continue
        m=re.match(r"## (\w+)\s+(.+)",s)
        if m: sc.append((m[1],m[2],[])); continue
        it=sc[-1][2]
        m=re.match(r"\[(\w+)(?::(.*))?\]$",s)
        if m: it.append([m[1],m[2],[]]) if m[1]=="choice" else it.append([m[1],m[2]]); continue
        m=re.match(r"- (.+?) -> (\S+)$",s)
        if m: it[-1][2].append((m[1],m[2])); continue
        m=re.match("("+"|".join(IDS)+")：(.+)$",s)
        it.append(["line",m[1] if m else None,m[2] if m else s,n])
    return sc
def compile_():
    N,E,first,goto,tails=[],[],{},[],[]
    st={"cg":"","bgm":None,"sfx":None,"stop":False,"sets":[]}
    def add(sid,data,start_tail=True):
        nonlocal tails
        cid=f"{sid}-{sum(1 for n in N if n['id'].startswith(sid+'-'))+1:03d}"
        data={"title":titles[sid],"background":st["cg"],"stage":{"actors":[]},"characterLayers":[],**data}
        if st["bgm"] and data["type"]!="setVariable": data["bgm"],data["bgmLoop"]=st["bgm"],True; st["bgm"]=None
        N.append({"id":cid,"type":"story","data":data}); first.setdefault(sid,cid)
        for s,h,c in tails: E.append((s,cid,h,c))
        tails=[(cid,None,None)]; return cid
    titles={a:b for a,b,_ in parse()}
    def flush(sid):
        if st["sets"]:
            ops=st["sets"]; st["sets"]=[]; add(sid,{"type":"setVariable","variableOps":ops})
    for sid,title,items in parse():
        for it in items:
            k,v=it[0],it[1]
            if k=="cg": st["cg"]=url("cg",v)
            elif k=="bgm": st["bgm"]=url("bgm",v)
            elif k=="sfx": st["sfx"]=f"/sfx/{v}.mp3"
            elif k=="bgmstop": st["stop"]=True
            elif k=="clue": st["sets"].append({"kind":"set","variable":"c_"+v,"value":1}); flush(sid)
            elif k=="set": st["sets"].append({"kind":"set","variable":v.split("+")[0],"value":1}); flush(sid)
            elif k=="pause":
                d={"type":"scene","narrationGradient":False,"autoAdvance":{"enabled":True,"mode":"delay","delayMs":int(v),"uninterruptible":True}}
                if st["stop"]: d.update(bgmAction="fadeOut",bgmFadeOutMs=700); st["stop"]=False
                add(sid,d)
            elif k=="game":
                bgm=None
                add(sid,{"type":"miniGame","miniGameHtml":game_html(v)+f"<!-- {sid}-{v} -->","miniGamePresentation":"fullscreen","miniGameSkippable":False,"miniGameFrame":{"showButton":False,"showTitle":False},"miniGameReadVars":VN,"miniGameWriteVars":VN,"voiceMode":"off","miniGameNote":v})
            elif k=="goif":
                a,t=v.split(" -> "); var,val=a.split("="); goto.append((tails[0][0],None,{"kind":"variable","variable":var,"op":"eq","value":val},t.strip()))
            elif k=="goto":
                for s,h,c in tails: goto.append((s,h,c,v))
                tails=[]
            elif k=="choice":
                cid=add(sid,{"type":"choice","speaker":"","text":{"ask":"要問出口嗎？","again":"手機還亮著。"}[v],"choices":[a for a,_ in it[2]],"choiceMode":"branch","choicePlacement":"center","choiceConditions":[None]*len(it[2]),"choiceLinks":[None]*len(it[2])})
                for i,(_,t) in enumerate(it[2]): goto.append((cid,f"choice-{i}",None,t))
                tails=[]
            elif k=="line":
                who=it[1] or "我"; ln={"id":"l0","speaker":who,"characterId":"character-"+(IDS.get(it[1]) or "me"),"text":it[2],"background":st["cg"],"stage":{"actors":[]}}
                d={"type":"dialogue",**{a:b for a,b in ln.items() if a!="id"},"dialogueLines":[ln],"source":{"line":it[3]}}
                if st["sfx"]: d["sfxUrl"]=ln["sfxUrl"]=st["sfx"]; st["sfx"]=None
                if st["stop"]: d.update(bgmAction="fadeOut",bgmFadeOutMs=700); st["stop"]=False
                prev=N[-1]["data"].get("background") if N else None
                if prev!=st["cg"]: d["transition"],d["transitionMs"]="fade",320
                add(sid,d)
            else: raise SystemExit(f"不認得 {it}")
    for s,h,c,t in goto:
        if t=="@end": continue
        if t not in first: raise SystemExit("沒有這一場 "+t)
        E.append((s,first[t],h,c))
    E.sort(key=lambda e:(e[0],0 if e[3] else 1))
    edges=[]
    for i,(s,t,h,c) in enumerate(E):
        e={"id":f"e{i:03d}","source":s,"target":t}
        if h: e["sourceHandle"]=h
        if c: e["data"]={"condition":c}
        edges.append(e)
    start=os.environ.get("TEST_START")
    if start: i=next(i for i,n in enumerate(N) if n["id"]==start); N.insert(0,N.pop(i))
    N[0]["data"]["start"]=True
    scenes=list(dict.fromkeys(n["id"].split("-")[0] for n in N)); cnt={}
    for n in N:
        a=n["id"].split("-")[0]; j=cnt.get(a,0); cnt[a]=j+1; n["position"]={"x":j*300,"y":scenes.index(a)*240}
    return N,edges
def ui(name): return re.sub(r"\{\{cg:(\w+)\}\}",lambda m:("" if REMOTE else "/files/")+url("cg",m[1]),(V/"ui"/name).read_text())
def main():
    N,E=compile_()
    chars=[{"id":"character-me","name":"我","role":"新來的工讀生"}]+[{"id":"character-"+v,"name":k,"role":k} for k,v in IDS.items()]
    variables=[{"id":k,"name":k,"type":"number","defaultValue":d} for k,d in VARS]+[{"id":"go","name":"go","type":"string","defaultValue":""}]
    cover=url("cg","cover")
    settings={"titleScreenEnabled":True,"titleCoverImage":cover,"projectThumbnail":url("cg","thumb"),"titleScreen":{"bgm":url("bgm","shop"),"bgmVolume":.4,"layers":[]},"stageFit":"auto","keepActorsInFrame":False,"phoneOrientation":"landscape","resolution":{"width":1920,"height":1080},"cgGalleryEnabled":False,"returnToTitleOnEnd":True,"defaultMusicVolume":.4,"showEmotionLabel":False,"textSpeed":32,
     "dialogueUi":{"preset":"custom","fontSize":22,"textColor":"#2b1a14","speakerColor":"#fff6e4","accentColor":"#b8233a","panelColor":"#fff6e4","panelOpacity":0,"panelWidth":100,"panelPadding":0,"panelOffset":0,"borderColor":"#fff6e4","borderRadius":0,"backdropBlur":0,"presentation":"plain","textOverflow":"grow"},
     "playerQuickActions":{k:False for k in ("save","load","back","history","auto","skip","hide","fullscreen","screenshot","title","settings")},
     "customInterfaces":{k:{"enabled":True,"html":ui(f)} for k,f in (("title","title.html"),("dialogue","dialogue.html"),("choices","choices.css"),("menu","menu.css"))},
     "organization":{"tags":["提拉米蘇格拉底"]}}
    hud=ENGINE.replace("/*CFG*/null",js({"mode":"hud"})).replace("/*NB*/null",js(NB))
    settings["plugins"]={"tirami-notebook":{"enabled":True,"playback":{"version":"1.0.0","permissions":["player:ui","variables:read"],"huds":[{"id":"book","title":"點菜本","anchor":"top-right","width":150,"height":64,"offsetX":124,"offsetY":8,"interactive":True,"visibleVariable":"hud","readVariables":VN,"writeVariables":[],"html":hud}],"defaults":{}}}}
    P={"id":"project-tirami-local","name":TITLE,"description":DESC,"schemaVersion":1,"locale":"zh-Hant","languages":[{"code":"zh-Hant","label":"繁體中文","voiceMode":"shared"}],"activeBoardId":"board-main","startBoardId":"board-main","boardOrder":["board-main"],"variables":variables,"characters":chars,"media":[],"settings":settings,"boards":[{"id":"board-main","kind":"story","mode":"story","name":TITLE,"nodes":N,"edges":E}]}
    (V/("project_remote.json" if REMOTE else "project.json")).write_text(json.dumps(P,ensure_ascii=False,indent=1))
    (V/"assets.json").write_text(json.dumps({p:p for p in sorted(used)},indent=1))
    print(f"卡 {len(N)}　線 {len(E)}　素材 {len(used)}　缺 {len(missing)}",sorted(missing)[:60])
main()
