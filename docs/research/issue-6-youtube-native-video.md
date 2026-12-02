# Issue #6：公開 YouTube 原生影片分析的研究結論

**建議 RECOMMEND_DROP（REJECT 原提案）。** 保留現行流程。「在 Bright Data／Apify 前加入 Gemini，以省掉公開 YouTube 的計費擷取」在目前 baseline 沒有可取代的 YouTube 計費步驟。現有 cascade 可能叫到名為 `single_metered_fetch` 的階段，但接手的函式會在讀憑證、讀取既有任務收據與呼叫供應商之前以 `metered_source_not_supported` 拒絕 YouTube。把獨立的「局部語意證據能否省一次本機影音下載」視為另一個待證的價值，只有擁有者確認有實際案例時才值得再做隔離試驗。

查核日期 2026-12-02（Asia/Taipei）。研究基準 `fcee583bea851c9372c51a26a2ceb5fd2c7707b8`，與當日查到的 `origin/main` 一致。[Issue #6](https://github.com/Reese-max/ninax-line-hermes/issues/6)

## 合併紀錄與現行路徑

- #6 仍是 OPEN，GitHub 沒有留言。原 issue 的兩個 Git 基準都在 `video-loop/work/profile/hooks/video_recovery.py:337–341` 限制計費擷取只接受 Instagram，在 `video-loop/work/profile/hooks/video_takeaway_cascade.py:141–144` 嘗試執行 `--fetch`。現行基準的擷取限制在 `video-loop/work/profile/hooks/video_recovery.py:409–411`，授權限制在同檔 `348–350`。#9 修正 #4 的單次計費授權，#13 與 #10 屬 LINE 輸入／推送，#11 是稽核。逐份查其範圍與目前程式碼，仍無 #6 的 Gemini 實測或等效性證據，因此交付研究報告。[原 issue 的 HEAD](https://github.com/Reese-max/ninax-line-hermes/blob/638274194335a28d2d388bae21b20f2214039dfc/video-loop/work/profile/hooks/video_recovery.py#L337-L341) · [原產品基準](https://github.com/Reese-max/ninax-line-hermes/blob/e2c4785fbb222ddd1a2d54b6eb5ae3058418f4e6/video-loop/work/profile/hooks/video_recovery.py#L337-L341) · [PR #9](https://github.com/Reese-max/ninax-line-hermes/pull/9) · [PR #13](https://github.com/Reese-max/ninax-line-hermes/pull/13) · [PR #10](https://github.com/Reese-max/ninax-line-hermes/pull/10) · [PR #11](https://github.com/Reese-max/ninax-line-hermes/pull/11)
- 現行流程優先使用已綁定來源且足夠的快取，無可用工作時跑 `--local-only`；缺影音或時長不符時，依剩餘時間搜尋、比對候選、刷新原來源 metadata 及重新分析。階段名稱只記錄呼叫嘗試，供應商是否可用由共用入口判定。vendor 管線另有 `--no-video` 的 YouTube 字幕路徑，現行 cascade 的首次擷取未加該旗標。候選有足夠語音可先做字幕對齊，否則符合條件時可用本機候選影音比對，驗證不符會留下拒絕紀錄。`video-loop/work/profile/hooks/video_takeaway_cascade.py:105–153`、`video-loop/vendor/video-pipeline/pipeline.py:5764–5786`、`video-loop/work/profile/hooks/video_recovery.py:254–318`。
- `metered_fetch()` 先檢查 kill switch，再用收據鎖進入 `_metered_fetch()`。授權與擷取各有 Instagram 限制。對該平台，新提交需有效且未用過的來源綁定授權，提交前即持久化消耗狀態。已提交的任務可輪詢，結果不明時不得重送，回收結果仍核對來源。`video-loop/work/profile/hooks/video_recovery.py:325–376、379–455、465–505`。#4 的授權修正已有獨立合併與該 PR 的驗證紀錄。[PR #9](https://github.com/Reese-max/ninax-line-hermes/pull/9)
- 本機 `identity()` 解析平台、ID 與正規化 URL，`matches()` 比對平台和 ID。`snapshot()` 分別檢查時間碼、媒體雜湊及檔案戳記、音訊處理範圍、取樣畫面與證據缺口，再產生穩定證據 ID。獨立稽核查來源、引用與必要項目覆蓋，只有通過才核定摘要，未通過的輸出走通知。模型回傳 URL 或合理的時間碼，只能列為供核對的候選。`video-loop/work/profile/hooks/video_evidence.py:121–148、173–200、203–321`、`video-loop/work/profile/hooks/video_review.py:232–249、308–326`、`video-loop/work/profile/hooks/video_workflow.py:24–61`。

## 重新查核外部證據

以下連結均於 2026-12-02 查閱。

| 來源 | 查閱結果 |
| --- | --- |
| [外部雷達](https://github.com/Reese-max/autodev-ng/blob/main/docs/competitive-intelligence/2026-09-16T080050Z-external-radar.md#c-new-technology--gemini-agentic-video-understanding--direct-public-youtube-url-input) | 透過 GitHub contents API 讀回 blob `52009b3a2f4fafa41ff8ca1c77dee754f97bc54c`。它提出能省一個擷取步驟的假設，並明載欠缺 NINAX 實測。其流程圖中 YouTube 計費擷取的解讀需按上節的 Instagram 限制修正。 |
| [Interactions 影片指南](https://aistudio.google.com/docs/video-understanding#youtube)／[GenerateContent 影片指南](https://aistudio.google.com/docs/video-understanding?generate-content=true#youtube) | issue 的 Google 文件連結已轉至 AI Studio 文件。兩版仍把直傳 YouTube URL 列為 Preview，並在該段落註明目前可免費使用，定價及限制可能變動。只支援公開影片，私人或不公開影片排除。Interactions 指南仍列免費層 YouTube 影片每日 8 小時，另有按專案、模型及用量層級的限制。[配額說明](https://aistudio.google.com/docs/rate-limits#how-rate-limits-work) |
| [2026-09-01 發行紀錄](https://aistudio.google.com/docs/changelog#09-01-2026)／[2026-10-08 模型變更](https://aistudio.google.com/docs/changelog#10-08-2026)／[現行 Agentic 指南](https://aistudio.google.com/docs/video-understanding#agentic-video-understanding) | 原紀錄所列 3.7 Flash、3.6 Flash 和 3.5 Flash-Lite 確實發布過 agentic 模式。3.7 Flash 隨後棄用，舊請求會被轉至 3.8 Flash。靜態模式預設每秒取樣一幀，agentic 模式按需取片段，長片可少用輸入 token，但實際消耗隨查詢、取樣與工具步驟改變，短片也可能延遲更高。官方長片數據無法推算這兩個 NINAX 案例的結果。 |
| [3.5 Flash-Lite 定價](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite)／[Gemini API 條款](https://aistudio.google.com/docs/terms#data-use-unpaid)／[Interactions 保存設定](https://aistudio.google.com/docs/interactions-overview#data-storage-retention) | 以可選的 `gemini-3.5-flash-lite` 為例，標準免費層輸入／輸出列為免費，付費表價每百萬 token 為輸入 US$0.30、輸出（含推理）US$2.50。這是模型表價，YouTube URL 功能說明與專案實際用量需分開記錄。免費服務可用輸入／輸出改善產品，且可能人工閱覽。Interactions 的 `store=false` 可關閉該物件的保存，條款中的資料用途仍需單獨確認。 |
| [2026-08-19 clipping 討論](https://discuss.ai.google.dev/t/videometadata-clipping-on-youtube-urls-no-longer-clips-audio-frames-still-clipped-20x-token-inflation-on-long-videos/178970)／[Google clipping 文件](https://aistudio.google.com/docs/video-understanding#clipping-intervals) | `COMMUNITY_SIGNAL`。發文者在 GenerateContent／3.1 Flash 系列觀察到畫面裁切仍生效、音訊疑似超出視窗，長片案例約 20 倍；討論於 2026-11-05 自動關閉，未見修復確認。現行 Interactions 文件也描述裁切參數，但示例用 File API，不能據此推定 direct URL、其他模型或現行版本已修復。 |

## 離線實驗與尚缺的驗收

[實驗腳本](issue-6-offline-probe.py) 與 [原始 JSON 輸出](issue-6-offline-output.json) 使用兩組合成工作檔。本機 `snapshot()` 讀出語音 4–6 秒與畫面 11 秒，確認各自的完整 URL、平台、ID 和時間碼。預先建立工作目錄會略過首次擷取，腳本用 stub 模擬搜尋／刷新後仍缺影音，再將 `--fetch` 的 subprocess 邊界改為同程序呼叫。兩案保留實際 cascade 分支及 `metered_fetch()`／`authorize_metered_fetch()` 的平台判斷，也都關閉 kill switch 以測到平台限制。

兩案的 `single_metered_fetch` 都回報 `metered_source_not_supported`，證據狀態維持 `partial`。兩案都沒有遠端任務收據，讀憑證與供應商 transport 的呼叫數均為 0，YouTube 授權也被拒絕。`provider_native_calls: 0` 是腳本記錄的實驗設定，腳本未接 Gemini。Windows 下使用單程序 `flock` shim，這項實驗只涵蓋來源、時間碼傳遞及平台限制，POSIX 併發鎖與 Gemini 對非公開影片的行為仍未驗證。

重跑（由 repository 根目錄執行，選一個新的工作目錄）：

```powershell
$scratch = New-Item -Path ("../issue6-replay-" + (Get-Date -Format yyyyMMddHHmmssfff)) -ItemType Directory
python -X utf8 -B docs/research/issue-6-offline-probe.py --scratch $scratch.FullName
```

| #6 驗收條件 | 本次證據 |
| --- | --- |
| 兩個已準備的公開 YouTube 來源，保留真實 URL／身分並逐項比對 | **未驗證。** 本 clone 未找到一支語音重點與一支視覺重點的完整公開 YouTube reference package。三支歷史 Shorts 是拿來對比 Instagram 原來源的候選，均未通過對齊，雜湊屬 Instagram 來源。較長的歷史實機收據也未提供此組 YouTube 參考包。`video-loop/evidence/goal-verification.json:266–396、429–535`、`video-loop/check_cross_platform.py:12–49`。 |
| 逐項比較時間碼／來源／指定缺口 | **部分驗證。** 兩個合成 reference 的 URL／時間碼傳遞已測到；Gemini 回答、相符率、是否可填補缺口未驗證。 |
| 取得實際模型版本、用量、定價層級、延遲與失敗行為 | **未驗證。** 已查當日文件，未執行實際 Gemini 影片請求，沒有專案層級用量或帳務收據，也無從判定下載節省、延遲或成功率。 |
| 不支援或失敗時不觸發計費擷取 | **現行 YouTube 邊界已離線驗證。** 合成缺影音情境使真實 Python 擷取入口拒絕 YouTube；模型回絕或逾時後的產品整合行為仍待日後驗證，現行沒有這個 Gemini 分支。 |
| 寫出 BUILD／NARROW／REJECT 決策 | **REJECT 原提案。** 維持目前的本機路徑即可避免把原始 YouTube URL 送入這個計費擷取入口。 |

## 選項與重啟條件

| 選項 | 決策 |
| --- | --- |
| 保持現行路徑 | 採用。有足夠快取時直接重用。資料不足時保有來源、影音和獨立稽核門檻，接受部分案例仍取不到完整證據。 |
| 一次原生 URL 探查 | 原案 REJECT。若擁有者提供可量測的本機下載瓶頸，可另評估 NARROW，例如短語音片段或粗略畫面定位作為候選證據，保持原本的來源與完整影音判定。只有兩類素材都證明可免去已觀測到的完整影音擷取，且通過獨立稽核與用量門檻，才有理由提後續 BUILD 設計。 |
| 直接進有授權的計費擷取 | 現行 Bright Data／Apify 入口對 YouTube 不支援。新增計費 YouTube 供應商會是不同範圍，不能拿來作為今天的基準。 |

如果要為本機下載瓶頸重開實驗，先由擁有者提供兩支**已準備**的公開 YouTube 影片與本機參考包，含原始請求 URL、正規 URL、平台＋ID、片長、檔案雜湊、已核對的字幕／影片時間區間、缺口及現行路徑的步驟收據。語音案先比既有字幕路徑，視覺案先比現有取樣畫面和本機影音。若已有可用證據，該案無需列為可省下載。

由獲授權的操作員在無 LINE／Bright Data／Apify 憑證的隔離環境執行。使用既有且已確認無計費的專案，確認條款、模型可用性、配額及當日定價後，每支先做一個同模型、同模式的同步 direct URL 請求，可先用 `gemini-3.5-flash-lite` 靜態模式比較，避免把模式差異算成素材差異。只提交已核准的公開 URL 和針對該缺口的提示。另以 deterministic stub 讓回傳不支援或逾時，記錄沒有自動使用付費傳輸、沒有產生已核定摘要。長片如需剪裁，再單獨獲准測同一 URL 的全長與短窗，核對音訊／畫面證據及分項用量後才設定成本上限。

應留存來源 manifest、可稽核的去識別化請求／原始結構化回覆與其雜湊、實際回傳的模型／版本（未提供則記未回報）、端點與模式、UTC 請求時間、完成或錯誤狀態、延遲、分項 token 與專案用量／價格證據。由獨立核對者逐筆檢查 `kind`、`start_s`、`end_s`、`claim` 與 `uncertainty`，確認來源相同、時間以全片零點為準，並預先訂出可容忍誤差。例如語音起訖各 ±2 秒，畫面事件須落在人工標註區間 ±2 秒，且同時記漏報、錯報與拒答。只由模型複誦的 URL 不構成來源證明。比對表須列出既有字幕可回答項目、Gemini 獨立補足項目及仍要下載的項目，另附每案的步驟／下載位元組收據供決策。

Refs #6
