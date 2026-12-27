# 《重返未來：1999》資產路徑與 Wiki 對照

固定版本的資產庫有 **76,903 條檔案路徑**。Wiki 的 **143 筆角色**全數能以角色 ID 和簡中名稱與資產庫的角色映射交叉核對。Wiki 的 **116 筆心相**全數在三個心相子目錄各有一個同號檔名。這兩項結果的證據強度不同，分別記在逐筆表裡。

## 來源與查閱範圍

- 資產庫固定於 `8f0d6c2ce64ffcd82d6e60279e90a14d950a6818`，提交日期是 2026-12-19。README 說明其收錄重點是中國大陸版。本次讀取 Git 路徑、README 和 `ArcanistMap.json`。 [資產庫固定提交](https://github.com/myssal/Reverse-1999-CN-Asset/tree/8f0d6c2ce64ffcd82d6e60279e90a14d950a6818) · [資料夾說明](https://github.com/myssal/Reverse-1999-CN-Asset/blob/8f0d6c2ce64ffcd82d6e60279e90a14d950a6818/README.md#useful-subfolders)
- Wiki 固定於 `54f507a228946e52d6c4385cf903dc1e8ebf1566`，提交日期是 2026-12-27。用 `arcanists.json`、`psychubes.json` 對照 ID 與 slug。兩份 `art*.json` 只用來確認 Wiki 是否另有 Fandom 示圖紀錄。Wiki 這一版標記的資料建置為中國大陸版 `113.0.1457`、國際版 `112.0.1113`。資產庫提交與這些建置的對應及各地區實際資源差異仍待核對。 [Wiki 固定紀錄](https://github.com/workingyuanyuan/reverse1999-wiki/tree/54f507a228946e52d6c4385cf903dc1e8ebf1566/records) · [Wiki 資料來源規則](https://github.com/workingyuanyuan/reverse1999-wiki/blob/54f507a228946e52d6c4385cf903dc1e8ebf1566/SOURCES.md)
- 可重現的結果見 [逐層與 UI 路徑計數](inventory.tsv)、[角色對照](arcanists.tsv)、[心相對照](psychubes.tsv)。

## 四種證據

| 項目 | 能核對的資訊 |
| --- | --- |
| 文件關聯 | README 將 `singlebg/headicon_img` 列為角色立繪、`singlebg/equipment` 列為心相，並列出角色動畫和故事圖的來源路徑。其餘細分類以資料夾名稱提供查找線索。 |
| 識別碼相同 | 角色的高可信度來自兩邊角色 ID 與簡中名完全相同。心相的中可信度來自指定資料夾內的純數字 PNG 檔名與 Wiki ID 相同。 |
| 實際畫面相符 | 資產內容及 Wiki 示圖在本次都未開啟。畫面與單一資產的對應、裁切、色彩與顯示時機仍待驗證。 |
| 授權 | 固定的資產樹沒有授權檔，README 沒有給出重用授權。Wiki 的示圖紀錄引用 Fandom 頁面並將遊戲圖像歸屬 Bluepoch。公開可查閱的路徑與影片連結未提供轉載素材的授權。 |

## 全樹分類

每條 Git 檔案路徑計一次。副檔名依最後一段統計，`.png` 56,714 條、`.json` 12,816 條、`.skel` 4,472 條、`.atlas` 2,133 條，其餘副檔名見 TSV。計數涵蓋同一項目可能使用的多個檔案。

| 第一層 | 檔案路徑數 |
| --- | ---: |
| `singlebg` | 38,037 |
| `live2d` | 17,736 |
| `roles` | 8,252 |
| `modules` | 4,470 |
| `singlebg_lang` | 3,781 |
| `rolesstory` | 2,078 |
| `atlassrc` | 790 |
| `atlas` | 708 |
| `video` | 348 |
| `survival` | 296 |
| `roles_bust` | 214 |
| `roles_special` | 134 |
| `bootres` | 54 |
| `mappings` | 3 |
| 根層檔案 | 2 |
| **合計** | **76,903** |

`atlassrc` 有 557 條 `ui_modules`、230 條 `ui_spriteset`，及三條共用圖集路徑。README 將 `atlas` 標為已棄用。TSV 的 UI 分組可有交疊，例如共用技能卡同時計入兩個查找入口。

## 用遊戲畫面定位 UI 資料夾

每列的路徑可用於查找對應畫面。若要判定某一檔案實際用在某一鏡，還需同版同區的畫面與可核對的資源引用。

| 畫面類型 | 資產庫的查找入口 | 畫面參照 |
| --- | --- | --- |
| 共鳴拼件、方格與數值欄 | `atlassrc/ui_modules/characterdata` 1、`characterswitch/talent` 2、`charactertalentup` 1，以及 `singlebg/charactertalentup` 14。狂想依 README 有另外的 `singlebg/characterdestiny/stone` 62。 | [玩家共鳴操作 00:50](https://youtu.be/unRJIGFdYPU?t=50) · [拼件詳情 01:30](https://youtu.be/unRJIGFdYPU?t=90) |
| 選角、肖像與編隊 | `atlassrc/ui_modules/character` 2、`herogroup` 與 `herogroup_2` 各 1。另有 `singlebg/headicon_img` 445、`headicon_small` 4,574。 | [官方《後驗者聚落》00:34](https://youtu.be/5xxsbasFA0w?t=34) · [玩家角色庫 02:30](https://youtu.be/IVnuVaIwH1s?t=150) |
| 技能、戰鬥手牌 | `atlassrc/ui_common_1/com_skillcard` 1，`atlassrc/ui_spriteset/fight_skillcard` 及 `_2` 至 `_4` 合計 4，`singlebg/fight` 947。 | [官方《後驗者聚落》00:40](https://youtu.be/5xxsbasFA0w?t=40) · [玩家技能說明 12:10](https://youtu.be/IVnuVaIwH1s?t=730) |
| 心相圖與介面 | `singlebg/equipment` 380、`singlebg/equip_defaulticon` 165，以及 `atlassrc/ui_modules/equip` 1。 | [Wiki 心相示圖來源索引](https://github.com/workingyuanyuan/reverse1999-wiki/blob/54f507a228946e52d6c4385cf903dc1e8ebf1566/records/art-psychubes.json) |
| 場景、故事背景與活動地圖 | `singlebg/storybg` 4,929、`modules/dlc_share/singlebg/storybg` 1,284、`modules/dlc_share/scenes` 93，以及 `singlebg/dungeon` 1,238。 | [官方 3.0 活動介紹 05:30](https://youtu.be/iBcDfkW5ocI?t=330) · [官方《雨前漫遊指南》01:36](https://youtu.be/9DaOg4wqd_s?t=96) |

官方影片的畫面構成可用作設計參考。《後驗者聚落》和《雨前漫遊指南》的示範可見開發版本字樣。活動畫面可能另有專用資料夾。

## 角色

[角色對照](arcanists.tsv) 有 145 行資料，含 Wiki 的 143 筆和資產映射獨有的 2 筆。每行的 Spine、替代 Spine 和 Cubism 欄分別計算映射指向且在固定樹存在的不同目錄。映射網址裡的 `master` 只用來提取相對路徑。頭像、立繪、衣著及狂想石像欄，以對應資料夾中完整檔名等於映射衣著 ID 的 `.png` 計數。簽名分開查映射路徑、角色 ID 和 `characterget` 子目錄。

- 143 個 Wiki 角色都有立繪、中頭像、小頭像、荒原頭像、衣著小頭像和手冊頭像各至少一條對應路徑。441 條立繪路徑在衣著 ID 規則內，加上 4 條未按此規則配對的立繪路徑，共 445 條。
- 11 筆英文名不同，但角色 ID 與簡中名均一致。行內可由「英文名相同」欄找出 `37`、`6`、`avgust`、`ezra`、`j`、`jessica`、`kaalaa-baunaa`、`liang-yue`、`matilda`、`vila`、`yenisei`。核對命名時，以 Wiki 的用戶端語言來源和資產映射中的角色層級名稱分別回查。
- 資產映射獨有的 `3999` 標為 APPLe，與 Wiki 已連結的 `3028` 共用映射簽名，但各有衣著 ID。`9998` 標為 Machine D III，其簽名檔名也與角色 ID 不同。兩者保留獨立 ID、空白 slug。可用固定的用戶端角色及衣著表回查兩個 ID 的分類。Wiki 的 `3029` Schneider 正常對應，Wiki 將這筆標為不可操作角色。 [角色映射](https://github.com/myssal/Reverse-1999-CN-Asset/blob/8f0d6c2ce64ffcd82d6e60279e90a14d950a6818/mappings/ArcanistMap.json) · [Wiki Schneider 條目規則](https://github.com/workingyuanyuan/reverse1999-wiki/blob/54f507a228946e52d6c4385cf903dc1e8ebf1566/AGENTS.md)
- 447 筆映射衣著的主 Spine 和替代 Spine 欄都指向固定樹中的目錄。Cubism 欄有 56 筆有效目標、118 筆只填到根目錄、273 筆指定了樹中不存在的目標。程式另列 276 個具有完整同號數字片段的候選資料夾，排除任何已被映射點名且存在的資料夾。以 `3003` 為例，衣著 `300302` 已明確映射到含 `300303` 的資料夾。回查衣著時先用明示欄位，再核對同一建置的衣著表和目錄。
- `aisling`、`bozzetto`、`evelyn`、`ogail` 沒有 Wiki 示圖紀錄，四筆都有對應的立繪路徑。Wiki 的 Fandom 示圖出版來源和資產庫立繪的實際內容應各自核對。

## 心相

[心相對照](psychubes.tsv) 有 195 行資料。欄位各自按 `<ID>.png` 核對 `singlebg/equip_defaulticon`、`singlebg/equipment/icon`、`singlebg/equipment/suit` 的直接子檔案。心相圖示與 `suit` 沿用資產庫路徑命名，實際畫面用途仍待核對。

- 116 筆 Wiki ID 在三欄皆為 1，例如 `1501`（`brave-new-world`）和 `4103`（`a-free-heart`）。
- 79 個純數字檔名沒有 Wiki 心相 slug，例如 `1`、`100099`、`1583`。其檔案數按三欄分別為 49、55、73。可回查 Wiki 固定的 `equip.json`、`equip_skill.json`。該 Wiki 的收錄條件會檢查心相的增幅資料。未逐筆核定各孤例是否符合收錄條件。 [Wiki 心相收錄條件](https://github.com/workingyuanyuan/reverse1999-wiki/blob/54f507a228946e52d6c4385cf903dc1e8ebf1566/pipeline/psychube.py)
- `1002_equip.png`、`1571_1572.png` 及 `suit` 內的 `15281.png` 分屬帶文字後綴、帶兩個數字區段、純數字檔名。前兩條排除在 ID 對照外。第三條保留為資產庫獨有數字，未透過截斷與 `1528` 合併。這類圖需查用戶端引用欄位，或查有來源的心相介面畫面。
- 7 筆 Wiki 心相沒有獨立的 Fandom 示圖紀錄，但三個目錄均有同號檔名。`atop-the-tempest`、`dressing-up-the-truth`、`flows-in-all-things-alike`、`living-in-the-moment`、`the-coffin-of-purity`、`the-path-to-perfection`、`to-choose-against-fate`。

## 重跑

以 Python 3.9 以上及 Git 執行。兩個本機 Git 資料庫須含程式固定的提交。資產庫可用 `git clone --no-checkout --filter=blob:none`，直接解析樹時無須取素材檔。Git 可能為映射 JSON 取回單一 blob。輸出是統計、識別碼、slug 及核對狀態。

```sh
python3 match.py /path/to/Reverse-1999-CN-Asset /path/to/reverse1999-wiki --out /path/to/results
```
