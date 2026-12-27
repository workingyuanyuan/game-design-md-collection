# 《重返未來：1999》Wiki 效能與驗收基線

2026-12-27 正式站公開 sitemap 有 11,860 個可索引網址。本機建置分析使用 `reverse1999-wiki` 的 `54f507a`。 [GitHub Pages 正式站](https://yuanaruru.com/reverse1999-wiki/) · [公開 sitemap](https://yuanaruru.com/reverse1999-wiki/sitemap-0.xml)

## 正式站冷、熱載入

桌面 Chrome 156，1440 × 900，無人工限速。每頁三組冷、熱載入，表內採中位數。傳輸量用十進位 KB，來自 Chrome DevTools Protocol 的 `encodedDataLength`，含 Chrome 計入的回應開銷。HTML 原大小另取 Navigation Timing。冷載入使用全新的無痕 context，熱載入立即於同 context 新分頁進入同一網址，沿用瀏覽器快取。邊緣快取及 DNS 不清空。觀測至 load、`document.fonts.ready` 和 400 ms 緩衝結束，期間不捲動。

| 正式頁面 | 冷請求 | HTML 原大小 / 傳輸 KB | CSS KB | JS KB | 圖片 KB | 字型 KB / 請求 | 冷總傳輸 KB | 冷 FCP / LCP ms | 熱 LCP ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 首頁 | 13 | 99 / 16 | 186 | 32 | 161 | 19 / 1 | 414 | 1424 / 1464 | 180 |
| Sonetto 英文 | 13 | 101 / 16 | 186 | 32 | 143 | 19 / 1 | 397 | 1048 / 1192 | 132 |
| Sonetto 繁中 | 29 | 103 / 18 | 186 | 32 | 143 | 810 / 17 | 1188 | 1120 / 1172 | 160 |
| 長劇情繁中 | 29 | 113 / 29 | 186 | 32 | 51 | 848 / 18 | 1146 | 1128 / 1308 | 348 |
| 共鳴繁中 | 23 | 117 / 22 | 186 | 32 | 51 | 561 / 12 | 852 | 1072 / 1236 | 268 |
| 狀態繁中 | 21 | 138 / 25 | 186 | 32 | 51 | 457 / 10 | 751 | 1104 / 1256 | 184 |

- 六頁桌面熱載入皆為 0 B 傳輸，HTML、CSS、字型及圖片的正式回應宣告 `max-age=600`。HTML 與 CSS 採 gzip。36 次桌面進頁均未出現 HTTP 錯誤、請求失敗、console error 或未捕捉例外，也沒有第三方請求或 304。英文角色和長劇情的單次冷 LCP 分別到 7.9 s 與 5.3 s，須用多次配對試驗比較延遲。
- 首頁搜尋另行計量。點開搜尋、輸入 `Sonetto` 到看到第一個結果，三次冷中位數 2379 ms，熱中位數 865 ms。冷搜尋額外兩筆約 13.6 KB，每次第一筆皆指向角色頁。同步起算於點開搜尋，包含 UI 初始化和依查詢取資料。
- 一般頁面側欄有 286 個連結，實測序列化約 65–67 KB，約占樣本 HTML 原大小的一半以上。長劇情的側欄縮至 11 個連結和約 11 KB，正文約 74 KB。共鳴樣本最大表為 25 列，狀態樣本正文約 54 KB。側欄和正文大小來自 DOM 序列化，因此和伺服器 HTML 字節無法完全相加。

### 模擬手機與其他語系

390 × 844、DPR 3、觸控、150 ms 延遲、下載 1.6 Mbps、上傳 0.75 Mbps、CPU 4 倍降速。每頁三組冷、熱載入，熱載入同樣無傳輸。24 次進頁無所列 HTTP、網路、console 錯誤，樣本頁根節點橫向溢出皆為 0 px。

| 頁面 | 冷總傳輸 / 字型 KB | 冷 FCP / LCP ms | 冷 load ms | 熱 LCP ms |
| --- | ---: | ---: | ---: | ---: |
| 首頁 | 414 / 19 | 2656 / 2856 | 3213 | 404 |
| Sonetto 繁中 | 1138 / 759 | 2296 / 2544 | 7474 | 528 |
| 長劇情繁中 | 1146 / 848 | 2428 / 5296 | 7223 | 292 |
| 共鳴繁中 | 852 / 561 | 2064 / 4548 | 5424 | 228 |

同角色的其他語系桌面各補一組。簡中整頁冷傳輸約 1,023 KB，其中 SC 16 個切片、643 KB。日文 933 KB，其中 JP 32 個切片、553 KB。韓文 602 KB，其中 KR 11 個切片、222 KB。簡中熱載樣本缺 FCP/LCP，單次語系補測只用於確認字型分流和下載量。

## 優先處理的瓶頸

1. **字型及阻塞樣式表。** 桌面繁中冷請求的字型占傳輸約 61–74%。現行 `astro.config.mjs` 全頁載入 TC、SC、JP、KR 四套 Noto Serif 600 定義，主共用 CSS gzip 約 184 KB，解壓 549,325 B，其中 457 個 `@font-face` 約 460,766 B。本機以同一 gzip 設定重壓主 CSS，原檔 183 KB，只保留單一語系的字型宣告後分別為 TC 72 KB、SC 69 KB、JP 51 KB、KR 43 KB。這是 CSS 傳輸的估算。先以語系切出專屬 CSS，再測按實際襯線文字（包含標題、側欄和表格標頭）生成可共用的 WOFF2 子集。對照原來四套字型及 600 字重，驗證罕見字、跨語系專名、字距、使用者選語言後的首載、手機與寬畫面。使用生成階段涵蓋檢查和合適的 fallback 處理新增內容，並比較首次及跨頁快取。比較字型傳輸量、阻塞樣式表、字型 ready 和低速 LCP，避免只看桌面快取命中。
2. **共用紋理和首屏圖片。** `grain.png` 每個冷頁面請求約 51 KB，無角色圖的樣本裡是唯一圖片。保留已核定的顆粒與亮度，先在等視覺條件測更小的有效編碼。首頁主圖約 110 KB，Sonetto 全身圖約 93 KB。用 390 px 及寬畫面量實際像素需求、透明度及裁切後，再評估響應式資產和優先順序。
3. **HTML／搜尋規模。** 普通頁的完整側欄達約 66 KB，但現行 gzip 使整份 HTML 的冷傳輸約 16–29 KB。優先守住劇情、檔案與首領的既有側欄裁切。動目錄時做主題連結、側欄及主頁可到達性驗證，並比較全站產物大小和 DOM 規模。維持 Pagefind 既有範圍，逐頁驗證劇情標題、表格、標頭仍可搜尋。

## 驗收流程與可合併的重工

- 乾淨暫存建置使用 Node 24.23.0、pnpm 12.28.0。Astro content sync 約 90 s，兩次 Vite 分別約 28 s、14 s。靜態路由約 246 秒，Pagefind 約 18 秒。完整建置用時 425.42 秒，最高常駐記憶體 5,314,852 KiB，產生 11,861 份 HTML（含 404）。內部連結驗證通過。以 GNU `du -sb` 量得 dist 為 953,886,838 B，其中 Pagefind 為 36,893,564 B。主 CSS 與正式站同名 `common.FcAj64F-.css`。
- 同一份產物兩次 `pnpm check` 均通過 11,860 頁及 Markdown 對應檢查。空快取 203.78 秒（回用 0 / 12,336 項），立即再跑 4.36 秒（回用 12,336 / 12,336 項）。單次執行計時含 pnpm 啟動，不能推估修改個別頁面後的速度。先保住既有快取和錯誤偵測，再量哪些冷檢查值得合併。
- `pnpm verify` 順序為 AGENTS.md 預算、Python 文案／角色資料／心相雙向連結、`build.mjs --reuse`、`check-dist.mjs`。部署 CI 每次建置。開發端可沿用完全相同的輸入、Node 版本、`SITE_URL` 與輸出指紋。本次暫存樹沒有下載遊戲資料，角色檢查通過 143 名稱和 139 個簡中洞悉素材表，其餘需要釘選資料的比對跳過。心相檢查通過 1,405 條。
- `check-dist.mjs` 目前分別分派讀頁面部分、側欄摘要、Markdown、HTML、正文首 5,000 字的補讀、文案帳本。Metadata 已由同一次 HTML DOM 解析傳給 `check-found.mjs`；文案帳本也能共用 HTML 結果。先加各階段耗時、工作數、快取吻合率，特別量 `headText` 的補讀和 `openUnits()` 剩餘的 DOM 次數。若補讀有實質開銷，於現有頁 worker 在確定需要全頁時一次回傳摘錄；須按實際頁側欄解析與納入新版快取依賴。Markdown worker 可回傳同一份解析結果供語系、連結和大小檢查。
- 維持同一套驗收規則。每頁仍需 HTML／Markdown 孤兒檢查、欄位和標題／程式碼等價、前 5,000 字的答案／適用範圍／但書、首頁可到達性、裝飾和禁用開頭、公用連結、文案帳本。跨頁仍需語言例外和一致性、canonical、hreflang、sitemap／lastmod、robots、404、機器索引及 bundles 檢查。保留各側欄最短頁樣本與疑慮頁補讀，否則導航文字可能污染文章抽取的實際上限。保留 worker 回收及冷快取指紋檢查。CI 的 ISO 週鍵和手動冷跑仍應可用。
- 篩選優化時的最小反例包括改全站側欄、純改 hashed CSS 宣告、改單語 canonical／hreflang、增刪一個翻譯及候選 fallback、改較短頁的但書、單邊改心相推薦、未登錄的新文案。相同產物用空快取及既有快取各跑一遍，對照失敗類型和頁面，並在 Chrome 驗證搜尋和手機表格。真人搜尋可發現性／索引驗證及 agent 問答遵循 `TESTS.md`，各用原來的真實入口。

## 重現

在本庫的 `research/reverse-1999/` 下執行。網路測試讀取執行當時的正式站，建置測試使用下方指定的舊提交。自訂 `WIKI_URL` 請用可公開的站點目錄，路徑和主機名稱會存入結果。Chrome 可透過 `CHROME_BIN` 指定，預設 `/usr/bin/google-chrome`。`PLAYWRIGHT_MODULE` 可覆寫為絕對套件路徑。輸出為測量用 JSON，只有公開路徑、測量值、錯誤類型與整理過的資源屬性。

```sh
npm install --prefix /tmp/wiki-measure --no-audit --no-fund playwright@1.61.1
export PLAYWRIGHT_MODULE=/tmp/wiki-measure/node_modules/playwright
SEARCH=1 node metrics/measure.mjs metrics/desktop.json
PROFILE=mobile ROUTES=home,arcanist-zh-tw,story-long-zh-tw,resonance-zh-tw node metrics/measure.mjs metrics/mobile.json
ROUNDS=1 ROUTES=arcanist-zh-cn,arcanist-ja,arcanist-ko node metrics/measure.mjs metrics/locale-smoke.json
git clone --filter=blob:none --no-checkout https://github.com/workingyuanyuan/reverse1999-wiki.git /tmp/wiki-baseline-src
bash metrics/measure-build.sh /tmp/wiki-baseline-src 54f507a228946e52d6c4385cf903dc1e8ebf1566
```

若正式站已更新，請用新測量的檔名或直接讀該提交的建置成品。主共用 CSS 可由 `desktop.json` 的首頁 `largest` 找到。以下計算解壓大小、字型宣告大小及保留單一語系宣告時的 gzip 局部估算。

```sh
css_path=$(node -p 'require("./metrics/desktop.json").samples[0].largest.find(x => x.type === "css").path')
curl -fsSL --compressed "https://yuanaruru.com$css_path" | python3 -c '
import gzip, re, sys
css = sys.stdin.buffer.read()
pattern = rb"@font-face\{[^}]+\}"
faces = re.findall(pattern, css)
size = lambda data: len(gzip.compress(data, compresslevel=6, mtime=0))
print(len(css), len(faces), sum(map(len, faces)), size(css))
for lang in (b"TC", b"SC", b"JP", b"KR"):
    scoped = re.sub(pattern, lambda m: m[0] if b"font-family:Noto Serif " + lang in m[0] else b"", css)
    print(lang.decode(), len(scoped), size(scoped))'
```

這些數據來自單台主機的 Chrome 實驗室，無實機電量、真實讀者流量、長時間互動、助讀器或野外 Web Vitals。桌面和模擬手機採樣後段與本機建置有重疊，延遲適合當初步比較。對外發布 Cloud/Pages 效能承諾前，應由單獨執行的固定條件試驗再次確認。
