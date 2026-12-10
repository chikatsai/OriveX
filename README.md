# 微因創研工作室 OriveX

靜態作品集網站，傳統中文。中文名稱是微因創研工作室，英文名稱是 OriveX。內容是六個專案的概念、技術拆解與課程說明，另有課程總覽與關於頁。山城數位黑客松併在第 05 項「授課與黑客松工作坊」裡，不再獨立成第七個專案。

網站網址（合併到 `main` 且 GitHub Pages 啟用後）：<https://chikatsai.github.io/OriveX/>

## 頁面

- `index.html`：工作室簡介、六個專案、課程焦點
- `projects/yichuang.html`：現場型雙向即時翻譯系統
- `projects/sentinel.html`：不明船舶偵測與告警系統
- `projects/zhiyuan.html`：影響力媒合系統
- `projects/tiaodeng.html`：法規與徵件規範檢核
- `projects/hands.html`：授課與黑客松工作坊（第 6 課到第 8 課，以及山城數位黑客松場次）
- `projects/hands/junior-play.html`：第 1 場，國中場
- `projects/hands/harness.html`：第 2 場，高中大學組
- `projects/huanshi.html`：全景手術室 SOP 教學（第 9 課）
- `courses.html`：全部課程說明。場次與授課課一起用「授課與黑客松」篩選
- `projects/hackathon/*.html` 與 `hackathon/*.html`：舊網址，轉到上面的新路徑
- `about.html`：簡介與聯絡信箱

## 加一場黑客松

在 `content/hackathon/sessions/` 新增一份 Markdown，檔名用數字開頭以便排序。欄位與段落請照現有的 `01-junior-play.md`：前置欄位、`## 概念`、`## 技術拆解`、`## 課程`。課程裡用 `### 小節`，每個小節是 `#### 標題`、段落，以及一行 `動手試試：`。需要時可再加 `## 延伸`。建置時會出現在授課與黑客松工作坊的場次清單，以及課程總覽。場次頁在 `projects/hands/<slug>.html`。

## 加一門課的實體工作坊

第 1 課到第 9 課各有一場實體工作坊，寫在 [`src/content/workshops.py`](src/content/workshops.py)。新增時用 `workshop(...)`，放進 `WORKSHOPS`，鍵要和課程的 `id` 相同。建置後會出現在該課所屬的專案頁，緊接在該課後面；課程總覽只放一條連到該工作坊的連結。山城數位黑客松的第 1 場與第 2 場不加工作坊。

課程小節用 `lesson(標題, 段落列表, 動手試試)`，放在該課的 `episodes`。網站沒有可下載檔案，頁面上不列素材。

公開頁面用白話描述示意場景與工具，不使用真實公司、機關、港口或產品名稱。山城數位黑客松與講師黃俊毓依原名保留。內部對照表在 [`MOCK-NAMES.md`](MOCK-NAMES.md)，網站不連結這份檔案。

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
