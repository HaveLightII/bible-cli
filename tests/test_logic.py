import os
import sqlite3
import sys
import unittest
from unittest import mock

import fixtures
from bibletui import install as ins
from bibletui.logic import query as logicQuery
from bibletui.modules import scanModules
from bibletui.resources import isLogicDb
from bibletui.tui.text import textWidth, wrapHanging


def makeLogicDb(path):
    c = sqlite3.connect(path)
    c.executescript("""
        CREATE TABLE note(id integer primary key, book integer, chapter integer,
            verse integer, seq integer, ref text unique, sha256 text,
            progress text, calibration integer);
        CREATE TABLE proposition(pid text primary key, id integer, ordinal integer,
            claim text, voice text, scope text, explicit text, implicit text,
            rule text, result text, theorem text, confidence text,
            limitation text, line integer);
        CREATE TABLE theorem(name text primary key, source text, line integer, axioms text);
        CREATE TABLE dependency(src text, dst text, kind text);
        CREATE TABLE semantic(scenario text, src text, dst text, kind text, why text);
        CREATE TABLE analysis(id integer, claim text, premises text, status text,
            theorem text, limitation text, source text, line integer);
        CREATE TABLE info(key text primary key, value text not null);
    """)
    c.execute("INSERT INTO note VALUES(101,48,5,1,1,'加 5:1 註 1','x','逐段已核',0)")
    c.execute("INSERT INTO note VALUES(102,1,1,1,1,'創 1:1 註 1','y','逐段已核',0)")
    c.execute("INSERT INTO theorem VALUES('Recovery.Test.thm','Recovery/Test.lean',7,'')")
    c.execute("INSERT INTO theorem VALUES('Recovery.OldTestament.sharedThemeNotUnique',"
              "'Recovery/OldTestament/Studies.lean',130,'')")
    c.execute("INSERT INTO proposition VALUES('101.1',101,1,'測試命題甲','採納','範圍甲',"
              "'給定甲','-','推論甲','反模型','Recovery.Test.thm','高','限制甲',2)")
    c.execute("INSERT INTO proposition VALUES('102.1',102,1,"
              "'測試命題乙的完整主張需要在窄寬終端機正確折行並保持縮排','採納','範圍乙',"
              "'給定乙','另需乙','推論乙','證明',"
              "'Recovery.OldTestament.sharedThemeNotUnique','中',"
              "'限制乙的完整說明需要在窄寬終端機正確折行，續行應與內容起始欄對齊',3)")
    c.execute("INSERT INTO dependency VALUES('102.1','101.1','判讀依據')")
    c.execute("INSERT INTO analysis VALUES(101,'衝突測試','前提','X',NULL,'限制丙','Recovery/Test.tsv',4)")
    c.executemany("INSERT INTO info VALUES(?,?)", [("lean", "4.24.0"), ("criteria", "2026-12-12.4")])
    c.commit()
    c.close()


class LogicDbTests(fixtures.TempCase):
    def setUp(self):
        super().setUp()
        self.logicPath = os.path.join(self.files, "bible-logic-v9.db")
        makeLogicDb(self.logicPath)

    def test_isLogicDb(self):
        self.assertTrue(isLogicDb(self.logicPath))
        fixtures.makeRecoveryDb(self.dbPath)
        self.assertFalse(isLogicDb(self.dbPath))
        self.assertFalse(isLogicDb(os.path.join(self.files, "missing.db")))

    def test_installAndList(self):
        dest = os.path.join(self.tmp, "dest")
        status, msg = ins.installOne(self.logicPath, dest)
        self.assertEqual(status, "installed", msg)
        self.assertIn("邏輯庫", msg)
        self.assertTrue(os.path.isfile(os.path.join(dest, "bible-logic-v9.db")))
        infos = scanModules([dest])
        self.assertEqual([(m.kind, m.id) for m in infos], [("logic", "bible-logic-v9")])

    def test_resolveLogicDb(self):
        self.assertEqual(logicQuery.resolveLogicDb(self.logicPath), self.logicPath)
        self.assertIsNone(logicQuery.resolveLogicDb(os.path.join(self.files, "nope.db")))
        with mock.patch.dict(os.environ, {"BIBLE_LOGIC_DB": self.logicPath}):
            self.assertEqual(logicQuery.resolveLogicDb(), self.logicPath)

    def test_cliOverviewRefIdStatus(self):
        r = self.run_(["logic", "--db", self.logicPath])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("命題 2 項", r.stdout)
        self.assertIn("A 反模型：1", r.stdout)
        r = self.run_(["logic", "加", "5:1", "--db", self.logicPath])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("加 5:1 註 1", r.stdout)
        self.assertIn("測試命題甲", r.stdout)
        self.assertIn("依據　102.1", r.stdout)
        self.assertIn("Recovery.Test.thm", r.stdout)
        r = self.run_(["logic", "102", "--db", self.logicPath])
        self.assertIn("測試命題乙", r.stdout)
        r = self.run_(["logic", "101.1", "--db", self.logicPath])
        self.assertIn("命題 101.1", r.stdout)
        r = self.run_(["logic", "--status", "A", "--db", self.logicPath])
        self.assertIn("共 1 項", r.stdout)
        r = self.run_(["logic", "--status", "X", "--db", self.logicPath])
        self.assertIn("衝突測試", r.stdout)

    def test_cliMissingDb(self):
        r = self.run_(["logic", "--db", os.path.join(self.files, "nope.db")])
        self.assertEqual(r.returncode, 1)
        self.assertIn("找不到邏輯庫", r.stderr)

    def test_dataInstallLogicViaCli(self):
        r = self.run_(["data", "install", "--from-file", self.logicPath])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("邏輯庫", r.stdout)
        r = self.run_(["data", "list"])
        self.assertIn("邏輯庫", r.stdout)
        self.assertIn("bible-logic-v9", r.stdout)
        r = self.run_(["logic"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("命題 2 項", r.stdout)


class LogicTuiTests(fixtures.TempCase):
    def setUp(self):
        super().setUp()
        self.makeAll()
        self.logicPath = os.path.join(self.files, "bible-logic-v9.db")
        makeLogicDb(self.logicPath)
        from bibletui.sources.recovery import connect
        from bibletui.tui.app import App
        self.screen = mock.Mock()
        self.screen.getmaxyx.return_value = (30, 100)
        self.curses = mock.Mock(COLS=100, A_BOLD=256, BUTTON1_CLICKED=1,
                                BUTTON1_PRESSED=2, BUTTON1_DOUBLE_CLICKED=4,
                                BUTTON4_PRESSED=8, BUTTON5_PRESSED=16)
        self.curses.color_pair.return_value = 0
        conn = connect(self.dbPath)
        self.addCleanup(conn.close)
        with mock.patch.object(App, "_detectStorage"):
            self.app = App(self.curses, self.screen, conn, self.cuvPath, self.dictPath)
        self.app._executeCommand("genesis 1 1")

    def test_refLogicText(self):
        conn = logicQuery.connectLogic(self.logicPath)
        try:
            title, body = logicQuery.refLogicText(conn, 1, 1, 1)
            self.assertIn("邏輯檢視 創世記 1:1", title)
            self.assertIn("測試命題乙", body)
            self.assertIn("另需　另需乙", body)
            self.assertIn("sharedThemeNotUnique", body)
            self.assertIsNone(logicQuery.refLogicText(conn, 1, 1, 2))
        finally:
            conn.close()

    def test_formatLogicViewWidths(self):
        conn = logicQuery.connectLogic(self.logicPath)
        try:
            data = logicQuery.refLogicView(conn, 1, 1, 1)
        finally:
            conn.close()
        for width in (40, 80, 120):
            title, lines = logicQuery.formatLogicView(data, width)
            self.assertLessEqual(textWidth(title), width - 2, (width, title))
            self.assertTrue(all(textWidth(line) <= width - 1 for line in lines),
                            (width, [line for line in lines
                                     if textWidth(line) > width - 1]))
        title, lines = logicQuery.formatLogicView(data, 40)
        self.assertEqual(title, "邏輯檢視 創 1:1 · 1註 · b返回")
        self.assertIn("        機正確折行，續行應與內容起始欄", lines)
        self.assertIn("        對齊", lines)
        self.assertIn("  定理　sharedThemeNotUnique", lines)
        self.assertIn("        Studies.lean:130", lines)
        _title, lines = logicQuery.formatLogicView(data, 120)
        self.assertIn("  定理　Recovery.OldTestament.sharedThemeNotUnique", lines)
        self.assertIn("        logic/Recovery/OldTestament/Studies.lean:130", lines)

    def test_wrapHangingFieldAndTitle(self):
        lines = wrapHanging("  限制　完整性在這裡是出發點，未列判定準則", 39)
        self.assertEqual(lines[1], "        準則")
        lines = wrapHanging("〔1.2〕A 反模型 · 採納 · 把握度高", 20)
        self.assertTrue(all(textWidth(line) <= 20 for line in lines))
        self.assertTrue(lines[1].startswith("  "))

    def test_narrowDrawTitleAndLinesFit(self):
        self.screen.getmaxyx.return_value = (30, 40)
        with mock.patch.dict(os.environ, {"BIBLE_LOGIC_DB": self.logicPath}):
            self.app.handleKey("l")
            self.app.draw()
        drawn = [call.args[2] for call in self.screen.addstr.call_args_list
                 if len(call.args) >= 3 and isinstance(call.args[2], str)]
        self.assertTrue(any("邏輯檢視 創 1:1" in line for line in drawn))
        self.assertTrue(all(textWidth(line.rstrip()) <= 39 for line in drawn),
                        [line for line in drawn if textWidth(line.rstrip()) > 39])

    def test_lAndLOpenLogicViewAndBackKeepsPosition(self):
        with mock.patch.dict(os.environ, {"BIBLE_LOGIC_DB": self.logicPath}):
            for key in ("l", "L"):
                self.app.handleKey(key)
                self.assertEqual(self.app.mode, "text_view")
                self.assertIn("邏輯檢視", self.app._textViewTitle)
                self.assertIn("測試命題乙", self.app._textViewRaw)
                self.app.draw()
                self.app.handleKey("j")
                self.assertEqual(self.app._textViewScroll, 1)
                self.app.handleKey("b")
                self.assertEqual(self.app.mode, "read")
                self.assertEqual(self.app._currentContextRef(), (1, 1, 1))

    def test_missingDbPrompts(self):
        with mock.patch.dict(os.environ, {"BIBLE_LOGIC_DB": ""}), \
                mock.patch.object(logicQuery, "userDataDir", return_value=self.tmp), \
                mock.patch("os.getcwd", return_value=self.tmp):
            self.app.handleKey("l")
        self.assertEqual(self.app.mode, "read")
        self.assertIn("找不到邏輯庫", self.app.statusMessage)
        self.assertIn("data install", self.app.statusMessage)

    def test_missingExtraPrompts(self):
        with mock.patch.dict(sys.modules, {"bibletui.logic.query": None}):
            self.app.handleKey("L")
        self.assertEqual(self.app.mode, "read")
        self.assertIn('bibletool[logic]', self.app.statusMessage)

    def test_noRecordPrompts(self):
        self.app._executeCommand("genesis 1 2")
        with mock.patch.dict(os.environ, {"BIBLE_LOGIC_DB": self.logicPath}):
            self.app.handleKey("l")
        self.assertEqual(self.app.mode, "read")
        self.assertIn("無註解紀錄", self.app.statusMessage)


if __name__ == "__main__":
    unittest.main()
