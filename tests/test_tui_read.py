import os
import sqlite3
from contextlib import closing
from unittest.mock import Mock, patch

import fixtures
from bibletui.sources.recovery import connect
from bibletui.modules import scanModules
from bibletui.tui.app import App
from bibletui.tui.text import cwidth


class ReadPositionTests(fixtures.TempCase):
    def setUp(self):
        super().setUp()
        self.makeAll()
        self.screen = Mock()
        self.screen.getmaxyx.return_value = (5, 48)
        self.curses = Mock(COLS=48, A_BOLD=256, A_REVERSE=65536, BUTTON1_CLICKED=1,
                           BUTTON1_PRESSED=2, BUTTON1_DOUBLE_CLICKED=4,
                           BUTTON4_PRESSED=8, BUTTON5_PRESSED=16,
                           KEY_LEFT=260, KEY_RIGHT=261, KEY_UP=259, KEY_DOWN=258,
                           KEY_HOME=262, KEY_END=360, KEY_DC=330,
                           KEY_BACKSPACE=263, KEY_ENTER=343, KEY_MOUSE=409)
        self.curses.color_pair.return_value = 0
        conn = connect(self.dbPath)
        self.addCleanup(conn.close)
        with patch.object(App, "_detectStorage"):
            self.app = App(self.curses, self.screen, conn, self.cuvPath, self.dictPath)

    def assertPosition(self, first, last, current, total):
        self.screen.addstr.reset_mock()
        self.app.draw()
        header = self.screen.addstr.call_args_list[0].args[2]
        self.assertTrue(header.endswith(f"第{first}-{last}節({current})/共{total}節"), header)
        self.assertEqual(sum(cwidth(c) for c in header), self.screen.getmaxyx()[1] - 1)

    def test_lastVerseJumpAndManualScroll(self):
        self.app._executeCommand("genesis 1 3")
        self.assertPosition(2, 3, 3, 3)
        self.assertEqual(self.app.clickMapRead[1].verse, 2)
        with patch.object(self.app, "_copyToClipboard", return_value=True) as copy:
            self.app.handleKey("y")
            self.assertIn("1:3", copy.call_args.args[0])
        self.app.handleKey(" ")
        self.assertPosition(2, 3, 3, 3)
        self.app._executeCommand("1")
        self.app.handleKey("b")
        self.assertPosition(2, 3, 3, 3)
        self.assertEqual(self.app._currentContextRef()[2], 3)
        self.app._handleMouse(1, 0, self.curses.BUTTON4_PRESSED)
        self.assertPosition(1, 2, 1, 3)

    def test_searchPositionsResultAndKeepsSelectionAtChapterEnd(self):
        self.app._executeCommand("search 2")
        self.app.handleKey("\n")
        self.assertPosition(2, 3, 2, 3)
        self.assertEqual(self.app.clickMapRead[1].verse, 2)
        self.assertEqual(self.app.recoveryWorld.expanded, {2})

        self.app._executeCommand("search 3")
        self.app.draw()
        self.app._handleMouse(1, 0, self.curses.BUTTON1_CLICKED)
        self.assertPosition(2, 3, 3, 3)
        self.assertEqual(self.app._currentContextRef()[2], 3)
        self.assertEqual(self.app.clickMapRead[1].verse, 2)
        self.app.handleKey("b")
        self.assertEqual(self.app.mode, "search_results")
        self.app.handleKey("b")
        self.assertPosition(2, 3, 2, 3)
        self.assertEqual(self.app._currentContextRef()[2], 2)

    def test_clickSelectsInPlaceUntilKeyboardScroll(self):
        self.app.handleKey("\n")
        self.app.handleKey("\n")
        self.assertPosition(1, 2, 1, 3)
        world = self.app.recoveryWorld
        self.app._handleMouse(4, 0, self.curses.BUTTON1_CLICKED)
        self.assertPosition(1, 2, 2, 3)
        self.assertEqual(self.app._currentContextRef()[2], 2)
        self.assertEqual(world.readScroll, 0)
        self.assertIn(2, world.expanded)
        self.app.handleKey("j")
        self.assertPosition(1, 2, 1, 3)
        self.assertEqual(self.app._currentContextRef()[2], 1)

    def test_clickChapterUsesClickedColumn(self):
        self.app.handleKey("\n")
        world = self.app.recoveryWorld
        world.chapterCount = 12
        self.app.draw()
        self.app._handleMouse(1, 24, self.curses.BUTTON1_CLICKED)
        self.assertEqual(self.app.mode, "read")
        self.assertEqual(world.selectedChapter, 4)

        self.app.mode = "chapters"
        self.app.draw()
        self.app._handleMouse(2, 24, self.curses.BUTTON1_CLICKED)
        self.assertEqual(world.selectedChapter, 9)

        self.app.handleKey("s")
        self.app.handleKey("\n")
        strong = self.app.strongWorld
        strong.chapterCount = 12
        self.app.draw()
        self.app._handleMouse(2, 16, self.curses.BUTTON1_CLICKED)
        self.assertEqual(self.app.mode, "strong_read")
        self.assertEqual(strong.selectedChapter, 8)

    def test_rangeIncludesWrappedTextAndTracksAvailableRows(self):
        self.screen.getmaxyx.return_value = (2, 18)
        self.app._executeCommand("genesis 1 1")
        self.app.handleKey("j")
        self.assertPosition(1, 1, 1, 3)
        world = self.app.recoveryWorld
        self.assertGreater(world.readScroll, world.verseRow[1])

        self.screen.getmaxyx.return_value = (12, 48)
        self.assertPosition(1, 3, 1, 3)
        self.screen.getmaxyx.return_value = (5, 48)
        self.assertPosition(1, 2, 1, 3)
        self.app.handleKey(":")
        self.assertPosition(1, 1, 1, 3)

    def test_strongSearchAndClicks(self):
        self.addCleanup(self.app._openStrongConn().close)
        self.app.handleKey("s")
        self.app._executeCommand("search 第二節")
        self.app.handleKey("\n")
        self.assertPosition(1, 2, 2, 2)
        self.assertEqual(self.app.clickMapRead[1].verse, 1)
        start, _, key = self.app.clickMapStrongWords[1][0]
        self.app._handleMouse(1, start, self.curses.BUTTON1_CLICKED)
        self.assertPosition(1, 2, 1, 2)
        self.assertIn(key, self.app.strongWorld.expanded)

        self.app._handleMouse(1, start, self.curses.BUTTON1_CLICKED)
        self.app.draw()
        self.app._handleMouse(3, 0, self.curses.BUTTON1_CLICKED)
        self.assertPosition(1, 2, 2, 2)
        self.assertEqual(self.app._currentContextRef()[2], 2)
        self.assertEqual(self.app.strongWorld.readScroll, 0)
        self.app.handleKey(self.curses.KEY_RIGHT)
        self.assertPosition(1, 1, 1, 1)

    def test_ctrlCExitsGracefullyFromAnyMode(self):
        self.assertFalse(self.app.handleKey(3))
        self.app._executeCommand("genesis 1 1")
        self.app.handleKey("/")
        self.assertEqual(self.app.mode, "search_input")
        self.assertFalse(self.app.handleKey("\x03"))
        self.app.handleKey(27)
        self.app.handleKey(":")
        self.assertTrue(self.app.commandMode)
        self.assertFalse(self.app.handleKey(3))

    def test_runLoopKeyboardInterruptExitsGracefully(self):
        self.curses.error = Exception
        self.screen.get_wch.side_effect = KeyboardInterrupt
        self.assertIsNone(self.app.run())

    def test_cliMainKeyboardInterruptExits130(self):
        from unittest.mock import patch

        from bibletui import cli
        with patch.object(cli, "_main", side_effect=KeyboardInterrupt):
            with self.assertRaises(SystemExit) as ctx:
                cli.main()
        self.assertEqual(ctx.exception.code, 130)

    def addOtherChapterVerse(self):
        with closing(sqlite3.connect(self.dbPath)) as conn:
            conn.execute(
                "INSERT INTO content VALUES('big5',1,2,1,'恢復本測試甲乙丙9',0)")
            conn.commit()

    def test_searchInputArrowKeysEditInsteadOfInserting(self):
        self.app._executeCommand("genesis 1 1")
        self.app.handleKey("/")
        self.assertEqual(self.app.mode, "search_input")
        for key in "測試":
            self.app.handleKey(key)
        self.app.handleKey(self.curses.KEY_LEFT)
        self.app.handleKey("X")
        self.assertEqual(self.app.searchInputText, "測X試")
        self.app.handleKey(self.curses.KEY_UP)
        self.app.handleKey(self.curses.KEY_DOWN)
        self.assertEqual(self.app.searchInputText, "測X試")
        self.app.handleKey(self.curses.KEY_HOME)
        self.app.handleKey(self.curses.KEY_DC)
        self.assertEqual(self.app.searchInputText, "X試")
        self.app.handleKey(self.curses.KEY_END)
        self.app.handleKey(self.curses.KEY_BACKSPACE)
        self.assertEqual(self.app.searchInputText, "X")

    def test_searchScopeSelectionBelowInput(self):
        self.addOtherChapterVerse()
        self.screen.getmaxyx.return_value = (12, 48)
        self.app._executeCommand("genesis 1 1")
        self.app.handleKey("/")
        self.screen.addstr.reset_mock()
        self.app.draw()
        shown = [call.args[2] for call in self.screen.addstr.call_args_list]
        self.assertTrue(any("全經文" in text for text in shown), shown)
        self.assertTrue(any("本章（創世記 第1章）" in text for text in shown), shown)
        for key in "測試":
            self.app.handleKey(key)
        self.app.handleKey("\n")
        self.assertEqual(len(self.app.searchResults), 4)
        self.app.handleKey("/")
        self.assertEqual(self.app.mode, "search_input")
        self.app.handleKey(self.curses.KEY_DOWN)
        self.assertEqual(self.app.searchScope, "chapter")
        self.app.handleKey("\n")
        self.assertEqual(len(self.app.searchResults), 3)
        self.assertTrue(all(r["chapter"] == 1 for r in self.app.searchResults))
        self.assertIn("本章 創世記 第1章", self.app.searchQuery)

    def test_chapterSearchFromCommandLine(self):
        self.addOtherChapterVerse()
        self.app._executeCommand("genesis 1 1")
        self.app.handleKey("f")
        self.assertTrue(self.app.commandMode)
        self.assertEqual(self.app.cmdBuffer, "search-chapter ")
        self.app.handleKey(self.curses.KEY_LEFT)
        self.app.handleKey(self.curses.KEY_RIGHT)
        for key in "測試":
            self.app.handleKey(key)
        self.app.handleKey("\n")
        self.assertEqual(self.app.mode, "search_results")
        self.assertEqual(self.app.searchScope, "chapter")
        self.assertEqual(len(self.app.searchResults), 3)

        self.app.handleKey("b")
        self.app.handleKey(6)
        self.assertEqual(self.app.cmdBuffer, "search-chapter ")
        self.app.handleKey(27)
        self.assertFalse(self.app.commandMode)

    def test_strongChapterSearchFromCommandLine(self):
        self.app.handleKey("s")
        self.app.handleKey("\n")
        self.app.handleKey("\n")
        self.assertEqual(self.app.mode, "strong_read")
        self.app.handleKey("f")
        for key in "測試":
            self.app.handleKey(key)
        self.app.handleKey("\n")
        self.assertEqual(self.app.searchKind, "strong")
        self.assertEqual(self.app.searchScope, "chapter")
        self.assertEqual(
            [(r["book_index"], r["chapter"]) for r in self.app.searchResults],
            [(1, 1)])

    def test_rCyclesThroughExternalAndInstalledDbsAtCurrentVerse(self):
        os.makedirs(self.dataDir)
        other = os.path.join(self.dataDir, "另一版.db")
        fixtures.makeRecoveryDb(other)
        with closing(sqlite3.connect(other)) as conn:
            conn.executescript("""
                UPDATE book_name SET name='另一卷名' WHERE book_index=1 AND language='big5';
                UPDATE content SET content='另一版經文' WHERE language='big5';
                DROP TABLE outline;
                DROP TABLE footnote;
            """)
        self.addCleanup(lambda: self.app.conn.close())
        with patch("bibletui.tui.modules.scanModules", return_value=scanModules([self.dataDir])):
            self.app._executeCommand("genesis 1 2")
            self.app.handleKey("r")
            self.assertEqual(self.app.mode, "read")
            self.assertEqual(self.app._currentContextRef(), (1, 1, 2))
            self.assertEqual(self.app.recoveryWorld.books[0][1], "另一卷名")
            self.app.draw()
            shown = [call.args[2] for call in self.screen.addstr.call_args_list]
            self.assertTrue(any("另一版.db" in s for s in shown))
            self.assertTrue(any("另一版經文" in s for s in shown))
            self.app.handleKey("R")
            self.assertTrue(os.path.samefile(self.app.recoveryPath, self.dbPath))
            self.app.handleKey("b")
            self.assertTrue(os.path.samefile(self.app.recoveryPath, other))
            self.assertEqual(self.app._currentContextRef(), (1, 1, 2))
            self.app.handleKey("s")
            self.app.handleKey("r")
            self.assertEqual(self.app.mode, "books")
            self.assertTrue(os.path.samefile(self.app.recoveryPath, other))
        self.assertFalse(os.path.exists(os.path.join(self.dataDir, "config.json")))

    def test_rWithoutAnotherDbAndWithMissingBook(self):
        with patch("bibletui.tui.modules.scanModules", return_value=[]):
            self.app.handleKey("r")
            self.assertIn("沒有其他", self.app.statusMessage)
        self.app.handleKey("/")
        self.app.handleKey("r")
        self.assertEqual(self.app.searchInputText, "r")
        self.app.handleKey(27)
        self.app._executeCommand("genesis 1 1")
        other = os.path.join(self.files, "partial.db")
        fixtures.makeRecoveryDb(other)
        with closing(sqlite3.connect(other)) as conn:
            conn.executescript("DELETE FROM book_name WHERE book_index != 43;")
        self.addCleanup(lambda: self.app.conn.close())
        with patch("bibletui.tui.modules.scanModules", return_value=scanModules([self.files])):
            self.app.handleKey("r")
            self.assertEqual(self.app.mode, "books")
            self.assertEqual(self.app.recoveryWorld.books, [(43, "約翰福音")])
            self.app.handleKey("\n")
            self.assertEqual(self.app.recoveryWorld.selectedBookIndex, 43)
