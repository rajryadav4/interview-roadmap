"""Small helpers for links. Views and lengths were checked on 29 Dec 2026."""

def mins(length):
    """'35:23' or '1:06:49' or a number of minutes, as '35 min' or '1 h 7 m'."""
    if isinstance(length, str):
        parts = [int(x) for x in length.split(":")]
        sec = sum(x * 60 ** i for i, x in enumerate(reversed(parts)))
        length = max(1, round(sec / 60))
    h, m = divmod(length, 60)
    return f"{h} h {m} m" if h and m else f"{h} h" if h else f"{m} min"

def V(vid, title, channel, length=None, views=None, start=None, lang=None):
    """A YouTube video to watch. `start` jumps to a chapter, in seconds."""
    d = dict(k="watch", u=f"https://www.youtube.com/watch?v={vid}" + (f"&t={start}s" if start else ""), n=title, c=channel)
    if length: d["d"] = mins(length)
    if views: d["v"] = views
    if lang: d["l"] = lang
    return d

def LC(slug, name):
    return dict(k="lc", u=f"https://leetcode.com/problems/{slug}/", n=name)

def READ(url, title):
    return dict(k="read", u=url, n=title)
