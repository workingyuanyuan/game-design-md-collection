# Game Design MD Collection

九款遊戲，九份可以直接交給設計師或開發代理的網站設計文件。先讀正在做的那一款。需要比較做法時，再看別站怎樣解決同一個閱讀問題。

| 遊戲 | Wiki 原始碼 | 設計文件 |
| --- | --- | --- |
| 重返未來：1999 | [reverse1999-wiki](https://github.com/workingyuanyuan/reverse1999-wiki) | [Reverse-1999-design.md](Reverse-1999-design.md) |
| 藍色星原：旅謠 | [azur-promilia-wiki](https://github.com/workingyuanyuan/azur-promilia-wiki) | 待收錄 |
| 卡厄思夢境 | [czn-wiki](https://github.com/workingyuanyuan/czn-wiki) | 待收錄 |
| 二重螺旋 | [dna-wiki](https://github.com/workingyuanyuan/dna-wiki) | 待收錄 |
| 明日方舟：終末地 | [endfield-wiki](https://github.com/workingyuanyuan/endfield-wiki) | 待收錄 |
| 異環 | [nte-wiki](https://github.com/workingyuanyuan/nte-wiki) | 待收錄 |
| 白銀之城 | [silver-palace-wiki](https://github.com/workingyuanyuan/silver-palace-wiki) | 待收錄 |
| 鳴潮 | [wuwa-wiki](https://github.com/workingyuanyuan/wuwa-wiki) | 待收錄 |
| 絕區零 | [zzz-wiki](https://github.com/workingyuanyuan/zzz-wiki) | 待收錄 |

## 增修一站

在對應 Wiki 做視覺或互動改動時，從[收錄提綱](CONTRIBUTING.md)建立或更新根目錄的 `<Game>-design.md`，向本庫提 PR，兩邊互貼連結。初次收錄時把上表的「待收錄」改成文件連結。畫面證據、測量方法和大型清單放在 `research/<game>/`，主文件要能單獨閱讀。

共用的是查證、呈現與驗收方法。用各款遊戲自己的畫面決定色彩、字型、空間和動態。未收錄的八站沒有繼承任何預設皮膚。

## 重返未來：1999 的研究材料

截至 2026-12-27，四個官方頻道列出 2,537 個影片 ID，其中 3 個為預定直播。[第一批](research/reverse-1999/samples.tsv)與[補充批次](research/reverse-1999/cuts.tsv)共抽看 303 支官方影片的影格，另有 3 支玩家錄影。未全片連續觀看或聽音軌。研究重點是如何把畫面轉化成可查閱的介面。

- [畫面觀察與時間碼](research/reverse-1999/evidence.md) · [跨語剪輯與版面](research/reverse-1999/cuts.md)
- [資產索引與對應限制](research/reverse-1999/assets.md) · [正式站傳輸與建置實測](research/reverse-1999/metrics/baseline.md)
- [以真實 Wiki 驗證 Kage 的五個實驗](research/reverse-1999/kage.md)

本庫是非官方研究。片目中的顯示標題來自各官方 YouTube 頻道，權利歸原權利人。影片連結、內容識別碼和檔案路徑僅用於查證。遊戲內容的權利由各權利人保留。
