"""恢復本註解邏輯庫查詢：概況、經文位置、註號與判讀狀態。"""

import glob
import os
import re
import sqlite3
import sys
from contextlib import closing

from . import Version
from ..books import resolveAnyBookName, zhBookNames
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


def propositionLines(conn, row):
    pid, claim, voice, scope, given, extra, rule, result, theorem, confidence, limit = row
    code = resultCodes.get(result, "?")
    lines = [f"〔{pid}　{code} {result}　{voice}　把握度{confidence}〕{claim}",
             f"  範圍　{scope}", f"  給定　{given}"]
    if extra and extra != "-":
        lines.append(f"  另需　{extra}")
    lines.append(f"  推論　{rule}")
    lines.append(f"  限制　{limit}")
    deps = [r[0] for r in conn.execute(
        "SELECT src FROM dependency WHERE dst=? ORDER BY src", (pid,))]
    if deps:
        lines.append(f"  依據　{'、'.join(deps)}")
    if theorem:
        t = conn.execute(
            "SELECT source, line FROM theorem WHERE name=?", (theorem,)).fetchone()
        loc = f"　logic/{t[0]}:{t[1]}" if t else ""
        lines.append(f"  定理　{theorem}{loc}")
    return lines


def printProposition(conn, row):
    for line in propositionLines(conn, row):
        print(line)


propCols = ("pid, claim, voice, scope, explicit, implicit, rule, result, "
            "theorem, confidence, limitation")


def noteLines(conn, noteId):
    row = conn.execute("SELECT ref FROM note WHERE id=?", (noteId,)).fetchone()
    if not row:
        return None
    lines = [f"{row[0]}　ID {noteId}"]
    rows = conn.execute(
        f"SELECT {propCols} FROM proposition WHERE id=? ORDER BY ordinal",
        (noteId,)).fetchall()
    if not rows:
        lines.append("  （無命題紀錄）")
    for r in rows:
        lines.extend(propositionLines(conn, r))
    return lines


def printNote(conn, noteId):
    lines = noteLines(conn, noteId)
    if lines is None:
        print(f"查無原註 ID {noteId}")
        return False
    print()
    for line in lines:
        print(line)
    return True


def refLogicText(conn, book, chapter, verse):
    ids = [r[0] for r in conn.execute(
        "SELECT id FROM note WHERE book=? AND chapter=? AND verse=? ORDER BY seq",
        (book, chapter, verse))]
    if not ids:
        return None
    blocks = []
    for noteId in ids:
        lines = noteLines(conn, noteId)
        if lines:
            blocks.append("\n".join(lines))
    title = f"邏輯檢視 {zhBookNames[book - 1]} {chapter}:{verse}（{len(ids)} 則註，b/Esc 返回）"
    return title, "\n\n".join(blocks)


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
            print(f"〔{ref[0] if ref else noteId}　ID {noteId}〕{claim}")
            print(f"  限制　{limitText}")
            if theorem:
                print(f"  定理　{theorem}　logic/{source}:{line}")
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
            found = refLogicText(conn, book, chapter, verse)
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
