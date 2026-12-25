# 提拉米蘇格拉底

一隻貓叫提拉米，一個只問問題的偵探叫蘇格。老字號洋菓子店的五十週年前夜，老闆倒在天井的鐵梯下，四個人都說了謊。
Larch 上的推理視覺小說，一件案子、兩種結局。
公開頁：[在 Larch 玩《提拉米蘇格拉底》](https://larch.ink/play/market/39bba2fa-ed32-496c-9667-45bd6678fa3f)（2026-12-25 上架 1.0.0）
公開站：[故事介紹、配樂和完整劇情](https://yazelin.github.io/larch-tirami-socrates/)

**這個 repo 寫了兇手和整案真相**，想自己破案的人，先去玩再回來看。

## 裡面有什麼

| 路徑 | 內容 |
|---|---|
| `script/script.md` | 劇本正本 |
| `vn/games.py` | 調查、對質、時間軸、分粥、報告的內容與答案 |
| `vn/ui/` | 介面：標題、對話框、選項、小遊戲與點菜本共用的 `game.html` |
| `case/` | 整件案子的 mycelium 記憶：真相、謊話、證據、行蹤、誰知道什麼 |
| `docs/mycelium-成績單.md` | 故意寫錯，看 mycelium 抓到幾個 |
| `docs/store.md` | 商店簡介 |
| `site/` | 公開站：`site/publish.sh` 組站並推到 `gh-pages` |

## 常用指令

```bash
tirami                               # 打開案件審閱頁
tirami check                         # 檢查案情有沒有矛盾
node case/build_case.mjs --fresh     # 從頭重建案件記憶
python3 vn/build.py                  # 組出本機版 vn/project.json
node vn/test/play.mjs <預覽網址> --route=ea   # 自動走完一條路線（ea、eb、ebback）
```

更新 Larch 上的版本：`vn/upload.py` → `vn/build.py --remote` → `vn/push.py` → `vn/publish.py`（先改 `CHANGELOG.md` 最上面一節）。
原始大圖 `art/cg/`、`art/ref/` 只在本機，版控裡放縮好的 `vn/local/`。

## 授權

程式碼 [MIT](LICENSE)；劇本、圖與配樂 [CC BY-NC 4.0](LICENSE-CONTENT.md)。
