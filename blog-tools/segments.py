"""Split a Chinese post page into translatable text segments (shared by the extractor and the English builder)."""
import re
from bs4 import BeautifulSoup, NavigableString, Comment

INLINE = {"strong", "b", "em", "i", "a", "br"}

def load(path):
    return BeautifulSoup(open(path, encoding="utf-8").read(), "html.parser")

def runs(body):
    """Runs of adjacent inline nodes; each run holding Chinese text is one segment."""
    out = []
    def walk(el):
        cur = []
        def flush():
            nonlocal cur
            if any(re.search(r"[\u4e00-\u9fff]", n if isinstance(n, NavigableString) else n.get_text()) for n in cur):
                out.append(cur)
            cur = []
        for c in list(el.children):
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                cur.append(c)
            elif c.name == "br" or "gone" in (c.get("class") or []):
                flush()
            elif c.name in INLINE and not c.find(["img", "p", "figure", "br", "div"]):
                cur.append(c)
            else:
                flush(); walk(c)
        flush()
    walk(body)
    return out

def text_of(run):
    t = "".join(n if isinstance(n, NavigableString) else n.get_text() for n in run)
    return re.sub(r"\s+", " ", t).strip()
