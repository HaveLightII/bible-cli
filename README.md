# bible-cli：聖經 CLI / TUI

從 PyPI 安裝 `bibletool` 後，執行 `bible` 即可在命令列（CLI）批次查詢經文，或在互動式終端機（TUI）瀏覽經文、對照原文 Strong 編號查字義。程式直接讀取 SQLite 檔案，支援恢復本格式的 `.db` 與 MySword 的 `.mybible` 模組。[PyPI 套件頁](https://pypi.org/project/bibletool/)

恢復本畫面可讀取 `bible.db`，也可讀取其他檔名的相容資料庫。自動偵測時優先使用 `bible.db`，其次是搜尋目錄中找到的相容 `.db`。只有 MySword 模組時，預設使用和合本（`cuvt.bbl.mybible`）。


## Features

- 恢復本經文瀏覽：書卷／章／節查詢，含大綱、註解、英文對照、和合本正文切換
- 和合本經文瀏覽與全文搜尋：不需要恢復本，CLI 以 `--source cuv|recovery` 選擇資料來源
- 原文 Strong 編號對照：逐字標色顯示 Strong 編號，可查希臘文／希伯來文字義
- 在 TUI 按 `r` 切到恢復本畫面，再按可輪替相容的 `.db` 資料庫。按 `s` 切到原文 Strong 畫面，再按可輪替 MySword 聖經模組。
- 全文搜尋：支援多字串交集查詢、`--exclude` 差集查詢；TUI 按 `/` 可在畫面下方選擇全經文或本章範圍，讀經／章節畫面按 `f` 或 `Ctrl+F` 直接在指令列輸入關鍵字搜尋本章
- 類 vim 的 `:` 指令模式，可直接輸入 `:創世記 1 1` 之類的參照跳轉
- 滑鼠／觸控支援：點擊書卷、章節、經文展開註解、原文標色字查字義
- 資料檔案安裝指令 `bible data install`：驗證資料表結構後安裝到使用者資料目錄，不連網，可直接安裝 MySword 的 `.gz` 與 `.zip` 壓縮檔
- 選用的邏輯庫查詢 `bible logic`（需 `bibletool[logic]` extra，預設安裝不含）：依經文位置、註號或判讀狀態查恢復本註解的命題判讀、定理與相依；TUI 讀經畫面按 `l`／`L` 開啟目前經節的邏輯檢視
- 多個 MySword 聖經模組並存：`bible data list` 查看、`bible data use` 切換預設、`bible data uninstall` 移除；CLI 用 `--module` 臨時指定，TUI 用 `:module` 切換
- 選用的筆記／書籤／串珠功能（需執行 `:setup-storage` 啟用，才會在使用者資料目錄建立本機資料庫）
- 同時相容 Linux / macOS / Windows（Windows 需另外安裝 `windows-curses`）


## Tech Stack

**執行環境：** Python 3.10 以上

**核心套件：** `sqlite3`、`curses`（Windows 為 `windows-curses`）、`argparse`

**資料來源** 包括恢復本格式的 `.db`（如 `bible.db`）、MySword 聖經模組 `.bbl.mybible` 與 Strong 字典 `.dct.mybible`。

**本倉庫不附帶任何資料庫檔案。和合本請依「取得和合本」從 MySword 官方網站自行下載；Strong 字典請依下方「資料檔案」章節的連結下載；恢復本 `bible.db` 不提供下載，請依「取得恢復本資料庫」自行取得。使用前請確認符合各自的授權條款。**


## 資料檔案

下列檔案不納入版本控制（已列入 `.gitignore`），請取得後以 `bible data install` 安裝（見下方「安裝資料檔案」），或直接放進「資料目錄與偵測順序」列出的位置：

| 檔案 | 用途 | 下載連結 | SHA-256 |
| :--- | :--- | :--- | :--- |
| `bible.db` | 恢復本內容（選用） | 不提供，見「取得恢復本資料庫」 | `1ef6a0fbf1434a0fc27757afbcf73f92e5d7a893d4556d5b067caabce39dab7d` |
| `cuvt.bbl.mybible` | 和合本（含 Strong 編號），沒有恢復本時的預設經文 | MySword 官方下載頁，見「取得和合本」 | `946ad2a51d6666a7df6ebb9fc753f0f05a9fbf371730f39ee8e4e5ac5a8f37ec` |
| `strong_lite.dct.mybible` | Strong 字典 | [Google Drive 資料夾](https://drive.google.com/drive/folders/1X1sSrIra8it3SX0nDbnuU_4PVSLj1_kt) | `077b01dc7c3bab17d8497993016b4e72b1b5c637571a7cc0df323910a6df3cd5` |

表格中的 SHA-256 是作者所用版本的雜湊，僅供參考；自行取得的檔案可能因來源或版本不同而不同，安裝時只會顯示警告，不會拒絕。若取得的 `bible.db` 是分割檔，可使用 `./bin/merge_db.sh` 合併。

安裝一個相容的 `.db` 或一個 MySword 聖經模組就能開始閱讀。大綱、註解、書卷簡介與英文對照依目前 `.db` 收錄的內容顯示。若要在和合本查 Strong 字義，可一併安裝 `cuvt.bbl.mybible` 與 `strong_lite.dct.mybible`。

`strong_lite.dct.mybible` 的版權聲明與散布條件記載於該檔 `details` 表的 `comments` 欄位（摘要見 [THIRD_PARTY_NOTICES.md](https://github.com/HaveLightII/bible-cli/blob/main/THIRD_PARTY_NOTICES.md)），使用與轉散布時請一併遵守。


### 安裝資料檔案

把下載的檔案放進同一個資料夾，再安裝到使用者資料目錄：

```bash
  bible data install --from-dir ~/Downloads/bible-data
  bible data install --from-file cuvt.bbl.mybible.gz --from-file strong_lite.dct.mybible
  bible data install --from-file 另一版本.db
```

`--from-dir` 安裝資料夾第一層中的 `*.db`、`*.bbl.mybible`、`*.dct.mybible`（含 `.gz`、`.zip`）。`--from-file` 可重複使用以指定多個檔案。

說明：

- 恢復本格式的 SQLite 資料庫需含 `content(language, book_index, chapter, section, content)` 與 `book_name(language, book_index, name, acronym_name)`。閱讀畫面使用 `language='big5'` 的書名與正文。大綱、註解和書卷簡介為選用資料表。
- MySword 聖經模組須含 `Bible` 表，Strong 字典須含 `dictionary` 表。已知檔案的 SHA-256 與作者版本不同時會顯示提示。
- 可直接安裝 `.gz` 與 `.zip` 壓縮檔。`.zip` 內的 `.mybible` 與 `.db` 檔各自解壓、驗證，再以檔名安裝到使用者資料目錄。
- 有些瀏覽器下載時會自動解壓縮卻保留 `.gz` 檔名。安裝程式可辨識其中的 SQLite 資料，並依原本的 `.db` 或 `.mybible` 檔名安裝。
- `.bbl.mybible` 內容必須是聖經模組、`.dct.mybible` 必須是字典，否則拒絕
- 檔名比對忽略大小寫，並把底線視為點（雲端硬碟下載時常把 `cuvt.bbl.mybible` 改成 `cuvt_bbl.mybible`，安裝後會還原為正確檔名）
- 目標已有相同內容的檔案時略過；內容不同時需加 `--force` 才會覆蓋
- 安裝完成後可用 `bible data list` 查看已安裝的資料庫，或用 `bible data` 查看偵測到的檔案路徑。

### 輪替多個 .db 版本

以下範例會安裝 `bible.db` 與 `研讀版.db`，保留各自的檔名，再開啟恢復本畫面。從本倉庫直接執行時，請將 `bible` 換成 `python3 bible.py`。

```bash
bible data install --from-file bible.db --from-file 研讀版.db
bible --mode recovery
```

在書卷、章節或讀經畫面按 `r` 會換到下一個資料庫，最後一個之後會回到第一個。標題顯示目前的檔名。讀經時會保留同章同節的位置，缺少該節時會選取最接近的經節，缺少該章時會回到書卷清單。從 Strong 畫面按 `r` 會先回到目前的恢復本資料庫，再按才會輪替。輪替只影響本次執行。


### 取得和合本

和合本模組 `cuvt.bbl.mybible` 取自 MySword 的模組。本專案不提供它的下載連結，請自行向 MySword 取得：

- 網站：開啟 [MySword 的 Bibles 下載頁](https://www.mysword.info/download-mysword/bibles)，在 Chinese 區找到「Chinese Union Version 和合本 - Traditional with Strong's numbers 繁體中文版連史特朗經文滙篇」（簡稱 Cuv/T，檔名 `cuvt.bbl.mybible.gz`，頁面標示下載約 2.1 MB、解壓後約 6.5 MB），下載後直接安裝：

  ```bash
  bible data install --from-file cuvt.bbl.mybible.gz
  ```

- 應用程式：在 MySword 應用程式內的模組下載畫面（Download modules）下載同一個模組，再從 MySword 的模組資料夾（首次執行時選擇的 Modules Path）取出 `cuvt.bbl.mybible`，以 `--from-file` 安裝。

下載頁沒有標示此模組的授權條款；使用前請自行確認 MySword 的授權說明與經文版權。MySword 目前提供的檔案與表格中的 SHA-256 是否相同，作者未驗證；不同時 `bible data install` 只會警告。


### 取得恢復本資料庫

恢復本內容有版權，本專案不散布。作者使用的 `bible.db` 來自官方 Play 商店版應用程式：資料庫存放在應用程式的私有目錄，可用 adb 取出。大致流程如下，實際路徑與可行的方法依裝置與應用程式版本而異，本文件不保證特定路徑或方法：

1. 在電腦安裝 Android 平台工具（adb），手機開啟開發人員選項與 USB 偵錯。
2. 以 adb 取得應用程式私有目錄中的資料庫檔案（一般裝置需要 root 或應用程式允許備份）。
3. 以 `sqlite3 bible.db ".tables"` 確認含有 `content`、`footnote`、`outline`、`book_intro`、`book_name` 等資料表。
4. 用 `bible data install --from-file bible.db` 安裝。若檔名不同，請將指令中的 `bible.db` 換成實際路徑。

請自行確認取得與使用方式符合該應用程式的使用條款與著作權規定。沒有 `bible.db` 時，程式仍可用和合本與 Strong 字典。


### 多個聖經模組

使用者資料目錄可同時放多個 MySword 聖經模組（`*.bbl.mybible`），代號為檔名去掉 `.bbl.mybible`（例如 `kjv.bbl.mybible` 的代號是 `kjv`）；也可用模組內的簡稱（如 `Cuv/T`），不分大小寫。

```bash
  bible data list
  bible data use kjv
  bible data use --reset
  bible data uninstall kjv
  bible read 創 1:1 --module cuvt
  bible --module kjv
```

1：列出已安裝的聖經模組、字典與恢復本，`*` 為目前使用中  
2：設定預設聖經模組（寫入使用者資料目錄的 `config.json`）  
3：清除預設，改回自動選擇  
4：移除使用者資料目錄內的資料庫（互動環境會詢問；非互動環境需加 `--yes`）  
5：只這一次改用指定模組，不改預設  
6：以指定模組啟動 TUI

說明：

- 沒有設定預設時，有 `cuvt` 就用 `cuvt`（不論它在哪個搜尋目錄），否則取檔名排序第一個；安裝新模組不會改變預設
- `uninstall` 只移除使用者資料目錄內的檔案；位於目前目錄或原始碼目錄的檔案會拒絕並印出路徑，請自行刪除。`recovery` 代表恢復本 `bible.db`
- 代號同時對應聖經模組與字典時，加 `.bbl` 或 `.dct` 區分（如 `eng.bbl`）
- TUI 的原文 Strong 畫面使用目前的聖經模組：輸入 `:module` 列出模組，`:module kjv` 切換並記為預設；在 Strong 畫面按 `s` 依序輪替已安裝的模組，只影響本次執行，不改變預設
- 字典也可用 `data use` 切換預設
- 命令列參數與環境變數（`BIBLE_STRONG_BIBLE`、`BIBLE_STRONG_DICT`）優先於 `data use` 的預設；`data use` 的預設則優先於 TUI 設定畫面中的 `strong_db_path`、`dict_db_path`

### 其他 MySword 聖經模組的相容性

`.bbl.mybible` 都是 SQLite，內含 `Details`（一筆說明）與 `Bible(Book, Chapter, Verse, Scripture)`，格式見 [MySword Modules' Format](https://mysword.info/modules-format)。程式讀取其中的簡稱、說明、`OT`、`NT`、`Strong` 欄位，經文中的 GBF 標記會去除後顯示（標題 `<TS>` 顯示為〔標題〕、譯註 `<RF>` 不顯示、斜體與耶穌的話等只去標記、Strong 標記 `<WG>`、`<WH>` 保留供查字義）。

限制：

- 只支援 66 卷的書卷編號；書名一律顯示繁體中文，不隨模組語言變換
- 只有 `Strong` 欄位為 1（或經文內含 Strong 標記）的模組可用 `orig`、可在 TUI 點字查字義
- 逐字對照（interlinear，含 `<Q>`、`<E>` 等區塊標記）的模組只去標記，各層文字會串在一起，未做版面處理
- 搜尋會一次載入整個模組；數百 MB 的模組（如 BHSE、OHB）會很慢、很吃記憶體
- 實測過 `Cuv/T`、`CUV/C`（文理和合本，不含 Strong）與測試用的虛構模組；MySword 網站上的其他模組未逐一實測
- 商業或有版權的模組，授權由使用者自行確認

## 版本

可用 `bible --version` 確認目前版本。各版變更見 [CHANGELOG.md](https://github.com/HaveLightII/bible-cli/blob/main/CHANGELOG.md)。

## 資料目錄與偵測順序

資料檔案的偵測順序（前者優先，每一層只取實際存在的檔案）：

1. 命令列參數：`--db`、`--dict`、`--strongbible`、`--module`
2. 環境變數：`BIBLE_STRONG_DICT`、`BIBLE_STRONG_BIBLE`
3. `bible data use` 設定的預設模組（`config.json`）
4. 已存設定（TUI 設定畫面中的資料庫路徑）
5. 使用者資料目錄
6. 目前工作目錄
7. 倉庫根目錄（只有從原始碼執行時才搜尋，安裝版不依賴倉庫）

使用者資料目錄依作業系統而定：

| 系統 | 路徑 |
| :--- | :--- |
| Windows | `%APPDATA%\bible-cli` |
| macOS | `~/Library/Application Support/bible-cli` |
| Linux／Termux | `$XDG_DATA_HOME/bible-cli`（未設定時為 `~/.local/share/bible-cli`） |

筆記、書籤、串珠與設定存放於該目錄的 `bible-note.db`（執行 `:setup-storage` 後才會建立）。從原始碼執行時，若倉庫根目錄有舊版的 `.bible-note.db`，互動式啟動時會詢問是否複製到新位置（複製而非搬移，原檔保留）；安裝版不處理舊檔。

執行 `bible data` 可查看資料目錄、搜尋順序與實際偵測到的檔案。


## Environment Variables

以下環境變數為選用：

`BIBLE_STRONG_DICT`　Strong 字典 `.dct.mybible` 檔案路徑

`BIBLE_STRONG_BIBLE`　含 Strong 編號的聖經模組路徑，例如 `cuvt.bbl.mybible`

`BIBLE_CLI_DATA_DIR`　覆寫使用者資料目錄（筆記資料庫與資料檔案偵測都會使用）


## Installation

建議以 `uv tool` 安裝，完成後用 `bible --version` 確認版本。Python 匯入名稱為 `bibletui`。

```bash
uv tool install bibletool
bible --version
```

更新到最新版：

```bash
  uv tool upgrade bibletool
```

也可選用 `pipx install bibletool`，或在 Python 虛擬環境執行 `python3 -m pip install bibletool`。

### 從舊套件 `bible-strong-tui` 遷移

從 0.3.1 起，新版本以 `bibletool` 發布。兩個套件都提供 `bible` 指令。原先用 uv 安裝的使用者可執行以下指令，移除舊套件成功後會接著安裝新版。

```bash
uv tool uninstall bible-strong-tui && uv tool install bibletool
```

0.3.1 發布時已用正式 PyPI 套件實測上述指令，遷移後執行 `bible --version` 顯示 `bible 0.3.1`。若原先使用 pipx 或 pip，請沿用原安裝方式。

| 原安裝方式 | 先移除 | 再安裝 |
| --- | --- | --- |
| pipx | `pipx uninstall bible-strong-tui` | `pipx install bibletool` |
| pip（同一個 Python 環境） | `python3 -m pip uninstall bible-strong-tui` | `python3 -m pip install bibletool` |

新版會讀取原資料目錄中的經文、筆記、書籤與設定。若專案的依賴清單使用舊名稱，也請改為 `bibletool`。[舊套件的遷移公告](https://pypi.org/project/bible-strong-tui/0.3.0.post1/)

### 從原始碼安裝或執行

要安裝尚未發布的開發版，可直接從 GitHub 安裝：

```bash
  uv tool install git+https://github.com/HaveLightII/bible-cli
```

舊版 0.2.0 曾在 macOS 以 `uvx --from bible-strong-tui bible` 執行。從 GitHub 以 `uv tool install` 安裝也已在 Android Termux 實測。

從原始碼執行（不安裝）：

```bash
  git clone https://github.com/HaveLightII/bible-cli
  cd bible-cli
  python3 bible.py
```

以可編輯模式安裝（開發用）：

```bash
  pip install -e .
```

Windows 以 `pip` 或 `uv` 安裝時會自動安裝 `windows-curses`；從原始碼直接執行時，需自行安裝：

```bash
  pip install windows-curses
```

未安裝時程式會自動偵測並提示安裝方式，退回可用的 CLI 說明，不會直接崩潰。

安裝後請先安裝資料檔案（見上方「安裝資料檔案」）；找不到任何資料庫時，程式會印出提示並以離開碼 1 結束。


### 邏輯庫查詢（選用，logic extra）

`bible logic` 查詢恢復本註解邏輯庫（如 `bible-logic-v5.db`：逐註命題判讀、Lean 定理位置與相依關係，不含原註本文）。此功能為選用 extra，預設安裝不含；未安裝時執行 `bible logic` 會提示安裝方式，其他指令不受影響。

```bash
pip install "bibletool[logic]"
uv tool install "bibletool[logic]"
```

邏輯庫檔案本身可用既有指令安裝（未裝 extra 也可先安裝，查詢時才需要 extra），安裝後 `bible data list` 會列出邏輯庫：

```bash
bible data install --from-file bible-logic-v5.db
bible logic
bible logic 加 5:1
bible logic 12461
bible logic 12461.1
bible logic --status X --limit 20
bible logic --db /path/to/bible-logic-v5.db 加 5:1
```

不帶目標顯示概況（註數、命題判讀分布、定理與相依數量）；目標可為經文位置、註號 ID 或命題號；`--status` 依判讀狀態篩選（P 證明、A 反模型、C 相容、H 條件、N 無推導、X 嚴格衝突）。邏輯庫路徑解析順序：`--db` 明列、環境變數 `BIBLE_LOGIC_DB`、使用者資料目錄的 `bible-logic*.db`、目前目錄的 `bible-logic*.db`。

TUI 中在讀經畫面（恢復本或 Strong）按 `l` 或 `L` 進入邏輯檢視模式，顯示目前經節各註的命題判讀（P／A／C／H／N／X）、範圍、給定、另需、推論、限制、依據與定理位置，排版依終端寬度調整（窄寬時標題縮寫、欄位懸掛縮排、定理短名與路徑分行）；`j`／`k`、PageUp／PageDown、Space 捲動，`b`／Esc 返回並保留閱讀位置。未安裝 logic extra 或邏輯庫時，狀態列會提示安裝方式，其他功能不受影響。原 `l` 的下一章功能改由右方向鍵 `→` 承擔（`h`／`←` 為上一章）。


## Run

不帶任何子指令執行，程式會依偵測到的檔案自動判斷要開啟的介面：有恢復本時開啟恢復本，否則開啟和合本（Strong）畫面；若已在 TUI 設定中存過預設模式，則以該設定優先：

```bash
  bible
```

強制指定介面：

```bash
  bible --mode recovery
  bible --mode strong
```


## Usage/Examples

以下以安裝版的 `bible` 指令為例；從原始碼執行時，請把 `bible` 換成 `python3 bible.py`，也可用 `python3 -m bibletui`。

`list`、`read`、`search` 預設使用偵測到的恢復本格式資料庫，也可用 `bible --db 另一版本.db read 創 1:1` 指定檔案。沒有相容的 `.db` 時會自動改用 MySword 聖經模組，可用 `--module 代號` 或 `--strongbible 路徑` 指定（見「多個聖經模組」）。

列出書卷：

```bash
  bible list
  bible list 新約
  bible list --source cuv
```

讀取經文（書卷名支援中／英文，也可用 1-66 的編號）：

```bash
  bible read 創世記 1
  bible read Genesis 1:1 --en --cuv
  bible read 創 1:1 --source cuv
```

沒有恢復本時，書卷名可用全名、英文名、編號，或常用縮寫（如 `創`、`撒上`、`林前`、`gen`、`1sam`）。

全文搜尋：

```bash
  bible search 起初 --lang big5
  bible search 神創造 --source cuv
```

查看書卷簡介、經文註解（需要恢復本）：

```bash
  bible intro 創世記
  bible note 創世記 1:1 1
```

原文 Strong 對照與查詢：

```bash
  bible orig 創世記 1:1 --word 1
  bible strong G26
```

以和合本為來源時（或沒有恢復本時），下列項目不可用，程式會印出「此資料來源不含此內容」並以離開碼 2 結束：`--en`、`--no-outline`、`--no-footnote`、`--lang` 指定 `big5` 以外的語言。`intro`、`note` 需要恢復本，找不到時以離開碼 1 結束。

以上指令列出的行說明如下：

1：查看整本書卷的簡介
2：查看指定章節第 1 個註解的內容
4：顯示創世記 1:1 的原文對照，並直接查第 1 個標號字的字義
5：直接以 Strong 編號查希臘文字義（G 開頭為希臘文，H 開頭為希伯來文）


## Appendix

互動式 TUI 中常用按鍵（完整說明可在程式內按 `?` 或輸入 `:help` 查看）：

| 按鍵 | 功能 |
| :--- | :--- |
| `↑` `↓` / `j` `k` | 移動／捲動 |
| `PageUp` `PageDown` / `Space` | 整頁捲動 |
| `Enter` | 選取／展開收合經節註解 |
| `←` `→` | 讀經畫面切換上下章 |
| `e` / `c` / `n` | 讀經畫面切換英文對照／和合本正文／大綱顯示 |
| `y` | 複製目前經節 |
| `/` | 搜尋經文（畫面下方以 `↑` `↓` 選擇全經文／本章範圍） |
| `f` / `Ctrl+F` | 在本章搜尋（指令列預填 `:search-chapter`，直接輸入關鍵字） |
| `r` | 切到恢復本畫面，再按依序輪替相容的 `.db` 資料庫 |
| `s` | 切到原文 Strong 畫面，再按依序輪替 MySword 聖經模組 |
| `l` / `L` | 讀經畫面開啟目前經節的邏輯檢視（需 logic extra 與邏輯庫） |
| `b` / `B` | 返回上一頁 |
| `:` | 進入指令模式（類 vim，如 `:strong`、`:copy`、`:note`） |
| `q` / `Q` / `Ctrl+C` | 離開程式（詢問後離開／直接離開／優雅退出） |

滑鼠／觸控：可直接點擊書卷、章節、經文展開註解，或點擊原文 Strong 畫面中標色的原文字查字義。

## 人工智慧使用聲明

- 本程式有使用AI輔助開發與優化。


## Development

測試使用標準函式庫的 `unittest`，不需要額外套件；測試資料全部是虛構的合成資料，不含任何聖經經文或版權內容：

```bash
  python3 -m unittest discover -s tests -v
```

GitHub Actions 會在 Linux、macOS、Windows 與 Python 3.10 至 3.14 上執行同一組測試（`.github/workflows/tests.yml`）。TUI 的煙霧測試使用偽終端機，只在 Linux 與 macOS 執行。

PyPI 改名紀錄、發布驗證與下次發布前的待辦見 [HANDOFF.md](https://github.com/HaveLightII/bible-cli/blob/main/HANDOFF.md)。

另有 `bin/baseline.sh` 與 `bin/equiv*.py`：前者以真實資料庫比對 CLI 輸出，需要自備三份資料庫，不納入 CI。


## License

以 [MIT 授權](https://github.com/HaveLightII/bible-cli/blob/main/LICENSE) 發布。本倉庫不含任何聖經資料庫，資料檔案各自的授權請見「資料檔案」章節與 [THIRD_PARTY_NOTICES.md](https://github.com/HaveLightII/bible-cli/blob/main/THIRD_PARTY_NOTICES.md)。
