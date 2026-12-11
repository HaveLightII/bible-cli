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
- 本機 89 項測試通過。12 月 11 日 22:25（台北時間）查核 `6118a49` 時，GitHub 測試矩陣已有 13／15 組通過，macOS 的 Python 3.12、3.14 仍在排隊。後續推送的結果可從 `main` 測試紀錄查閱。[發布提交的測試](https://github.com/HaveLightII/bible-cli/actions/runs/48799683148) · [main 測試紀錄](https://github.com/HaveLightII/bible-cli/actions/workflows/tests.yml?query=branch%3Amain)

## 下次發布

1. **專案擁有者需確認自動發布權限。** 在 `bibletool` 的 PyPI 設定核對 GitHub Trusted Publisher。Owner 為 `HaveLightII`、Repository 為 `bible-cli`、Workflow 為 `release.yml`、Environment 為 `pypi`。這次以 token 發布，尚未驗證新專案的自動上傳權限。[bibletool 發布設定](https://pypi.org/manage/project/bibletool/settings/publishing/)
2. 在 `src/bibletui/__init__.py` 更新 `__version__`，並在 `CHANGELOG.md` 記錄變更。推送與版本相符的 `v<版本>` 標籤，即會觸發建置與發布。單獨推送 `main` 會執行測試。[發布工作流程](.github/workflows/release.yml)
