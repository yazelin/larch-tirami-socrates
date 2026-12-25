#!/usr/bin/env python3
"""產生公開站到 dist/。完整劇情直接讀 script/script.md 和 vn/games.py，改稿後重跑就會跟著改。
用法：python3 site/build.py；發布用 site/publish.sh"""
import re, shutil, subprocess, sys, html
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parent.parent; S=R/"site"; D=R/"dist"; sys.path.insert(0,str(R/"vn")); import games
URL="https://yazelin.github.io/larch-tirami-socrates/"; PLAY="https://larch.ink/play/market/39bba2fa-ed32-496c-9667-45bd6678fa3f"
APPLY=Path.home()/".claude/skills/promo-footer/apply.py"
e=html.escape; used={}; CL={c["id"]:c for c in games.CLUES}
shutil.rmtree(D,ignore_errors=True); (D/"img").mkdir(parents=True); (D/"audio").mkdir()
def img(name,w=1200,src="cg"):
    """縮到顯示尺寸的 WebP，回傳 (網址, 寬, 高)"""
    k=f"{name}-{w}" if w!=1200 else name
    if k not in used:
        im=Image.open(R/"vn/local"/src/f"{name}.webp").convert("RGB")
        if im.width>w: im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
        im.save(D/"img"/f"{k}.webp",quality=74,method=6); used[k]=(f"img/{k}.webp",)+im.size
    return used[k]
def pic(name,alt="",w=1200,src="cg",lazy=True):
    u,a,b=img(name,w,src); return f'<img src="{u}" width="{a}" height="{b}" alt="{e(alt)}"'+(' loading="lazy"' if lazy else '')+'>'
def crop(c,cls,w=1200):
    return f'<div class="{cls}" style="background-image:url({img(c["img"][3:],w)[0]});background-size:{c["z"]*100:g}% auto;background-position:{c["x"]}% {c["y"]}%"></div>'
ICONS=re.search(r'<div class="footer-icons">.*?</div>',(S/"footer-icons.html").read_text(),re.S)[0]
def page(title,desc,body,here,cls=""):
    nav=[("index.html#who","四個人"),("index.html#where","現場"),("index.html#song","配樂"),("story.html","完整劇情")]
    n="".join(f'<a href="{h}"'+(' aria-current="page"' if h==here else '')+f'>{t}</a>' for h,t in nav)
    return f'''<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{e(desc)}"><meta name="theme-color" content="#2b1a14">
<meta property="og:title" content="{title}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{URL}{'' if here=='index.html' else here}"><meta property="og:image" content="{URL}og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="675"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="icon.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Chocolate+Classical+Sans&family=LXGW+WenKai+TC:wght@700&display=swap"><link rel="stylesheet" href="style.css"></head>
<body class="{cls}"><header class="top"><div class="w"><b><a href="index.html">提拉米蘇格拉底</a></b><nav aria-label="網站">{n}<a href="{PLAY}">開始玩</a></nav></div></header>
{body}
<footer><div class="w"><p>《提拉米蘇格拉底》，林亞澤。圖與音樂由 AI 生成。<br>程式碼 MIT，劇本、圖與音樂 <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.zh-hant">CC BY-NC 4.0</a>。貓不能吃提拉米蘇，咖啡和巧克力對貓有毒。</p>{ICONS}</div></footer>
</body></html>'''
# ───── 首頁 ─────
def slip(t,tag="h2"): return f'<{tag} class="slip">{t}</{tag}>'
P={p["id"]:p for p in games.PEOPLE}
SUS=[("han","白宗翰","老闆的兒子，想把店收掉","我馬上叫救護車，然後就在旁邊等。"),("gao","高文彬","送乳酪和可可粉的業務","我十一點二十就回車上睡覺了。"),
     ("xia","霞姨","會計，跟老闆做了三十年","我十一點二十上來算帳，算到十二點半。"),("he","何師傅","做了三十幾年的師傅","老闆一點準時過來。他嚐了一口，說剛剛好。")]
ROOMS={"court":("look_court","鐵梯下面的水還沒乾。宗翰坐在水桶旁邊，手機停在醫院的電話號碼。"),"park":("look_park","三台車停了一夜，芥末黃那台是高文彬的。"),
 "office":("look_office","很整齊，連迴紋針都分顏色放。霞姨會先問你要不要喝熱水。"),"work":("look_work","何師傅還在做蛋糕。要問就快問，奶油不等人。"),"table":("loc_hall","昨天晚上大家折紙盒的地方。四個人都問過以後，回來這裡把時間重新排一次。")}
STEPS=[("shot3","拿放大鏡看現場","覺得重要的就用拍立得拍下來，收進點菜本。沒用的也可以看，蘇格對每一樣都有問題想問。"),
 ("shot2","把對不上的兩件事夾在一起","每一句證詞都可以追問。找到兩件不可能同時是真的事，就夾起來，請對方解釋。"),
 ("shot6","數一數碗","半夜的鹹粥，每一份是誰吃的？問錯了，提拉米會吃掉你一層蛋糕模型；卡住的時候，也可以請牠幫忙。")]
SONGS=[("shop","招牌少一個蘇","su_slip"),("night","半夜的鹹粥","porridge"),("dawn","雨停以後","loc_court"),("think","再問一次","su_table"),("truth","剛剛好","bai_taste")]
def index():
    sus="".join(f'<article class="sus">{crop(P[i],"f")}<h3>{n}</h3><small>{r}</small><blockquote>「{q}」</blockquote></article>' for i,n,r,q in SUS)
    pins=games.G["map"]["pins"]; pn="".join(f'<button class="pin" style="left:{p["x"]}%;top:{p["y"]}%" data-r="{p["id"]}" aria-pressed="{"true" if i==0 else "false"}">{p["name"].replace("回到","")}</button>' for i,p in enumerate(pins))
    rooms="".join(f'<div class="room" id="r-{p["id"]}"{"" if i==0 else " hidden"}>{pic(ROOMS[p["id"]][0],p["name"])}<div><h3>{p["name"].replace("回到","")}</h3><p>{ROOMS[p["id"]][1]}</p></div></div>' for i,p in enumerate(pins))
    steps="".join(f'<div class="step">{pic(s,h,1200,"store")}<div><h3>{h}</h3><p>{t}</p></div></div>' for s,h,t in STEPS)
    for k,_,_ in SONGS: shutil.copy(R/f"vn/local/audio/bgm-{k}.mp3",D/"audio")
    songs="".join(f'<li><button data-a="audio/bgm-{k}.mp3" aria-pressed="false" aria-label="播放〈{n}〉"><span class="c" style="background-image:url({img(c,600)[0]});background-position:50%"></span><span class="n">{n}</span><span class="p"><i></i></span></button></li>' for k,n,c in SONGS)
    img("cover",1600)
    return page("提拉米蘇格拉底",DESC,f'''<section class="hero"><div class="w"><h1 aria-label="提拉米蘇格拉底"><span>提拉米<i>蘇</i></span><span>格拉底</span></h1>
<p>一隻貓，一個只問問題的偵探。四個人都說了謊，要怎麼問，他們才會說實話？</p><div class="act"><a class="btn" href="{PLAY}">到 Larch 開始玩</a><a class="btn b" href="story.html">看完整劇情（會破案）</a></div></div></section>
<section class="job"><div class="w">{pic("su_slip","蘇格拿著點菜單，提拉米趴在櫃檯上")}<div class="t">{slip("你願意當我的嘴巴嗎？")}
<p>提拉米是貓，蘇格是店長。招牌做一個字要一千二，兩個「蘇」就只做了一個。</p><p>你是第一天上班的工讀生。蘇格喉嚨發炎，三天不能講話，只能把問題寫在點菜單上，由你念出來。蘇格只問問題，從來不給答案。</p>
<p>那天晚上，同一條街的白鴿洋菓子在趕五十週年的提拉米蘇，請你們去幫忙。清晨五點四十分，白老闆被發現倒在天井的鐵梯下面。</p></div></div></section>
<section class="who" id="who"><div class="w">{slip("昨天晚上，你在哪裡？")}<p class="in">四個人都在店裡，四個人都說了謊。說謊的理由不一樣，只有一個人的謊跟鐵梯有關。</p><div class="rail">{sus}</div></div></section>
<section class="where" id="where"><div class="w">{slip("你想先去哪裡看看？")}<div class="map">{pic("map","白鴿洋菓子的剖面圖",1600)}{pn}</div><div aria-live="polite">{rooms}</div></div></section>
<section class="how" id="how"><div class="w">{slip("這兩件事，怎麼可能同時是真的？")}{steps}</div></section>
<section class="song" id="song"><div class="w">{slip("要不要邊聽邊想？")}<ul class="trk">{songs}</ul></div></section>
<section class="end"><div class="w">{slip("那麼，你想問什麼？")}<p>兩種結局，約四十分鐘。手機、電腦打開網頁就能玩，目前沒有配音。</p><div class="act"><a class="btn" href="{PLAY}">到 Larch 開始玩</a></div></div></section>
<script>
document.querySelectorAll('.pin').forEach(function(b){{b.onclick=function(){{document.querySelectorAll('.pin').forEach(function(x){{x.setAttribute('aria-pressed',x===b)}});document.querySelectorAll('.room').forEach(function(r){{r.hidden=r.id!=='r-'+b.dataset.r}})}}}});
var au=new Audio(),cur=null;function go(){{au.play().catch(function(){{}})}}function st(){{document.querySelectorAll('.trk button').forEach(function(x){{x.setAttribute('aria-pressed',x===cur&&!au.paused)}})}}
document.querySelectorAll('.trk button').forEach(function(b){{b.onclick=function(){{if(cur===b){{au.paused?go():au.pause()}}else{{if(cur)cur.querySelector('i').style.width=0;cur=b;au.src=b.dataset.a;go()}}}}}});
['play','pause','ended'].forEach(function(t){{au.addEventListener(t,st)}});au.ontimeupdate=function(){{if(cur&&au.duration)cur.querySelector('i').style.width=au.currentTime/au.duration*100+'%'}};
</script>''',"index.html").replace("url(img/cover.webp)","url(img/cover-1600.webp)")
DESC="一隻貓，一個只問問題的偵探。四個人都說了謊，要怎麼問，他們才會說實話？網頁就能玩的推理視覺小說，約四十分鐘。"
# ───── 完整劇情 ─────
shown=set()
def fig(name):
    name=name.replace("cg:","")
    if name in shown or name in ("loc_court","loc_office"): return ""  # 這兩張跟後面搜證的圖幾乎一樣
    shown.add(name); return f"<figure>{pic(name)}</figure>"
def say(who,t):
    if not who: return f"<p>{e(t)}</p>"
    if who=="蘇格": return f'<div class="q"><span class="slip">{e(t)}</span></div>'
    return f'<p class="ln"><b>{who}</b><span>{e(t)}</span></p>'
def says(l): return "".join(say(*x) for x in l)
def clue(i): c=CL[i]; return f'<div class="clue">{crop(c,"im")}<div><h4>{c["name"]}</h4><p>{e(c["desc"])}</p></div></div>'
def ticket(t): return f'<div class="tk"><p>「{e(t["text"])}」</p>{says(t["press"])}</div>'
def game(g):
    d=games.G[g]; m=d["mode"]
    if m in ("howto","map","rank"): return ""
    if m=="look": return fig(d["bg"])+f'<div class="box"><h3>{d["goal"]}</h3>'+"".join(f'<div class="tk"><p>{s["name"]}</p><p>{e(s["t"])}</p>{say("蘇格",s["ask"])}</div>' for s in d["spots"])+"</div>"
    if m=="talk":
        T={t["id"]:t for t in d["tickets"]}; o=fig(d["bg"])+f'<div class="box"><h3>{d["who"]}的說法</h3>{"".join(map(ticket,d["tickets"]))}</div>'
        for s in d["stages"]:
            a=[("「"+T[k]["text"]+"」") if k in T else CL[k]["name"] for k in s["pair"][0]]
            o+=f'<div class="pair"><span>{e(a[0])}</span>和<span>{e(a[1])}</span></div>'+fig(s.get("bg",d["bg"]))+says(s["win"])+"".join(map(clue,s.get("give",[])))
            for t in s.get("add",[]): T[t["id"]]=t; o+=f'<div class="box"><h3>{d["who"]}又說</h3>{ticket(t)}</div>'
        if "last" in d:
            ok=[x for x in d["last"]["opts"] if x.get("ok")][0]; o+=say("蘇格",ok["q"])+says(ok["r"])
            o+="<details><summary>如果問的是另外兩個問題</summary>"+"".join(say("蘇格",x["q"])+says(x["r"]) for x in d["last"]["opts"] if not x.get("ok"))+"</details>"
        return o
    if m=="timeline":
        return '<div class="box"><h3>昨天晚上</h3>'+"".join(f'<p class="ln"><b>{d["slots"][c["at"]]}</b><span>{c["t"]}</span></p>' for c in d["cards"])+"</div>"+says(d["after1"]+d["after2"])+'<div class="box"><h3>那段時間，誰有人作證？</h3>'+"".join(f'<p>{f["why"]}</p>' for f in d["faces"])+"</div>"+says(d["after3"])
    if m=="photo": return fig(d["img"])+'<div class="box"><h3>每一份是誰吃的？</h3>'+"".join(f'<p class="ln"><b>{k}</b><span>{v}</span></p>' for k,v in d["ate"].items())+"</div>"+says(d["win"])
    if m=="report": return '<div class="box rep"><h3>報告</h3><p>'+"".join(x if isinstance(x,str) else f'<mark>{x["ok"][0]}</mark>' for x in d["text"])+"</p></div>"+says(d["win"])
    raise SystemExit("沒處理的小遊戲 "+m)
def story():
    txt=(R/"script/script.md").read_text(); sc={}
    for b in re.split(r"^## ",txt,flags=re.M)[1:]:
        h,_,b=b.partition("\n"); i,_,t=h.partition(" "); sc[i]=(t,b)
    main=["P1","N1","N2","N3","N4","M1","M2","H1","H2","H3","H4","H5","D1","F1","EA"]; other=["EB","EBE","H4B"]
    assert set(sc)==set(main+other+["HUB"]),set(sc)^set(main+other+["HUB"])
    def scene(i):
        t,b=sc[i]; o=[]; fork=[]
        for l in b.splitlines():
            l=l.strip()
            if not l: continue
            if m:=re.fullmatch(r"\[(\w+)(?::(.*))?\]",l):
                k,v=m.groups()
                if k=="cg": o.append(fig(v))
                elif k=="clue": o.append(clue(v))
                elif k=="game": o.append(game(v))
                elif k=="goto" and v=="H5": o.append('<p><a href="#H5">接「嚐不出來的師傅」</a></p>')
                elif k not in ("bgm","bgmstop","sfx","pause","set","goif","goto","choice"): raise SystemExit("沒處理的標記 "+l)
            elif m:=re.fullmatch(r"- (.*) -> (\w+)",l): fork.append(f'<a href="#{m[2]}">{e(m[1])}</a>')
            elif m:=re.fullmatch(r"([^：，。「」\s]{1,6})：(.*)",l): o.append(say(m[1],m[2]))
            else: o.append(say("",l))
        if fork: o.append('<div class="fork">'+"".join(fork)+"</div>")
        return f'<section class="sc" id="{i}"><h2>{t}</h2>{"".join(o)}</section>'
    toc="".join(f'<a href="#{i}">{sc[i][0]}</a>' for i in main)+'<a href="#EB">另一個結局</a>'
    return page("完整劇情（會破案）｜提拉米蘇格拉底","《提拉米蘇格拉底》完整劇情，含兩種結局。還沒玩過的話，先別往下看。",f'''<section class="gate"><div class="w">{slip("你想現在就知道答案嗎？","h1")}
<p>這一頁從頭寫到破案，兩種結局都在。遊戲裡可以自己決定先問誰，這裡照其中一種順序排，搜證和對質的內容也都放進來了。</p><div class="act"><a class="btn" href="{PLAY}">我先去玩</a><a class="btn b" href="#P1">往下看</a></div></div></section>
<nav class="toc" aria-label="章節"><div class="w">{toc}</div></nav><main>{"".join(map(scene,main))}<div class="other">{"".join(map(scene,other))}</div></main>
<script>
var L=[].slice.call(document.querySelectorAll('.toc a')),io=new IntersectionObserver(function(es){{es.forEach(function(x){{if(!x.isIntersecting)return;var a=document.querySelector('.toc a[href="#'+x.target.id+'"]');if(!a)return;L.forEach(function(y){{y.removeAttribute('aria-current')}});a.setAttribute('aria-current','true');var w=a.parentNode;w.scrollLeft=a.offsetLeft-w.offsetLeft-w.clientWidth/2+a.offsetWidth/2}})}},{{rootMargin:'-30% 0px -65% 0px'}});
document.querySelectorAll('.sc').forEach(function(s){{io.observe(s)}});
</script>''',"story.html","read")
(D/"index.html").write_text(index()); (D/"story.html").write_text(story())
(D/"style.css").write_text((S/"style.css").read_text().replace("img/cover.webp","img/cover-1600.webp")); (D/".nojekyll").write_text("")
c=Image.open(R/"vn/local/store/cover-16x9.webp").convert("RGB"); c.resize((1200,675),Image.LANCZOS).save(D/"og.jpg",quality=84)
Image.open(R/"vn/local/cg/cat_sign.webp").convert("RGB").crop((600,170,1100,670)).resize((180,180),Image.LANCZOS).save(D/"icon.png")
for f in ("index.html","story.html"): subprocess.run([sys.executable,str(APPLY),str(D/f),"larch-tirami-socrates"],check=True)
# 發布前檢查：站內連結與檔案都在、內容圖只用 WebP、單張 350 KB 以內
bad=[]
for f in D.glob("*.html"):
    h=re.sub(r'(?s)<script.*?</script>','',f.read_text()); ids=set(re.findall(r'\bid="([^"]+)"',h))
    for u in re.findall(r'(?:src|href|data-a)="([^"]+)"|url\(([^)"]+)\)',h):
        u=u[0] or u[1]
        if re.match(r"https?:|data:",u): continue
        p,_,a=u.partition("#")
        if p and not (D/p).exists(): bad.append((f.name,u))
        if a and a not in (ids if not p else set(re.findall(r'\bid="([^"]+)"',(D/p).read_text()))): bad.append((f.name,u))
bad+=[(p.name,p.stat().st_size) for p in (D/"img").iterdir() if p.suffix!=".webp" or p.stat().st_size>350_000]
if bad: raise SystemExit(f"不能發布：{bad}")
print("圖",len(used),"總大小",round(sum(p.stat().st_size for p in D.rglob("*") if p.is_file())/1e6,1),"MB")
