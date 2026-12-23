"""恢復本註解邏輯庫查詢：概況、經文位置、註號與判讀狀態。"""

import glob
import os
import re
import shutil
import sqlite3
import sys
from contextlib import closing

from . import Version
from ..books import bookAliasZh, resolveAnyBookName, zhBookNames
from ..tui.text import fitWidth, textWidth, wrapHanging
from ..paths import launchCommand, userDataDir
from ..resources import isLogicDb

statusNames = {
    "P": "證明", "A": "反模型", "C": "相容",
    "H": "條件", "N": "無推導", "X": "嚴格衝突",
}
resultCodes = {v: k for k, v in statusNames.items()}


def resolveLogicDb(explicit=None):
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    env = os.environ.get("BIBLE_LOGIC_DB")
    if env and os.path.isfile(env):
        return env
    for base in (userDataDir(), os.getcwd()):
        for path in sorted(glob.glob(os.path.join(base, "bible-logic*.db")), reverse=True):
            if isLogicDb(path):
                return path
    return None


def connectLogic(path):
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.execute("PRAGMA query_only=on")
    return conn


def _termWidth():
    return max(20, min(120, shutil.get_terminal_size().columns - 1))


def _theoremLoc(source, line, width):
    path = f"logic/{source}:{line}"
    if width < 60:
        return f"{source.rsplit('/', 1)[-1]}:{line}"
    if width < 100 and textWidth(path) > width - 8:
        return f"{source}:{line}"
    return path


def _propData(conn, row):
    pid = row[0]
    theorem = row[8]
    deps = [r[0] for r in conn.execute(
        "SELECT src FROM dependency WHERE dst=? ORDER BY src", (pid,))]
    loc = None
    if theorem:
        loc = conn.execute(
            "SELECT source, line FROM theorem WHERE name=?", (theorem,)).fetchone()
    return row, deps, loc


def formatProposition(data, width=100):
    row, deps, loc = data
    pid, claim, voice, scope, given, extra, rule, result, theorem, confidence, limit = row
    code = resultCodes.get(result, "?")
    logical = [(f"〔{pid}〕{code} {result} · {voice} · 把握度{confidence}", 2),
               (f"  {claim}", 2),
               (f"  範圍　{scope}", 8), (f"  給定　{given}", 8)]
    if extra and extra != "-":
        logical.append((f"  另需　{extra}", 8))
    logical.append((f"  推論　{rule}", 8))
    logical.append((f"  限制　{limit}", 8))
    if deps:
        logical.append((f"  依據　{'、'.join(deps)}", 8))
    if theorem:
        name = theorem.rsplit(".", 1)[-1] if width < 72 else theorem
        logical.append((f"  定理　{name}", 8))
        if loc:
            logical.append((f"        {_theoremLoc(loc[0], loc[1], width)}", 8))
    lines = []
    for text, hang in logical:
        lines.extend(wrapHanging(text, width, hang))
    return lines


def propositionLines(conn, row, width=100):
    return formatProposition(_propData(conn, row), width)


def printProposition(conn, row, width=None):
    for line in propositionLines(conn, row, width or _termWidth()):
        print(line)


propCols = ("pid, claim, voice, scope, explicit, implicit, rule, result, "
            "theorem, confidence, limitation")


def _noteData(conn, noteId):
    row = conn.execute("SELECT ref FROM note WHERE id=?", (noteId,)).fetchone()
    if not row:
        return None
    rows = conn.execute(
        f"SELECT {propCols} FROM proposition WHERE id=? ORDER BY ordinal",
        (noteId,)).fetchall()
    return row[0], noteId, [_propData(conn, r) for r in rows]


def formatNote(data, width=100):
    ref, noteId, props = data
    lines = wrapHanging(f"{ref}（ID {noteId}）", width, 0)
    if not props:
        lines.append("  （無命題紀錄）")
    for i, prop in enumerate(props):
        if i:
            lines.append("")
        lines.extend(formatProposition(prop, width))
    return lines


def noteLines(conn, noteId, width=100):
    data = _noteData(conn, noteId)
    return None if data is None else formatNote(data, width)


def printNote(conn, noteId, width=None):
    lines = noteLines(conn, noteId, width or _termWidth())
    if lines is None:
        print(f"查無原註 ID {noteId}")
        return False
    print()
    for line in lines:
        print(line)
    return True


def formatLogicTitle(book, chapter, verse, count, width):
    name = zhBookNames[book - 1]
    alias = bookAliasZh[book - 1]
    candidates = [
        f"邏輯檢視 {name} {chapter}:{verse}（{count} 則註，b/Esc 返回）",
        f"邏輯檢視 {alias} {chapter}:{verse} · {count}註 · b返回",
        f"邏輯 {alias}{chapter}:{verse} {count}註 b返",
        f"{alias}{chapter}:{verse} {count}註",
    ]
    for title in candidates:
        if textWidth(title) <= width:
            return title
    return fitWidth(candidates[-1], max(1, width)).rstrip()


def refLogicView(conn, book, chapter, verse):
    ids = [r[0] for r in conn.execute(
        "SELECT id FROM note WHERE book=? AND chapter=? AND verse=? ORDER BY seq",
        (book, chapter, verse))]
    if not ids:
        return None
    notes = [d for d in (_noteData(conn, i) for i in ids) if d]
    return book, chapter, verse, notes


def formatLogicView(data, width):
    book, chapter, verse, notes = data
    bodyWidth = max(20, width - 1)
    title = formatLogicTitle(book, chapter, verse, len(notes), max(10, width - 2))
    lines = []
    for i, note in enumerate(notes):
        if i:
            lines.extend(["", "─" * min(24, bodyWidth), ""])
        lines.extend(formatNote(note, bodyWidth))
    return title, lines


def refLogicText(conn, book, chapter, verse, width=100):
    data = refLogicView(conn, book, chapter, verse)
    if data is None:
        return None
    title, lines = formatLogicView(data, width + 1)
    return title, "\n".join(lines)


def printOverview(conn, path):
    counts = dict(conn.execute(
        "SELECT result, COUNT(*) FROM proposition GROUP BY result").fetchall())
    info = dict(conn.execute("SELECT key, value FROM info").fetchall())
    total = sum(counts.values())
    notes = conn.execute("SELECT COUNT(*) FROM note").fetchone()[0]
    theorems = conn.execute("SELECT COUNT(*) FROM theorem").fetchone()[0]
    deps = conn.execute("SELECT COUNT(*) FROM dependency").fetchone()[0]
    semantic = conn.execute("SELECT COUNT(*) FROM semantic").fetchone()[0] \
        if conn.execute("SELECT 1 FROM sqlite_master WHERE name='semantic'").fetchone() else 0
    print(f"邏輯庫：{path}")
    print(f"註 {notes:,} 則　命題 {total:,} 項　定理 {theorems:,} 條"
          f"　逐項相依 {deps:,} 條　語義關係 {semantic:,} 條")
    for code in "PACHN":
        name = statusNames[code]
        print(f"  {code} {name}：{counts.get(name, 0):,}")
    if info.get("lean"):
        print(f"Lean {info['lean']}")
    if info.get("criteria"):
        print(f"判讀準則版本：{Version(info['criteria'].replace('-', '.'))}（{info['criteria']}）")
    print(f"查位置：{launchCommand()} logic 加 5:1；查註號：{launchCommand()} logic 12461；"
          f"查狀態：{launchCommand()} logic --status X")


def printStatus(conn, code, limit):
    if code == "X":
        rows = conn.execute(
            "SELECT id, claim, limitation, theorem, source, line FROM analysis "
            "WHERE status='X' ORDER BY id LIMIT ?", (limit,)).fetchall() \
            if conn.execute("SELECT 1 FROM sqlite_master WHERE name='analysis'").fetchone() else []
        print(f"X 嚴格衝突（第一階段個案）前 {len(rows)} 項：")
        for noteId, claim, limitText, theorem, source, line in rows:
            ref = conn.execute("SELECT ref FROM note WHERE id=?", (noteId,)).fetchone()
            width = _termWidth()
            for text, hang in [(f"〔{ref[0] if ref else noteId}　ID {noteId}〕{claim}", 2),
                               (f"  限制　{limitText}", 8)]:
                print("\n".join(wrapHanging(text, width, hang)))
            if theorem:
                name = theorem.rsplit(".", 1)[-1] if width < 72 else theorem
                print("\n".join(wrapHanging(f"  定理　{name}", width, 8)))
                print("\n".join(wrapHanging(
                    f"        {_theoremLoc(source, line, width)}", width, 8)))
        return
    name = statusNames[code]
    total = conn.execute(
        "SELECT COUNT(*) FROM proposition WHERE result=?", (name,)).fetchone()[0]
    rows = conn.execute(
        "SELECT p.pid, n.ref, p.claim, p.theorem FROM proposition p "
        "JOIN note n ON n.id=p.id WHERE p.result=? ORDER BY p.id, p.ordinal LIMIT ?",
        (name, limit)).fetchall()
    print(f"{code} {name}：共 {total:,} 項，列出前 {len(rows)} 項（--limit 可調整）")
    for pid, ref, claim, theorem in rows:
        print(f"〔{pid}　{ref}〕{claim}" + (f"　定理 {theorem}" if theorem else ""))


def parseRef(targets):
    text = " ".join(targets).strip()
    m = re.fullmatch(r"(.+?)\s*(\d+)\s*[:：]\s*(\d+)", text)
    if not m:
        return None
    book = resolveAnyBookName(m.group(1))
    if not book:
        return None
    return book, int(m.group(2)), int(m.group(3))


def runLogic(args):
    explicit = getattr(args, "logicDb", None) or getattr(args, "db", None)
    path = resolveLogicDb(explicit)
    if not path:
        sys.stderr.write(
            "找不到邏輯庫。請以 --db 指定路徑，或先安裝："
            f"{launchCommand()} data install --from-file bible-logic-v5.db\n")
        sys.exit(1)
    if not isLogicDb(path):
        sys.stderr.write(f"{path}: 不是邏輯庫（缺 note／proposition／theorem 等資料表）\n")
        sys.exit(1)
    with closing(connectLogic(path)) as conn:
        if args.status:
            printStatus(conn, args.status, args.limit)
            return
        targets = args.target or []
        if not targets:
            printOverview(conn, path)
            return
        ref = parseRef(targets)
        if ref:
            book, chapter, verse = ref
            found = refLogicText(conn, book, chapter, verse, _termWidth())
            if not found:
                sys.stderr.write(
                    f"查無 {zhBookNames[book - 1]} {chapter}:{verse} 的註解紀錄\n")
                sys.exit(1)
            print(found[1])
            return
        found = False
        for target in targets:
            if re.fullmatch(r"\d+\.\d+", target):
                row = conn.execute(
                    f"SELECT {propCols} FROM proposition WHERE pid=?", (target,)).fetchone()
                if row:
                    note = conn.execute(
                        "SELECT ref FROM note WHERE id=?",
                        (int(target.split('.')[0]),)).fetchone()
                    print(f"\n{note[0] if note else ''}　命題 {target}")
                    printProposition(conn, row)
                    found = True
                else:
                    print(f"查無命題 {target}")
            elif target.isdigit():
                found = printNote(conn, int(target)) or found
            else:
                sys.stderr.write(f"無法辨識的查詢目標：{target}"
                                 "（可用經文位置如「加 5:1」、註號 ID 或命題號如 12461.1）\n")
                sys.exit(2)
        if not found:
            sys.exit(1)
