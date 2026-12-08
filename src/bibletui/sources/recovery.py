"""恢復本（bible.db）資料來源。"""

import os
import sqlite3
import sys
from contextlib import closing
from functools import cached_property
from pathlib import Path

from ..constants import zhLangs


def openRecoveryDb(path):
    uri = Path(path).absolute().as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        if not {"content", "book_name"} <= RecoverySource(conn).tables:
            raise sqlite3.DatabaseError("請確認 content、book_name 資料表及其欄位")
    except sqlite3.Error:
        conn.close()
        raise
    return conn


def isRecoveryDb(path):
    try:
        with closing(openRecoveryDb(path)):
            return True
    except (OSError, sqlite3.Error):
        return False


def connect(dbPath):
    if not os.path.exists(dbPath):
        sys.stderr.write(f"找不到資料庫檔案: {dbPath}\n")
        sys.exit(1)
    try:
        return openRecoveryDb(dbPath)
    except (OSError, sqlite3.Error) as e:
        sys.stderr.write(f"無法讀取恢復本資料庫 {dbPath}：{e}\n")
        sys.exit(1)


class RecoverySource:
    def __init__(self, conn, lang="big5"):
        self.conn = conn
        self.lang = lang

    @cached_property
    def tables(self):
        schema = {
            "content": {"language", "book_index", "chapter", "section", "content"},
            "book_name": {"language", "book_index", "name", "acronym_name"},
            "outline": {"language", "book_index", "chapter", "section", "flag", "level", "outline"},
            "footnote": {"language", "book_index", "chapter", "section", "location", "seq", "note"},
            "book_intro": {"language", "book_index", "type", "intro"},
        }
        present = set()
        for name, required in schema.items():
            columns = {r[1].lower() for r in self.conn.execute(f"PRAGMA table_info({name})")}
            if required <= columns:
                present.add(name)
        return present

    def resolveBook(self, name):
        name = name.strip()
        cur = self.conn.cursor()
        row = cur.execute(
            "SELECT book_index FROM book_name WHERE name = ? OR acronym_name = ? LIMIT 1",
            (name, name),
        ).fetchone()
        if row:
            return row["book_index"]

        row = cur.execute(
            "SELECT book_index FROM book_name WHERE lower(name) = lower(?) "
            "OR lower(acronym_name) = lower(?) LIMIT 1",
            (name, name),
        ).fetchone()
        if row:
            return row["book_index"]

        row = cur.execute(
            "SELECT book_index FROM book_name WHERE name LIKE ? OR acronym_name LIKE ? LIMIT 1",
            (f"%{name}%", f"%{name}%"),
        ).fetchone()
        if row:
            return row["book_index"]
        return None

    def bookName(self, bookIndex, lang=None):
        lang = self.lang if lang is None else lang
        cur = self.conn.cursor()
        row = cur.execute(
            "SELECT name FROM book_name WHERE book_index=? AND language=?",
            (bookIndex, lang),
        ).fetchone()
        return row["name"] if row else f"[book {bookIndex}]"

    def bookAcronym(self, bookIndex, lang, default=None):
        cur = self.conn.cursor()
        row = cur.execute(
            "SELECT acronym_name FROM book_name WHERE book_index=? AND language=?",
            (bookIndex, lang),
        ).fetchone()
        return row["acronym_name"] if row else default

    def listBooks(self, lang=None):
        lang = self.lang if lang is None else lang
        cur = self.conn.cursor()
        rows = cur.execute(
            "SELECT book_index, name FROM book_name WHERE language=? ORDER BY book_index",
            (lang,),
        ).fetchall()
        return [(r["book_index"], r["name"]) for r in rows]

    def outlines(self, lang, bookIndex, chapter):
        if "outline" not in self.tables:
            return {}
        cur = self.conn.cursor()
        rows = cur.execute(
            "SELECT section, flag, level, outline FROM outline "
            "WHERE language=? AND book_index=? AND chapter=? "
            "ORDER BY section ASC, flag ASC, level ASC",
            (lang, bookIndex, chapter),
        ).fetchall()
        bySection = {}
        for r in rows:
            bySection.setdefault(r["section"], []).append(r)
        return bySection

    def footnotes(self, lang, bookIndex, chapter, section):
        if "footnote" not in self.tables:
            return []
        cur = self.conn.cursor()
        rows = cur.execute(
            "SELECT location, seq, note FROM footnote "
            "WHERE language=? AND book_index=? AND chapter=? AND section=? "
            "ORDER BY seq ASC",
            (lang, bookIndex, chapter, section),
        ).fetchall()
        return rows

    def footnote(self, bookIndex, chapter, section, seq, lang=None):
        if "footnote" not in self.tables:
            return None
        lang = self.lang if lang is None else lang
        cur = self.conn.cursor()
        return cur.execute(
            "SELECT note FROM footnote WHERE language=? AND book_index=? "
            "AND chapter=? AND section=? AND seq=?",
            (lang, bookIndex, chapter, section, seq),
        ).fetchone()

    def maxChapter(self, bookIndex):
        cur = self.conn.cursor()
        row = cur.execute(
            "SELECT MAX(chapter) AS m FROM content WHERE language=? AND book_index=?",
            (self.lang, bookIndex),
        ).fetchone()
        return row["m"] or 1

    def chapterRows(self, bookIndex, chapter, lang):
        cur = self.conn.cursor()
        return cur.execute(
            "SELECT section, content FROM content WHERE language=? AND book_index=? "
            "AND chapter=? ORDER BY section",
            (lang, bookIndex, chapter),
        ).fetchall()

    def verseText(self, bookIndex, chapter, section, lang):
        cur = self.conn.cursor()
        return cur.execute(
            "SELECT content FROM content WHERE language=? AND book_index=? "
            "AND chapter=? AND section=?",
            (lang, bookIndex, chapter, section),
        ).fetchone()

    def search(self, lang, includeTerms, excludeTerms=()):
        where = " AND ".join(["content LIKE ?"] * len(includeTerms))
        params = [lang] + [f"%{t}%" for t in includeTerms]
        sql = f"SELECT book_index, chapter, section, content FROM content WHERE language=? AND ({where})"
        if excludeTerms:
            notWhere = " OR ".join(["content LIKE ?"] * len(excludeTerms))
            sql += f" AND NOT ({notWhere})"
            params += [f"%{t}%" for t in excludeTerms]
        sql += " ORDER BY book_index, chapter, section"
        cur = self.conn.cursor()
        rows = cur.execute(sql, params).fetchall()
        acrLang = lang if lang in zhLangs else "big5"
        results = []
        for r in rows:
            results.append({
                "book_index": r["book_index"],
                "acr": self.bookAcronym(r["book_index"], acrLang, str(r["book_index"])),
                "chapter": r["chapter"],
                "section": r["section"],
                "content": r["content"],
            })
        return results

    def intros(self, bookIndex, lang=None):
        if "book_intro" not in self.tables:
            return []
        lang = self.lang if lang is None else lang
        cur = self.conn.cursor()
        return cur.execute(
            "SELECT type, intro FROM book_intro WHERE language=? AND book_index=? ORDER BY type",
            (lang, bookIndex),
        ).fetchall()


def resolveBook(conn, name):
    return RecoverySource(conn).resolveBook(name)


def bookDisplayName(conn, bookIndex, lang="big5"):
    return RecoverySource(conn).bookName(bookIndex, lang)


def getOutlines(conn, lang, bookIndex, chapter):
    return RecoverySource(conn).outlines(lang, bookIndex, chapter)


def getFootnotes(conn, lang, bookIndex, chapter, section):
    return RecoverySource(conn).footnotes(lang, bookIndex, chapter, section)
