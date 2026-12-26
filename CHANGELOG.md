# Changelog

版本號依 [Semantic Versioning](https://semver.org/lang/zh-TW/)。

## [Unreleased]

## [0.5.4] - 2026-12-26

### 新增

- TUI 按 Ctrl+C 優雅退出：任何畫面（含搜尋輸入、指令列）按 Ctrl+C 直接結束程式並還原終端機，不再出現 KeyboardInterrupt traceback；終端機以訊號（SIGINT）或按鍵碼（`\x03`）送達皆可。CLI 模式按 Ctrl+C 亦不再印 traceback，以離開碼 130 結束。

## [0.5.3] - 2026-12-26

### 新增

- TUI 本章搜尋：讀經／章節畫面按 `f` 或 `Ctrl+F`，指令列預填 `:search-chapter` 直接輸入關鍵字，只搜尋目前章節（恢復本與 Strong 皆可）；也可手動輸入 `:search-chapter`／`:find-chapter`，或 `:search --chapter`。按 `/` 開啟搜尋畫面時，下方提供「全經文／本章」查找範圍選項，以 `↑`／`↓`、Tab 或滑鼠點選切換，結果標題會標示本章範圍。

### 修正

- TUI 文字輸入（搜尋畫面、指令列、設定編輯）按方向鍵等特殊鍵時不再把 curses 鍵碼當成字元插入（先前按 `←` 會出現 `Ą` 等亂字）；`←`／`→` 改為移動游標，支援 Home／End、Delete 與游標處插入／刪除，游標位置以反白顯示。搜尋畫面 `↑`／`↓` 改為切換查找範圍。

## [0.5.2] - 2026-12-26

### 修正

- TUI 章節清單點擊開錯章：滑鼠處理先前只比對列、忽略欄座標，點同列較後面的章會開啟該列第一章；現依點擊的列與欄開啟對應章節，恢復本與 Strong 章節清單皆修正。

## [0.5.1] - 2026-12-23

### 修正

- TUI 邏輯檢視排版依終端寬度調整：窄寬時標題縮寫不截斷，欄位與命題主張換行續行懸掛縮排對齊，定理改短名與路徑分行（窄寬只顯示檔名與行號），命題與註之間加空行／分隔線。CLI `bible logic` 輸出同步採相同排版並依終端寬度折行。

## [0.5.0] - 2026-12-23

### 新增

- TUI 邏輯檢視：讀經畫面按 `l`／`L` 顯示目前經節各註的命題判讀、定理位置與相依（需 `bibletool[logic]` extra 與已安裝的邏輯庫，未安裝時狀態列提示安裝方式）。原 `l` 下一章改由右方向鍵承擔。

## [0.4.0] - 2026-12-23

### 新增

- 選用的邏輯庫查詢 `bible logic`，以 `pip install "bibletool[logic]"` 或 `uv tool install "bibletool[logic]"` 安裝，預設安裝不含。支援概況、經文位置、註號 ID、命題號與判讀狀態（P／A／C／H／N／X）查詢。`bible data install` 可辨識並安裝邏輯庫，`bible data list` 會列出邏輯庫；未裝 extra 時查詢會提示安裝方式。

## [0.3.1] - 2026-12-11

### 變更

- PyPI 發行套件由 `bible-strong-tui` 改名為 `bibletool`。已安裝舊套件的使用者請依 README 的遷移步驟重新安裝。新版沿用 `bible` 指令、`bibletui` 模組與原有的使用者資料目錄。

## [0.3.0] - 2026-12-08

### 新增

- `bible data install` 可安裝多個恢復本格式的 `.db` 資料庫，保留各自的檔名，也支援 `.gz` 與 `.zip`。只有經文與書名的相容資料庫也可閱讀和搜尋。
- 在恢復本畫面按 `r` 可輪替資料庫，標題會顯示目前的檔名。切換時會盡量保留正在閱讀的章節，缺少該章時會回到書卷清單。

## [0.2.2] - 2026-12-01

### 變更

- 恢復本與 Strong 讀經畫面的標題列會顯示可見的經節範圍、目前選取的經節及全章總節數。從搜尋結果跳到章末時，複製經文也會取用選取的那一節。
- 讀經、書卷清單與搜尋結果等畫面會在底部指令列和狀態訊息收起時多顯示一行，翻頁距離也會隨可用行數調整。

## [0.2.1] - 2026-11-29

### 變更

- TUI：底部指令列平常不再顯示白色橫條，只有按 `:` 進入指令模式時才以白底黑字顯示；狀態與錯誤訊息改為白字、無底色。

### 修正

- TUI：指令列改依顯示寬度截斷，輸入全形字超出畫面寬度時不再畫不出來。

## [0.2.0] - 2026-11-13

### 新增

- 多聖經模組：新增 `bible data list`（列出已安裝資料庫與使用中的項目）、`bible data use <代號>`（設定預設聖經模組或字典，寫入 `config.json`）、`bible data uninstall <代號>`（只移除使用者資料目錄內的檔案）；`list`、`read`、`search`、`orig` 新增 `--module`，`bible --module` 可指定 TUI 的聖經模組。
- TUI 新增 `:module`（別名 `:mod`）：列出模組、切換模組並記為預設；Strong 畫面標題顯示目前模組。
- `bible data install` 可直接安裝 `.zip`（內含多個 `.mybible` 時各自安裝），`--from-dir` 改為收錄資料夾內所有 `bible.db`、`*.bbl.mybible`、`*.dct.mybible`；`.bbl.mybible` 內容不是聖經模組、`.dct.mybible` 不是字典時拒絕。
- 其他 MySword 模組的顯示：去除 GBF 格式標記（標題、譯註、斜體、串珠、形態標記、HTML 標籤與實體），搜尋改為不分大小寫並合併空白；`orig` 對不含 Strong 的模組印出說明並以離開碼 1 結束。
- 沒有設定預設時，有 `cuvt.bbl.mybible` 就用它，不再因為安裝其他模組而改變預設（`cuvt.bbl.mybible` 與其他模組位於不同搜尋目錄時亦同）。
- TUI：在 Strong 畫面按 `s` 依序輪替已安裝的聖經模組（只影響本次執行，不改變預設；要記為預設請用 `:module <代號>`）；`r` 照舊切回恢復本。
- `bible data install`：檔名為 `.gz` 但內容其實是未壓縮的 SQLite 時（例如瀏覽器下載時已自動解壓縮），直接當成 `.mybible` 安裝。

### 變更

- 優先序新增 `config.json` 的預設模組：位於環境變數之後、TUI 設定畫面的路徑之前。

### 修正

- Windows：驗證資料檔失敗時 SQLite 連線未關閉，導致 `bible data install` 解壓縮後的 `.part` 暫存檔無法刪除；改以 `contextlib.closing` 確保連線關閉（`resources.py`、`install.py`、`cli.py`）。
- `userDataDir` 依 `platform` 參數選用 `ntpath` 或 `posixpath`，不再受主機的 `os.path` 影響；Python 3.13 起 Windows 的 `os.path.isabs("/data")` 為 `False`，使測試在 Windows 主機上模擬 Linux 時失敗。真實主機的行為不變。

## [0.1.0] - 2026-11-12

首次公開發布。以下為自 0.0.1 以來的變更。

### 已完成（階段 1 至 4，已合併到 `main`）

- 建立資料來源抽象層（`RecoverySource`、`CuvSource`、`StrongDictSource`），TUI 與 CLI 不再直接存取 SQL
- 沒有恢復本時以公開的和合本為資料來源；偵測到恢復本 `bible.db` 時預設用恢復本，CLI 與 TUI 皆是
- 和合本來源支援讀經與搜尋（在去除 Strong 標記的純文字上搜尋，忽略全形空格）；缺少的功能（英文對照、綱目、註腳、簡介）顯示「此資料來源不含此內容」
- Strong 畫面可用 `/` 搜尋與 `y` 複製；章節選擇畫面可按 `/`；搜尋結果依顯示寬度截斷，不再折行
- CLI `list`、`read`、`search` 新增 `--source cuv|recovery` 與 `--strongbible`；沒有恢復本時內建書名別名表
- TUI `--mode` 改為 `auto|recovery|strong`（`restore` 仍接受為別名）
- 資料檔偵測順序：命令列、環境變數、已存設定、使用者資料目錄、程式所在目錄、目前目錄；新增 `bible.py data` 子指令顯示偵測結果
- 使用者資料（筆記、書籤、串珠、設定）改放各作業系統的使用者資料目錄，可用環境變數 `BIBLE_CLI_DATA_DIR` 覆寫；舊位置的 `.bible-note.db` 於互動啟動時詢問是否複製
- 修正：空的 Strong 標記、跨來源跳轉時節編號不存在的後備、舊版 ncurses 的滾輪向下

### 已完成（階段 5 至 7，已合併到 `main`）

- 重整為可安裝的 Python 套件 `bibletui`（`src/bibletui/`，`pyproject.toml`，Python 3.10 以上），提供 `bible` 指令，也可用 `python -m bibletui`；根目錄 `bible.py` 保留為啟動檔，`python3 bible.py` 照舊可用
- 程式拆成 `cli`、`paths`、`resources`、`books`、`storage`、`install`、`render`、`sources/`、`tui/` 等模組；依賴改寫在 `pyproject.toml`（Windows 自動安裝 `windows-curses`），移除 `requirement.txt`；`tools/` 改名 `bin/`
- 新增 `bible data install [--from-dir DIR] [--from-file FILE] [--force]`：不連網，驗證 SHA-256 後安裝資料檔案到使用者資料目錄；找不到資料庫時的提示改為指向此指令
- 安裝版不再搜尋程式所在目錄，只搜尋命令列、環境變數、已存設定、使用者資料目錄與目前目錄；舊筆記資料庫遷移只在從原始碼執行時進行
- `--version` 改印 `bible <版本>`（原為 `bible.py <版本>`）；錯誤提示與說明依啟動方式顯示 `bible`、`python3 bible.py` 或 `python3 -m bibletui`
- 取得資料檔案改為手動下載後本機安裝，不做自動連網下載；恢復本不提供下載，README 新增「取得恢復本資料庫」說明
- 授權：MIT
- 新增單元與煙霧測試（`tests/`，標準函式庫 `unittest`，使用虛構的合成資料）與 GitHub Actions 工作流程（Linux、macOS、Windows，Python 3.10 至 3.14）
- 最低支援的 Python 版本由 3.9 改為 3.10：CI 首次執行時，`ubuntu-latest`（Ubuntu 26.04）上找不到 Python 3.9，且 CPython 3.9 已於 2025 年 10 月結束支援

### 已完成（資料散布調整）

- 和合本 `cuvt.bbl.mybible` 不再由 README 提供下載連結，改指引自行從 MySword 官方網站或應用程式取得（README 新增「取得和合本」）；Strong 字典的連結不變
- `bible data install`：`.mybible` 改為檢查資料表結構，SHA-256 與作者版本不同時只警告、不再拒絕（`--force` 只用於目標已存在且內容不同時覆蓋）；可直接安裝 MySword 網站的 `.gz` 壓縮檔

### 發布準備（階段 9b）

- 新增 `THIRD_PARTY_NOTICES.md`，載明 Strong 字典的版權聲明與散布條件，以及和合本、恢復本的資料來源說明
- 新增 `.github/workflows/release.yml`：推送 `v*` 標籤時建置並以 PyPI Trusted Publishing 發布，建置時檢查標籤與套件版本一致
- 發行套件名定為 `bible-strong-tui`（PyPI 以 `bibletui` 與既有的 `bible-tui` 過於相似而拒絕登記）；匯入套件 `bibletui` 與指令 `bible` 不變
- README 內指向 CHANGELOG、LICENSE、THIRD_PARTY_NOTICES 的相對連結改為絕對網址，避免在 PyPI 頁面失效
- 版本改為 0.1.0，補上 `pyproject.toml` 的關鍵字、分類與專案連結

### 計畫中

- 確認 CI 在各平台與 Python 版本全數通過，必要時調整支援範圍
- 視需求：curses 不可用時的純文字後備、單檔執行檔

## [0.0.1] - 基準版本

- 單檔 `bible.py`，提供恢復本 CLI / TUI 與原文 Strong 對照
- 新增 `--version` 參數
- 發行內容不再附帶任何資料庫檔案，改以連結提供（見 README「資料檔案」）
