"""Turns a finished English page into its Arabic or Chinese version.

The wording lives in translations.py. Each piece of text on a page is looked up
there by its English wording. Anything without a translation stays in English
and build.py lists it, so a page never breaks or loses information.
"""
import html as htmllib
import re

TOKEN = re.compile(r"<!--.*?-->|<(script|style|svg|title)\b[^>]*>.*?</\1>|<[^>]+>", re.S)
INLINE = {"strong", "em", "br", "a"}
ATTRS = re.compile(r'\b(aria-label|alt|title|placeholder|data-suffix)="([^"]*)"')
META = re.compile(r'(<meta (?:name="description"|property="og:title"|property="og:description") content=")([^"]*)(">)')
HAS_WORDS = re.compile(r"[A-Za-z]{2,}")

ARROW_RIGHT = "M5 12h14M13 5l7 7-7 7"
ARROW_LEFT = "M19 12H5M11 5l-7 7 7 7"


def norm(s):
    """One spelling for the same text: real characters, single spaces."""
    s = s.replace("&lt;", "\0l").replace("&gt;", "\0g")
    s = htmllib.unescape(s).replace("\u2019", "'").replace("\u00a0", " ")
    return re.sub(r"[ \t\r\n]+", " ", s).replace("\0l", "&lt;").replace("\0g", "&gt;").strip()


class Translator:
    def __init__(self, lang, table, patterns, constants, rtl=False):
        self.lang, self.table, self.patterns, self.rtl = lang, table, patterns, rtl
        # longest first, so "(02) 8103 1111" style values never clash
        self.constants = sorted(constants.items(), key=lambda kv: -len(kv[1]))
        self.missing = []
        ltr = [re.escape(v) for k, v in sorted(constants.items()) if k.startswith("ADDR")]
        # Phone numbers and street addresses must keep left-to-right order in Arabic
        both = [", ".join(ltr)] if len(ltr) > 1 else []  # the full address stays in one piece
        self.ltr = re.compile("|".join(both + ltr + [r"(?:\(\d{2}\)|\b\d{2,4})(?: \d{2,4})+"]))

    def lookup(self, text):
        key = norm(text)
        for name, value in self.constants:
            key = key.replace(value, "{" + name + "}")
        if not HAS_WORDS.search(re.sub(r"\{\w+\}|</?\d+>", "", key)):
            out = key
        elif key in self.table:
            out = self.table[key]
        else:
            for rx, repl in self.patterns:
                if re.fullmatch(rx, key):
                    out = re.sub(rx, repl, key)
                    break
            else:
                if key not in self.missing:
                    self.missing.append(key)
                return None
        for name, value in self.constants:
            out = out.replace("{" + name + "}", value)
        return out

    def isolate(self, text, attr=False):
        def fix(m):
            s = m.group(0)
            if not attr and not re.search("[A-Za-z]", s):
                s = s.replace(" ", "\u00a0")  # never split a phone number over two lines
            if not self.rtl:
                return s
            return ("\u2066%s\u2069" if attr else '<bdi dir="ltr">%s</bdi>') % s
        return self.ltr.sub(fix, text)

    def attr(self, value):
        lead = " " if value.startswith(" ") else ""
        out = self.lookup(value)
        if out is None:
            return value
        return (lead if self.rtl else "") + self.isolate(out.replace("&", "&amp;").replace('"', "&quot;"), attr=True)

    def text(self, s):
        return self.isolate(re.sub(r"&(?!\w+;)", "&amp;", s))

    def run(self, parts):
        """parts: list of (is_tag, string) holding text and inline tags only."""
        words = [i for i, (t, s) in enumerate(parts) if not t and s.strip()]
        if not words:
            return "".join(s for _, s in parts)
        # drop tags at either end that wrap the whole run or belong outside it
        lo, hi = 0, len(parts)
        pair, stack = {}, []
        for i, (t, s) in enumerate(parts):
            if not t or s.startswith("<br"):
                continue
            if s.startswith("</"):
                if stack:
                    j = stack.pop()
                    pair[i], pair[j] = j, i
            else:
                stack.append(i)
        changed = True
        while changed:
            changed = False
            while lo < words[0] and not parts[lo][0]:
                lo += 1; changed = True
            while hi - 1 > words[-1] and not parts[hi - 1][0]:
                hi -= 1; changed = True
            if lo < words[0] and (pair.get(lo) is None or pair[lo] >= hi or pair[lo] == hi - 1):
                if pair.get(lo) == hi - 1:
                    hi -= 1
                lo += 1; changed = True
            elif hi - 1 > words[-1] and (pair.get(hi - 1) is None or pair[hi - 1] < lo):
                hi -= 1; changed = True
        ids, key, n = {}, "", 0
        for i in range(lo, hi):
            t, s = parts[i]
            if not t:
                key += s
            elif s.startswith("<br"):
                key += "<br>"
            elif s.startswith("</"):
                key += "</%d>" % ids[pair[i]]
            else:
                n += 1
                ids[i] = n
                key += "<%d>" % n
        out = self.lookup(key)
        before = "".join(s for _, s in parts[:lo])
        after = "".join(s for _, s in parts[hi:])
        if out is None:
            return "".join(s for _, s in parts)
        first, last = parts[lo][1], parts[hi - 1][1]
        lead = re.match(r"\s*", first).group(0) if not parts[lo][0] else ""
        tail = re.search(r"\s*$", last).group(0) if not parts[hi - 1][0] else ""
        out = self.text(out)
        for i, num in ids.items():
            if "<%d>" % num not in out or "</%d>" % num not in out:
                raise SystemExit("%s: tag <%d> lost in the translation of: %s" % (self.lang, num, key))
            out = out.replace("<%d>" % num, parts[i][1]).replace("</%d>" % num, parts[pair[i]][1])
        return before + lead + out + tail + after

    def page(self, src):
        src = META.sub(lambda m: m.group(1) + self.attr(m.group(2)) + m.group(3), src)
        out, run, pos, block_a = [], [], 0, []

        def flush():
            if run:
                out.append(self.run(run))
                run.clear()

        def tag(s):
            return ATTRS.sub(lambda m: '%s="%s"' % (m.group(1), self.attr(m.group(2))), s)

        for m in TOKEN.finditer(src):
            if m.start() > pos:
                run.append((False, src[pos:m.start()]))
            pos = m.end()
            s = m.group(0)
            name = re.match(r"</?\s*([a-zA-Z0-9]+)", s)
            name = name.group(1).lower() if name else ""
            inline = name in INLINE
            if name == "a":  # links with a class are buttons/cards, not part of a sentence
                if s.startswith("</"):
                    inline = not block_a.pop()
                else:
                    block_a.append("class=" in s)
                    inline = not block_a[-1]
            if name == "title":
                flush()
                out.append("<title>%s</title>" % self.attr(s[7:-8]))
            elif inline:
                run.append((True, tag(s)))
            else:
                flush()
                if name == "svg" and self.rtl:
                    s = s.replace(ARROW_RIGHT, ARROW_LEFT)
                out.append(tag(s) if name not in ("script", "style", "svg") else s)
        run.append((False, src[pos:]))
        flush()
        return "".join(out)
