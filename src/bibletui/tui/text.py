"""字元寬度、換行與顯示行資料結構。"""

import re
import unicodedata


def cwidth(ch):
    return 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1


def textWidth(text):
    return sum(cwidth(ch) for ch in text)


def wrapHanging(text, width, hangIndent=None):
    width = max(8, width)
    if not text:
        return [""]
    if hangIndent is None:
        m = re.match(r"^( *)([^　\s]{1,4}　)(.*)$", text)
        if m and m.group(1):
            prefix = m.group(1) + m.group(2)
            body = m.group(3)
            hangIndent = textWidth(prefix)
        elif text.startswith("〔"):
            prefix, body, hangIndent = "", text, 2
        else:
            indent = len(text) - len(text.lstrip(" "))
            prefix, body, hangIndent = text[:indent], text[indent:], indent
    else:
        indent = len(text) - len(text.lstrip(" "))
        prefix, body = text[:indent], text[indent:]
        if textWidth(prefix) < hangIndent and "　" in body:
            head, sep, rest = body.partition("　")
            if textWidth(prefix + head + sep) == hangIndent:
                prefix, body = prefix + head + sep, rest
    hangIndent = min(hangIndent, max(0, width - 8))
    chunks = ["".join(c for c, _ in wl)
              for wl in plainWrap(body, max(1, width - hangIndent))]
    return [prefix + chunks[0]] + [" " * hangIndent + c for c in chunks[1:]]


def fitWidth(text, width):
    out = []
    used = 0
    for ch in text:
        cw = cwidth(ch)
        if used + cw > width:
            break
        out.append(ch)
        used += cw
    return "".join(out) + " " * (width - used)


def _isWordChar(ch):
    return ch.isascii() and (ch.isalnum() or ch in ("'", "-"))


def wrapMarked(chars, width):
    lines = []
    cur = []
    curw = 0
    pending = []
    pendw = 0

    def flushPending():
        nonlocal cur, curw, pending, pendw
        if not pending:
            return
        if curw + pendw <= width:
            cur.extend(pending)
            curw += pendw
        elif pendw <= width:
            lines.append(cur)
            cur = list(pending)
            curw = pendw
        else:
            for pc, pflag in pending:
                pw = cwidth(pc)
                if curw + pw > width:
                    lines.append(cur)
                    cur = []
                    curw = 0
                cur.append((pc, pflag))
                curw += pw
        pending = []
        pendw = 0

    for ch, flag in chars:
        if ch == "\n":
            flushPending()
            lines.append(cur)
            cur = []
            curw = 0
            continue
        if _isWordChar(ch):
            pending.append((ch, flag))
            pendw += cwidth(ch)
            continue
        flushPending()
        w = cwidth(ch)
        if curw + w > width:
            lines.append(cur)
            cur = []
            curw = 0
        cur.append((ch, flag))
        curw += w
    flushPending()
    lines.append(cur)
    return lines


def plainWrap(text, width):
    return wrapMarked([(c, 0) for c in text], width)


class Line:
    __slots__ = ("segments", "section", "clickable")

    def __init__(self, segments, section=None, clickable=False):
        self.segments = segments
        self.section = section
        self.clickable = clickable

    @property
    def verse(self):
        return self.section


class SegLine:
    __slots__ = ("segments", "verse")

    def __init__(self, segments, verse=None):
        self.segments = segments
        self.verse = verse
