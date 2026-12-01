# Issue #5 — 固定 A01–J05 稽核與結案證據

查核日期 2026-12-02（臺灣時間）。遠端 `refs/heads/main`、本機 `origin/main` 與研究基準均為 `fcee583bea851c9372c51a26a2ceb5fd2c7707b8`。

## 建議 `NEEDS_OWNER_DECISION`

維持 [#5](https://github.com/Reese-max/ninax-line-hermes/issues/5) 開啟、`NOT CLEAN 0/2`。已知三個產品問題的修正都已合併，GitHub 也記錄三案已關閉。現有資料支持先做實機驗收，暫無重做這三項功能的依據。擁有者需決定能否安排既有隔離 LINE 測試頻道、手機操作者和兩位獨立稽核執行者，以及接受哪些日期、部署與版本可作為當輪證據。若現在無法安排，延後 CLEAN 並保留驗收缺口。若測試重現產品問題，再用最小重現決定是否開獨立修正單。

## 後續合併回答了哪些問題

| Issue #5 的項目 | 目前證據 | 裁決 |
| --- | --- | --- |
| #1：編輯、重送、舊摘要失效 | [#1](https://github.com/Reese-max/ninax-line-hermes/issues/1) 已關閉，[PR #13](https://github.com/Reese-max/ninax-line-hermes/pull/13) 已合併。`video-loop/work/profile/plugins/line-platform/__init__.py:83` 將編輯導入生命週期，`video-loop/work/profile/plugins/line-platform/line_input_lifecycle.py:193` 處理輸入。`tests/test_line_input_lifecycle.py:127` 起覆蓋重送、編輯和亂序，`:485` 驗證過期修訂的傳送閘門。 | 原始未實作的判定已過時。仍缺 LINE 實際群組編輯、重送與手機顯示收據。 |
| #4：計費抓片需要一次性肯定授權 | [#4](https://github.com/Reese-max/ninax-line-hermes/issues/4) 已關閉，[PR #9](https://github.com/Reese-max/ninax-line-hermes/pull/9) 已合併。`video-loop/work/profile/hooks/video_recovery.py:339` 與 `:405` 是授權和抓取入口。`tests/test_metered_authorization.py:54` 驗證無授權零提交，`:106` 驗證有效授權只准一次 stub 提交，`:215` 驗證總開關。 | 原始缺少肯定授權的判定已過時。以 stub 與禁計費路徑驗證安全邊界。歷史兩筆 Bright Data 完成紀錄及費用未知仍保留（`README.md:5`）。 |
| #8：Push 逾時與冪等重試 | [#8](https://github.com/Reese-max/ninax-line-hermes/issues/8) 已關閉，[PR #10](https://github.com/Reese-max/ninax-line-hermes/pull/10) 已合併。`video-loop/work/profile/plugins/line-platform/__init__.py:436` 建立穩定 UUID，`:470` 傳給原生客戶端，`video-loop/work/hermes/plugins/platforms/line/adapter.py:253` 與 `:263` 處理有 accepted ID 的 `409` 和 Push 標頭。`tests/test_line_push_retry.py:127`、`:155`、`:173` 覆蓋相同請求重試、`409` 與 Reply 模稜兩可的邊界。 | 原始缺少重試鍵的判定已過時。fake transport 可以證明傳輸行為，手機需另有收據。 |
| Hosted CI 原本零步驟 | 舊版 [run 34169961169](https://github.com/Reese-max/ninax-line-hermes/actions/runs/34169961169) 的三個 job 都是 `runner_id=0`、`steps=[]`。10 月留言所述 [run 37623924921](https://github.com/Reese-max/ninax-line-hermes/actions/runs/37623924921) 成功，對應較早的 `16c8fc4`。目前 SHA 的 10 月 21 日 [run 39529894043](https://github.com/Reese-max/ninax-line-hermes/actions/runs/39529894043) 是成功的 push run，已逐 job 核對 `offline`、`hermes-contract`、`pipeline-windows` 的具名執行步驟均成功；API 目前沒有列出可下載 artifacts。工作定義見 `.github/workflows/check.yml:18`、`:31`、`:70`。 | exact-head hosted 執行已補上。舊零步驟只能證明缺少執行，未提供產品失敗或 GitHub 端根因的證據。 |
| 真實 LINE 手機、錯誤路徑及兩輪稽核 | `evidence/final-verification.json:20` 與 `video-loop/evidence/production-check.json:23` 記為待驗。歷史 `video-loop/evidence/goal-verification.json:213` 記錄未送真實 LINE，`:382` 是零計費 provider 收據，`:610` 仍無已確認的手機實收。 | 本次查閱的 repo、issue 與 PR 未提供對應本版的已脫敏收據。舊健康檢查、localhost 送達和 Hosted CI 各自限於所測路徑。 |

[PR #11](https://github.com/Reese-max/ninax-line-hermes/pull/11) 新增第三輪及稽核文件測試，報告仍明列 `NOT CLEAN 0/2`（`.github/quality-audits/2026-09-29-1916Z-50-persona-audit-round-3.md:129`）。[10 月 21 日擁有者留言](https://github.com/Reese-max/ninax-line-hermes/issues/5#issuecomment-6306059091)確認 tracker 保持開啟。[PR #14](https://github.com/Reese-max/ninax-line-hermes/pull/14) 仍開啟，檔案只處理 #6 的原生 YouTube 研究。#5 的結案問題仍有缺口。

## 外部規範與適用範圍

- **固定 persona 與 CLEAN**。透過 GitHub blobs API 重新取回兩個固定物件，並比對目前路徑的 blob，兩份內容皆未變動。固定規範第 13–19 行要求 P0/P1/P2 有明確處置、針對最新 default SHA 重跑完整 50 persona、靜態可驗證項目無新可重現問題、驗證適用的成功／失敗／手機路徑，且連續兩輪無新增 P0/P1/P2。第 102–113 行涵蓋首次理解到失敗注入與信任的十個維度。Quality v2 第 48、52–58 行要求獨立執行與按路徑認定證據，缺證可阻擋 CLEAN。查閱 2026-12-02。[固定規範 `6e3499d…`](https://github.com/Reese-max/autodev-ng/blob/11b8be2b84d20c2234142f0542b5f05d31891abc/docs/portfolio-audit/2026-09-06-50-persona-audit.md#L11-L26) [Quality v2 `8167e107…`](https://github.com/Reese-max/autodev-ng/blob/4aa5c0469994b6dc008614d967e32f5b1e1c93fd/docs/portfolio-audit/2026-09-14-issue-quality-v2.md#L42-L58)
- **LINE 編輯與重送**。官方現行表格仍只在群組聊天列出文字編輯 `messageEdited`，編輯使用不同 reply token；同一 webhook 的重送保留 `webhookEventId`，`deliveryContext.isRedelivery` 會變，抵達順序可能與 `timestamp` 順序不同。重送預設關閉，啟用後也無保證，且 LINE 未公布重試次數或間隔。相較歷史稽核的核心判斷，查閱版本仍支持區分編輯和重送。查閱 2026-12-02。[LINE Webhook 指南](https://developers.line.biz/en/docs/messaging-api/receiving-messages/) [LINE Edit event](https://developers.line.biz/en/reference/messaging-api/nojs/#edit-event)
- **LINE Push 重試**。官方現行契約要求從首次支援的請求就附上 retry key，24 小時有效期內只重試相同內容與對象。已接受的同鍵請求以 `409` 和 `x-line-accepted-request-id` 回報。這與 Round 2 的 API 接受邊界一致。查閱 2026-12-02。[LINE Retry failed API requests](https://developers.line.biz/en/docs/messaging-api/retrying-api-request/)

## 本機離線實驗

從 repo 根目錄執行 `python -X utf8 -B docs/research/issue-5-offline-probe.py --basetemp <尚未存在的暫存目錄>`，需已安裝 `pytest`。本次使用 Windows、Python 3.11 的 pytest 9.1.1。腳本與[原始輸出](issue-5-offline-output.txt)一併保存。

- 三輪各有 `50/50` 個固定且不重複的 ID，三輪均檢查 `e2c4785fbb222ddd1a2d54b6eb5ae3058418f4e6`，與目前 `main` 不同。此測量驗證歷史記錄的矩陣內容，未執行新一輪 persona 稽核。
- 13 個測試通過，exit 0，包含 7 個稽核文件測試及 6 個合成輸入生命週期案例。`tests/test_quality_audits.py:33` 驗證固定 ID，`:69` 的未來 CLEAN 是測試假資料。
- 初次嘗試的 Windows 計費 fixture 因 `video-loop/work/profile/hooks/video_evidence.py:3` 需要 POSIX `fcntl`，收集階段退出 2。正式重跑明確記為未執行，POSIX 上腳本可追加該組 stub 測試。Native Push fixtures 需要固定 Hermes 環境，本機未跑；exact-head 的 hosted Hermes job 及 `video-loop/check_ci.py:47` 證明該工作有執行 native fixture 路徑。該指令未列 `test_metered_authorization.py`。所有本次離線案例均使用合成輸入。

## 擁有者驗收草案

| 執行者 | 最小情境 | 通過憑證 |
| --- | --- | --- |
| 維運者＋手機操作者 | 使用既有隔離測試頻道與可記錄的部署版本，將可公開短片送給 bot，在手機核對重點、片尾和來源，再追問「完整一點」。用長片案例驗證「繼續摘要」，涵蓋片源不支援／中斷時的錯誤回復。設定 `NINAX_DISABLE_METERED_FETCH=1`，全程保持零計費提交。 | 匿名測試代號、時間、部署與產品 SHA、手機版本、脫敏畫面、對應 turn/delivery 狀態及零 provider POST 收據。`video-loop/OPERATIONS.md:79` 有既有手機流程。 |
| 維運者＋手機操作者 | 在測試群組編輯原始文字。安排一例編輯先於舊工作交付，讓過期回覆可被明確檢查。如測試頻道可在不影響他人的情況下觀測 LINE 真實重送，取得同一事件的原始及重送各一份。未收到實際重送時，保留未驗證，另外標明任何離線重播。 | 維持跨收據可比對的遮罩 ID、事件類型、`isRedelivery`、UTC 時間、修訂頭、工作數、過期送達閘門結果與手機對應畫面。編輯產生新修訂，重送同一事件不新增工作，已被取代的未交付答案不出現。 |
| 維運者 | 在隔離環境用 stub 分別驗證 Push 逾時、同鍵 `409`、一般 `4xx` 和模稜兩可的 Reply，並用 POSIX 計費 fixtures 驗證無授權零提交及有效授權僅用一次。任何真實 Push 只能由擁有者另行核准並在既有額度內測試。 | Push 重用相同 UUID、內容和收件者，`409` 必須有 accepted ID；一般 `4xx` 終止、模稜兩可的 Reply 無 Push fallback。記錄 stub POST 計數及授權消耗。手機 Push 收據僅憑手機實際觀察取得。 |
| 兩位獨立稽核執行者＋擁有者 | 手機證據齊備後，各自從固定協議與同一個最新 default SHA 獨立執行 A01–J05。每輪重新檢查 #1/#4/#8 原觸發及相鄰路徑，涵蓋十項維度，並盤點適用 P0/P1/P2。若版本變動，重核收據與 SHA 的適用性。 | 各輪保留執行者、時間、SHA、50 筆情境／期望／觀察／證據類型、部署與收據索引、問題處置及 CLEAN 判定。兩輪都達門檻且無新增 P0/P1/P2 才建議結案；任一輪出現阻擋項就保留缺口。 |

案例與收據需去除憑證、reply token 和個資。歷史版本的證據保留原日期與範圍。待擁有者釐清測試頻道與獨立執行者，才能驗證 CLEAN；若僅有本報告，狀態維持 `0/2`。

Refs #5
