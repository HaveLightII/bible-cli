"""TUI 的恢復本資料庫與 MySword 聖經模組切換。"""

import os
import sqlite3

from ..config import setDefaultId
from ..modules import describe, findModule, ModuleLookupError, scanModules
from ..resources import recoveryDbOrder
from ..sources.cuv import CuvSource
from ..sources.recovery import RecoverySource, openRecoveryDb


class ModuleMixin:
    def _setRecoveryTitle(self):
        name = os.path.basename(self.recoveryPath or "")
        suffix = f"（{name}）" if name else ""
        self.recoveryWorld.booksTitle = " 書卷清單" + suffix
        self.recoveryWorld.chaptersTitleSuffix = suffix

    def _loadRecoveryDb(self, path):
        try:
            conn = openRecoveryDb(path)
        except (OSError, sqlite3.Error) as e:
            self.statusMessage = f"無法開啟 {path}：{e}"
            return False
        source = RecoverySource(conn)
        try:
            books = source.listBooks()
        except sqlite3.Error as e:
            conn.close()
            self.statusMessage = f"無法讀取 {path}：{e}"
            return False
        self.conn.close()
        self.conn = conn
        self.source = source
        self.recoveryPath = path
        self.recoveryWorld.books = books
        self._setRecoveryTitle()
        return True

    def _cycleRecoveryDb(self):
        paths = [m.path for m in scanModules() if m.kind == "recovery"]
        if self.initialRecoveryPath and os.path.isfile(self.initialRecoveryPath):
            paths.append(self.initialRecoveryPath)
        paths = sorted(dict.fromkeys(os.path.realpath(p) for p in paths), key=recoveryDbOrder)
        current = os.path.realpath(self.recoveryPath) if self.recoveryPath else None
        if not paths or paths == [current]:
            self.statusMessage = "沒有其他 .db 資料庫可切換（見 bible data install）"
            return
        index = paths.index(current) + 1 if current in paths else 0
        target = paths[index % len(paths)]
        world = self.recoveryWorld
        inBooks = self.mode == world.booksMode
        book = world.books[world.bookIdx][0] if inBooks and world.books else world.selectedBookIndex
        verse = world.currentVerse() if self.mode == world.readMode else None
        previous = self._snapshot()
        if not self._loadRecoveryDb(target):
            return
        self.history.append(previous)
        world.cacheKey = None
        world.readLines = []
        world.verseRow = {}
        world.expanded = set()
        world.readScroll = world.bookScroll = world.chapterScroll = 0
        world.selectedVerse = None
        indices = [idx for idx, _ in world.books]
        world.bookIdx = indices.index(book) if book in indices else 0
        if self.searchKind == "recovery":
            self._clearModuleSearch()
        if book not in indices or self.mode not in (world.readMode, world.chaptersMode):
            self.mode = world.booksMode
        else:
            world.chapterCount = self.source.maxChapter(book)
            world.chapterIdx = min(world.chapterIdx, world.chapterCount - 1)
            if self.mode == world.readMode:
                self._positionRecoveryVerse(verse)
                if not world.verseRow and self.showCuv:
                    self.showCuv = False
                    self._positionRecoveryVerse(verse)
                if not world.verseRow:
                    self.mode = world.booksMode
        if self.mode == world.booksMode:
            world.selectedBookIndex = world.selectedChapter = None
            world.chapterIdx = world.chapterCount = 0
        self.statusMessage = f"已切換資料庫：{os.path.basename(target)}"

    def _clearModuleSearch(self):
        self.searchQuery = ""
        self.searchInputText = ""
        self.searchResults = []
        self.searchScroll = 0
        self.searchIdx = 0
        self.searchScope = "all"
        self.searchScopeBook = None
        self.searchScopeChapter = None
        self.searchCursor = 0

    def _currentModuleId(self):
        if not self.strongBiblePath:
            return None
        return os.path.realpath(self.strongBiblePath)

    def _cmdModule(self, tokens):
        infos = [m for m in scanModules() if m.kind == "bible"]
        if not infos:
            self._setCmdError("找不到任何聖經模組（見 bible data install）")
            return
        if not tokens:
            current = self._currentModuleId()
            lines = ["用法：:module <代號> 切換聖經模組（同時記為預設）", ""]
            for m in infos:
                mark = "*" if os.path.realpath(m.path) == current else " "
                abbr = f"［{m.abbr}］" if m.abbr else ""
                lines.append(f"{mark} {m.id} {abbr}{m.description}")
                lines.append(f"    {describe(m)}")
            self._openTextView("聖經模組", "\n".join(lines))
            return
        try:
            info = findModule(" ".join(tokens), infos, kinds=("bible",))
        except ModuleLookupError as e:
            self._setCmdError(str(e))
            return
        self._switchStrongModule(info)

    def _cycleStrongModule(self):
        infos = [m for m in scanModules() if m.kind == "bible"]
        if len(infos) < 2:
            self.statusMessage = "沒有其他聖經模組可切換（見 bible data install）"
            return
        current = self._currentModuleId()
        paths = [os.path.realpath(m.path) for m in infos]
        idx = paths.index(current) if current in paths else -1
        self._switchStrongModule(infos[(idx + 1) % len(infos)], persist=False)

    def _switchStrongModule(self, info, persist=True):
        if self.strongConn is not None:
            try:
                self.strongConn.close()
            except Exception:
                pass
        self.strongConn = None
        self.strongBiblePath = info.path
        self.hasStrongBible = True
        self.strongModuleLabel = info.abbr or info.id
        self._cuvSearchSource = None
        self._strongWordCodes = {}
        world = self.strongWorld
        world.cacheKey = None
        world.readLines = []
        world.expanded = set()
        world.booksTitle = f" 書卷清單（{self.strongModuleLabel}）"

        conn = self._openStrongConn()
        source = CuvSource(conn) if conn is not None else None
        if self.mode in ("strong_chapters", "strong_read") and source is not None:
            book = world.selectedBookIndex
            if book and self.mode == "strong_chapters":
                world.chapterCount = source.maxChapter(book)
                world.chapterIdx = min(world.chapterIdx, max(0, world.chapterCount - 1))
            elif book and world.selectedChapter:
                if not source.chapterRows(book, world.selectedChapter):
                    self.mode = "strong_books"
                    world.selectedBookIndex = None
                    world.selectedChapter = None
        if self.searchKind == "strong":
            self._clearModuleSearch()
            if self.mode in ("search_input", "search_results"):
                self.mode = "strong_books"
        saved = ""
        if persist:
            try:
                setDefaultId("bible", info.id)
                saved = "，已記為預設"
            except OSError:
                saved = "（無法寫入設定檔，僅本次有效）"
        self.statusMessage = f"已切換聖經模組：{self.strongModuleLabel}{saved}"
