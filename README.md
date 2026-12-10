# 微因創研工作室 OriveX

靜態作品集網站，傳統中文。中文名稱是微因創研工作室，英文名稱是 OriveX。內容是六個專案的概念、技術拆解與線上影片課程，另有課程總覽與關於頁。

網站網址（合併到 `main` 且 GitHub Pages 啟用後）：<https://chikatsai.github.io/OriveX/>

## 頁面

- `index.html`：工作室草稿簡介、七個專案（含山城數位黑客松）、課程焦點
- `projects/yichuang.html`：譯窗，現場雙向翻譯
- `projects/sentinel.html`：海嶼哨兵，示意水域的船舶偵測
- `projects/zhiyuan.html`：織緣，影響力媒合
- `projects/tiaodeng.html`：條燈，法規與徵件規範初篩
- `projects/hands.html`：動手匣，T1–T5
- `projects/huanshi.html`：環室，全景手術室 SOP 教學
- `projects/hackathon/index.html`：山城數位黑客松，講師黃俊毓
- `projects/hackathon/junior-play.html`：國中場，芽芽機器狗與一齣戲
- `projects/hackathon/harness.html`：高中大學組，Harness，讓模型真的做事
- `courses.html`：全部線上課程與集數，含 SROI 與山城數位黑客松的場次
- `hackathon/*.html`：舊網址，轉到上面的專案路徑
- `about.html`：簡介與聯絡，未定的欄位標為待補

## 加一場黑客松

在 `content/hackathon/sessions/` 新增一份 Markdown，檔名用數字開頭以便排序。欄位與段落請照現有的 `01-junior-play.md`：前置欄位、`## 概念`、`## 技術拆解`、`## 課程`。建置時會自動出現在山城數位黑客松專案頁和課程總覽。

專案、單位、場域與內部工具使用虛構名稱。山城數位黑客松與講師黃俊毓依原名保留。對照表在 [`MOCK-NAMES.md`](MOCK-NAMES.md)。

## 本地建置

需要 Python 3.11 以上，沒有第三方套件。

```bash
python3 build.py
```

產出在 `dist/`。用任何靜態伺服器打開即可，連結使用相對路徑，放在 `/OriveX/` 底下也能運作。

```bash
python3 -m http.server -d dist 8000
```

## 部署

`.github/workflows/pages.yml` 會在推上 `main` 時建置，並用 `actions/configure-pages`（`enablement: true`）部署到 GitHub Pages。Pull request 只跑建置，不部署。
