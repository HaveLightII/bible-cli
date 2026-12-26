# Ctrl+C 優雅退出交接紀錄

## 2026-12-26 TUI Ctrl+C 優雅退出（0.5.4）

- 使用者回報 0.5.3 實機測試通過，並指示加入 Ctrl+C 優雅退出、發布 0.5.4。
- 實作三條路徑：`handleKey` 收到按鍵碼 3（`\x03`，終端機 ISIG 關閉時）直接回傳結束，任何模式含搜尋輸入與指令列皆然；`App.run` 主迴圈捕捉 `KeyboardInterrupt`（SIGINT）後正常返回；`runTui` 捕捉 `curses.wrapper` 外層的 `KeyboardInterrupt`（初始化階段）。TUI 以離開碼 0 結束，終端機由 curses 還原。CLI `main` 捕捉 `KeyboardInterrupt` 以離開碼 130 結束，不印 traceback。程式內說明與 README 按鍵表已同步。
- 驗證：新增測試 3 項（各模式 Ctrl+C 結束、主迴圈 KeyboardInterrupt、CLI 離開碼 130），全部 111 項測試通過。pty 實測（真實 `bible.db`）：送 SIGINT 與 ISIG 關閉時送 `\x03` 位元組皆以離開碼 0 結束、無 traceback。
- 狀態：0.5.4 已於 2026-12-26 依使用者指示發布 PyPI（https://pypi.org/project/bibletool/0.5.4/），標籤 `v0.5.4` 指向 commit `bdf3337`。release workflow run 51893456186 建置成功但 Publish to PyPI 因 Trusted Publisher 未設定失敗（同 0.5.2／0.5.3），改以裝置 uv 儲存憑證 `uv publish` 上傳本機成品（wheel 82,575 bytes，SHA-256 `c511e4a7e8316a6b6c2d50ad3c060b08653c8dbce6628f879ef469debe7114ae`；sdist 90,608 bytes，SHA-256 `8ced98e6985be6c829e432cb577313c0cf8ac6ffd4e9911e453fbb727cc50210`），PyPI 公布大小與雜湊一致；裝置 `bible` 已更新至 `bibletool[logic]` 0.5.4。tests run 51893451935 已完成 10 組全數成功、5 組 macos queued，HANDOFF 紀錄推送觸發 concurrency 取消並啟動新 run 驗證完整矩陣。

# 本章搜尋與方向鍵修正交接紀錄

## 2026-12-26 TUI 本章搜尋、搜尋範圍選擇與方向鍵修正（0.5.3）

- 方向鍵亂字根因：`handleKey` 把 `get_wch` 回傳的字元與 curses 特殊鍵碼一律轉成整數，文字輸入處理以 `ch >= 32` 判斷可插入字元，`KEY_LEFT`（260）等鍵碼被 `chr()` 轉成 `Ą`、`ą`、`ă`、`Ă` 插入搜尋關鍵字。修正：`handleKey` 記錄 `_keyIsChar` 區分字元與特殊鍵，新增共用 `_editText(text, cursor, ch)` 供搜尋畫面、指令列與設定編輯使用，`←`／`→` 移動游標、Home／End 首尾、Delete／Backspace 刪除、Ctrl+U 清除、游標處插入；搜尋畫面與指令列以反白顯示游標。搜尋畫面 `↑`／`↓` 改為切換查找範圍。
- 本章搜尋：新增搜尋範圍狀態 `searchScope`（`all`／`chapter`）與 `searchScopeBook`／`searchScopeChapter`（納入歷史快照，模組切換時清除）。讀經／章節畫面按 `f` 或 `Ctrl+F` 於指令列預填 `:search-chapter ` 直接輸入關鍵字；指令另有 `:find-chapter` 與 `:search --chapter`。按 `/` 開啟搜尋畫面（不再直接跳舊結果），關鍵字下方顯示「全經文／本章（書卷 第N章）」選項，以 `↑`／`↓`、Tab、Ctrl+F 或滑鼠點選切換；不在章節內時本章選項標示不可用。搜尋執行共用 `_execSearch` 依範圍過濾結果，結果標題標示「本章 書卷 第N章：關鍵字」，恢復本與 Strong 皆適用，多字串交集／`--exclude`／`-e` 邏輯不變。
- 驗證：新增測試 4 項（方向鍵編輯不插入亂字、搜尋範圍選項顯示與本章過濾、指令列本章搜尋含 Ctrl+F、Strong 本章搜尋），全部 108 項測試通過。pty 實測（100x30、真實 `bible.db`）：搜尋畫面顯示範圍選項，方向鍵不產生亂字、`↓` 切至本章後搜尋「起初」得本章 1 筆，`f` 指令列搜尋「神創造」得本章 1 筆。版號升至 0.5.3，CHANGELOG、README 按鍵表與程式內說明已同步；本機建置 wheel 82,486 bytes（SHA-256 `08c975b8b90524c00e03bcb00562c3f11bc3bfff336459dd44a235a7f33452f6`）與 sdist 90,233 bytes（SHA-256 `e650dfa6efec2f533544ca3cdca4b4966ce05556c3fa1bce2d590a8b5d15bd09`），twine check 通過。
- 狀態：0.5.3 已於 2026-12-26 依使用者指示發布 PyPI（https://pypi.org/project/bibletool/0.5.3/），標籤 `v0.5.3` 指向 commit `341e0f8`，tests run 51883480339 15 組矩陣全數成功。release workflow run 51892689382 建置成功但 Publish to PyPI 因 Trusted Publisher 未設定失敗（同 0.5.2），改以裝置 uv 儲存憑證 `uv publish` 上傳本機成品，PyPI 公布大小與 SHA-256 與本機一致；裝置 `bible` 已更新至 `bibletool[logic]` 0.5.3。

# 章節點擊修正交接紀錄

## 2026-12-26 TUI 章節點擊開錯章修正（0.5.2）

- 根因：`src/bibletui/tui/draw.py` 的 `_drawChaptersFor` 以 `(y, col)` 為鍵記錄每章位置，但 `src/bibletui/tui/keys.py` 的 `_handleMouse` 在 `chapters` 與 `strong_chapters` 模式只比對列 `y`、忽略欄座標，取同列第一個項目，因此點同列較後面的章會開啟該列第一章。
- 修正：新增 `_clickChapterFor(world, y, x)`，以 `(y, x // 8)` 直接查 `clickMap` 並核對 `chapterClickTag`，恢復本與 Strong 章節清單共用；點到無章節的格子不動作。
- 驗證：新增 `tests/test_tui_read.py` 的 `test_clickChapterUsesClickedColumn`，修正前點第 4 章實際開啟第 1 章（`1 != 4`），修正後第 4、9 章與 Strong 第 8 章皆正確。全部 104 項測試通過（Python 3.14.4，`python3 -m unittest discover -s tests`）。pty 實測（100x30、真實 `bible.db`、暫時資料目錄）以 SGR 滑鼠序列點擊創世記第 10 章，正確開啟第 10 章，`Q` 正常離開（離開碼 0）。
- 狀態：修正 commit `a5c0179` 已 push 至 `main`；其後依使用者指示增版 0.5.2 發布 PyPI，版本提交 `de704c2`（標籤 `v0.5.2`）已 push。本機測試 104 項全過，成品 `bibletool-0.5.2-py3-none-any.whl`（81,029 bytes，SHA-256 `59f90061ee25bcb4e420d86b5868d8bdc06cf366648725b6ad79ae0ed7f04485`）與 `bibletool-0.5.2.tar.gz`（88,080 bytes，SHA-256 `e71afb18b838df52cbe34b05b022ab83258c0558514219388974cad0b079902b`），twine check 通過。release workflow（run 51882094360）建置成功，Trusted Publisher 上傳仍回 403（專案未設定），改以裝置 uv 儲存的 PyPI 憑證 `uv publish` 上傳同一批本機成品，PyPI 公布大小與雜湊一致，requires_dist 含 logic extra。PyPI：https://pypi.org/project/bibletool/0.5.2/ 。隔離 venv 驗證預設安裝 `bible --version` 為 0.5.2、`bible logic` 給安裝提示（離開碼 2），logic extra 安裝正常。裝置已以 `uv tool install --force --refresh "bibletool[logic]==0.5.2"` 更新，`bible --version` 為 0.5.2。
- tests workflow 既有失敗已修正：workflow 原以 `pip install .` 安裝未含 logic extra，`tests/test_logic.py` 匯入 `bibletui.logic.query` 時缺 `packaging` 而載入失敗（run 51882093828 14／15 組失敗）；依使用者指示改為 `pip install ".[logic]"`（commit `7cbe438` 已 push），run 51882504190 已完成 14 組全數成功，macos-latest／Python 3.13 一組長時間 queued 未分配執行機，其後因 0.5.3 推送觸發 concurrency 取消，0.5.3 的 tests run 51883480339 其後 15 組全數成功，完整矩陣驗證完成。

# 邏輯庫查詢功能交接紀錄

## 2026-12-25 README 過時敘述修正（未發版）

- README「版本」一節移除寫死的「目前版本為 0.3.0」（自 0.3.0 起未隨後續發版更新，PyPI 0.5.1 頁面內文仍顯示 0.3.0），改為「可用 `bible --version` 確認目前版本」，避免每次發版再過時；附錄按鍵表補 `l`／`L` 邏輯檢視一列（需 logic extra 與邏輯庫）。其餘版號敘述皆為歷史紀錄（0.3.1 改名遷移、0.2.0 實測），查核後維持不動。
- 依使用者指示直接 commit 並 push，不發版、不動版號；PyPI 專案頁於下次發布時一併更新。

## 2026-12-23 TUI 邏輯檢視窄寬排版修正（0.5.1）

- 使用者以手機終端機截圖（窄寬約 40 欄）回報排版問題：標題列截斷、欄位續行頂格、定理名與路徑擠同一行任意斷行、命題間無分隔。修正：`src/bibletui/tui/text.py` 新增 `textWidth`／`wrapHanging`（東亞寬字元寬度 2、懸掛縮排）；`src/bibletui/logic/query.py` 改為結構化資料加寬度感知呈現（`refLogicView`／`formatLogicView`／`formatLogicTitle`），標題窄寬縮寫為「邏輯檢視 創 1:1 · 4註 · b返回」、命題標題與主張分行、欄位續行對齊內容起始欄、定理短名與路徑分行（窄寬只顯示檔名:行號，寬寬顯示完整名稱與 `logic/` 路徑）、命題間空行、註間分隔線。TUI text_view 支援 formatter 依終端寬度重排（resize 亦然），一般文字檢視同步採懸掛縮排。CLI `bible logic` 同步相同排版並依終端寬度折行。
- 驗證：新增測試 3 項（40／80／120 欄格式化寬度與縮排、wrapHanging、窄寬 draw 標題與行寬），全部 103 項全過。tmux 以 40／80／120 欄、暫時資料目錄、`BIBLE_LOGIC_DB` 指向真庫唯讀實測創世記 1:1 邏輯檢視：標題完整、續行對齊、定理分行、空行分隔皆正確，`b` 返回、`Q` 離開正常。2026-12-23 依使用者指示 push（7f0c7b1..8a4dac1）並發布 0.5.1（標籤 v0.5.1，版本提交 f70fab1）：本機測試 103 項全過，成品 bibletool-0.5.1-py3-none-any.whl（81,026 bytes，SHA-256 f34c3a93b498bdd31cfec1499a6a2e36d7441c1bb8b66784b374783100a6e2ba）與 bibletool-0.5.1.tar.gz（87,750 bytes，SHA-256 bd7f8e265171fd1ee0e6dd44c23090941f1e1e81aecbf319268ffbba76eff54e），twine check 通過，隔離 venv 驗證預設安裝 bible logic 給提示（離開碼 2）、logic extra 可查邏輯庫。release workflow（run 51247275095）建置成功，Trusted Publisher 上傳仍失敗（專案未設定），改以裝置 uv 儲存的 PyPI 憑證 uv publish 上傳同一批本機成品，PyPI 公布大小與雜湊一致，requires_dist 含 logic extra。PyPI：https://pypi.org/project/bibletool/0.5.1/ 。裝置已更新至 0.5.1（uv 索引傳播延遲，首次安裝仍取得 0.5.0，--refresh 指定 0.5.1 後成功），tmux 40 欄實測 TUI 創世記 1:1 按 l 進入邏輯檢視：標題「邏輯檢視 創 1:1 · 4註 · b返回」完整、續行懸掛縮排對齊、定理短名與檔名分行，b 返回、Q 離開正常，既有恢復本閱讀正常。

## 2026-12-23 TUI 邏輯檢視（l／L）

- TUI 讀經畫面（恢復本與 Strong）按 `l` 或 `L` 進入邏輯檢視模式：以既有 text_view 顯示目前經節各註的命題判讀（P／A／C／H／N／X）、範圍、給定、另需、推論、限制、依據與定理位置，`j`／`k` 與翻頁鍵捲動，`b`／Esc 返回並保留閱讀位置（歷史堆疊）。查詢邏輯複用 `src/bibletui/logic/query.py`，已重構出 `propositionLines`／`noteLines`／`refLogicText` 供 CLI 與 TUI 共用，CLI 輸出不變。
- 按鍵衝突處理：`l` 原為讀經畫面下一章（與右方向鍵重複），改配邏輯檢視，下一章保留右方向鍵 `→`；`L` 原未占用。章節清單的 `l` 右移選取不變。說明畫面（`?`）與 README 已標示 `l`／`L`。
- extra 區隔維持：未裝 logic extra 時按 `l`／`L` 狀態列提示 `pip install "bibletool[logic]"`；未安裝邏輯庫時提示 `bible data install --from-file bible-logic-v5.db`；本節無紀錄或讀取失敗亦以狀態列提示，不崩潰。邏輯庫路徑解析與 CLI 一致（`BIBLE_LOGIC_DB`、使用者資料目錄、目前目錄）。
- 測試：新增 `tests/test_logic.py` 的 `LogicTuiTests` 5 項（refLogicText、l／L 開啟與返回保留位置、缺庫提示、缺 extra 提示、無紀錄提示，用小型假邏輯庫）；既有 Strong 下一章測試改用右方向鍵。2026-12-23 依使用者指示 push（7c78079..a815b66）並發布 0.5.0（標籤 v0.5.0）：版本 bump 至 0.5.0，變更記於 CHANGELOG [0.5.0]。成品 bibletool-0.5.0-py3-none-any.whl（79,659 bytes，SHA-256 aae9d201b35e060572f8b444c90bc9ad8aff5d62be435557a06c4d1e7c4c4e13）與 bibletool-0.5.0.tar.gz（85,602 bytes，SHA-256 25cf83e00890dd96e7e4dc640853104d63bfb0234e0e212d39c3c6f6296d187f），twine check 通過，本機測試 100 項全過，隔離 venv 驗證預設安裝 bible logic 給提示（離開碼 2）、logic extra 可查邏輯庫。release workflow（run 51243843904）建置成功，Trusted Publisher 上傳仍失敗（專案未設定），改以裝置 uv 儲存的 PyPI 憑證 uv publish 上傳同一批本機成品，PyPI 公布大小與雜湊一致，requires_dist 含 logic extra。PyPI：https://pypi.org/project/bibletool/0.5.0/ 。裝置已更新至 0.5.0，pty 實測 TUI 創世記 1:1 按 l 進入邏輯檢視（顯示命題判讀與定理位置），b 返回、Q 離開正常，既有恢復本閱讀正常。

## 2026-12-23 邏輯庫查詢（logic extra）

- 新增選用功能 `bible logic`：查詢恢復本註解邏輯庫（如 recovery 專案的 `bible-logic-v5.db`，43,220,992 bytes，SHA-256 `5dcfa09ec2d471be6d78cd1867f0179b75d31a2e8f7e115b0dafd3e0fdb1ff36`；15,793 則註、30,347 項命題、27,592 條定理，不含原註本文）。支援概況、經文位置（`bible logic 加 5:1`）、註號 ID、命題號與 `--status P/A/C/H/N/X` 篩選，輸出命題判讀、定理位置、相依與限制。
- 安裝區隔：`pyproject.toml` 新增 `[project.optional-dependencies] logic = ["packaging>=23"]`；邏輯程式碼在 `src/bibletui/logic/` 子套件並相依 packaging，預設安裝不含該相依，`bible logic` 匯入失敗時提示 `pip install "bibletool[logic]"`／`uv tool install "bibletool[logic]"` 並以離開碼 2 結束，其他指令不受影響。邏輯庫辨識 `isLogicDb` 在核心 `resources.py`（標準函式庫），故未裝 extra 也可 `bible data install` 安裝邏輯庫、`bible data list` 列出邏輯庫，查詢才需要 extra。
- 邏輯庫路徑解析：`--db` 明列、環境變數 `BIBLE_LOGIC_DB`、使用者資料目錄 `bible-logic*.db`、目前目錄 `bible-logic*.db`。
- 驗證：本機測試 95 項全過（既有 89 項加 `tests/test_logic.py` 6 項，用小型假邏輯庫，未納入真庫）。隔離 venv 分別 `pip install .` 與 `pip install ".[logic]"`：預設安裝 `bible --version` 正常、`bible logic` 給安裝提示（離開碼 2）；logic 安裝可唯讀查真庫概況、位置與狀態。暫時資料目錄實測 `data install` 安裝真邏輯庫後可直接 `bible logic 12461` 查詢。裝置上 uv 已安裝的 bibletool 0.3.1 未更動，使用者資料目錄既有檔案未更動，真邏輯庫雜湊不變。
- 2026-12-23 依使用者指示發布 0.4.0（標籤 v0.4.0，commit 8a7dda8）：本機測試 95 項全過，成品 bibletool-0.4.0-py3-none-any.whl（78,693 bytes，SHA-256 db803c70dff13afbc6cef2af5596636611f3323100336c244a33c5803ccd60fc）與 bibletool-0.4.0.tar.gz（76,693 bytes，SHA-256 cab13bf09d39799d25248f60902db92e760d75c14c723c4596c47a7cca725b5a），twine check 通過，隔離 venv 驗證預設安裝 bible logic 給提示、logic extra 可查真庫。GitHub release workflow（run 51241564191）建置成功，但 Trusted Publisher 上傳回 403 Forbidden（bibletool 專案尚未設定 Trusted Publisher：Owner HaveLightII、Repository bible-cli、Workflow release.yml、Environment pypi），改以裝置上 uv 儲存的 PyPI 憑證 uv publish 上傳同一批本機成品，PyPI 公布雜湊與本機一致。PyPI：https://pypi.org/project/bibletool/0.4.0/ 。裝置已以 uv tool install --force "bibletool[logic]" 更新至 0.4.0，bible data install 安裝 bible-logic-v5.db 至使用者資料目錄，bible logic 概況與加 5:1 查詢正常，既有恢復本與和合本資料不受影響。

# PyPI 套件改名交接紀錄

## 2026-12-11 發布狀態

| PyPI 套件 | 版本／Git 標籤 | 用途 |
| --- | --- | --- |
| [bibletool](https://pypi.org/project/bibletool/0.3.1/) | `0.3.1`／`v0.3.1` | 新名稱的首版，從 `main` 的 `6118a49` 發布。後續版本沿用此名稱。 |
| [bible-strong-tui](https://pypi.org/project/bible-strong-tui/0.3.0.post1/) | `0.3.0.post1`／`v0.3.0.post1` | 以舊版 `0.3.0` 為基礎，在套件頁加入遷移公告。舊版程式與歷史發行檔仍可安裝。 |

兩次 GitHub Actions 都已建置 wheel 與原始碼發行檔。自動上傳在 Sigstore Rekor 簽章階段遇到 HTTP 500／502，後續使用 PyPI API token 上傳同一批成品。已逐一比對 PyPI 和 GitHub 成品的 SHA-256，四個檔案全部相符。[新版發布紀錄](https://github.com/HaveLightII/bible-cli/actions/runs/48794000683) · [舊套件發布紀錄](https://github.com/HaveLightII/bible-cli/actions/runs/48799682887)

## 安裝與測試

- 維護者已用 `uv tool uninstall bible-strong-tui && uv tool install bibletool` 完成遷移，本機 `bible --version` 回報 `bible 0.3.1`。全新環境也已驗證 `bible --version` 與 `python -m bibletui --version`。
- 隔離環境已用正式 PyPI 套件從 `0.3.0.post1` 遷移到 `0.3.1`。新版讀到同一份測試經文，原資料目錄的 `config.json` 內容一致。[使用者遷移步驟](https://github.com/HaveLightII/bible-cli#installation)
- 本機 89 項測試通過。發布提交 `6118a49` 的 GitHub 測試矩陣有 13／15 組通過。macOS 的 Python 3.12、3.14 兩組因 GitHub 未能分配到託管執行機而取消，兩組都未執行測試，整體工作流程標記為失敗。[發布提交的測試](https://github.com/HaveLightII/bible-cli/actions/runs/48799683148) · [main 最新測試](https://github.com/HaveLightII/bible-cli/actions/workflows/tests.yml?query=branch%3Amain)

## 下次發布

1. **專案擁有者需確認自動發布權限。** 在 `bibletool` 的 PyPI 設定核對 GitHub Trusted Publisher。Owner 為 `HaveLightII`、Repository 為 `bible-cli`、Workflow 為 `release.yml`、Environment 為 `pypi`。這次以 token 發布，尚未驗證新專案的自動上傳權限。[bibletool 發布設定](https://pypi.org/manage/project/bibletool/settings/publishing/)
2. 在 `src/bibletui/__init__.py` 更新 `__version__`，並在 `CHANGELOG.md` 記錄變更。推送與版本相符的 `v<版本>` 標籤，即會觸發建置與發布。單獨推送 `main` 會執行測試。[發布工作流程](.github/workflows/release.yml)
