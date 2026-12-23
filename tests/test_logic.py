import os
import sqlite3
import unittest
from unittest import mock

import fixtures
from bibletui import install as ins
from bibletui.logic import query as logicQuery
from bibletui.modules import scanModules
from bibletui.resources import isLogicDb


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
    c.execute("INSERT INTO proposition VALUES('101.1',101,1,'測試命題甲','採納','範圍甲',"
              "'給定甲','-','推論甲','反模型','Recovery.Test.thm','高','限制甲',2)")
    c.execute("INSERT INTO proposition VALUES('102.1',102,1,'測試命題乙','採納','範圍乙',"
              "'給定乙','另需乙','推論乙','證明',NULL,'中','限制乙',3)")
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


if __name__ == "__main__":
    unittest.main()
