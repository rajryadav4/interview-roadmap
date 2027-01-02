"""Renders plan.json as a tickable PDF: gen_pdf.py plan.json out.pdf (needs reportlab)."""
import json
import os
import sys
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import CondPageBreak, Flowable, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

INK, MUTED, RULE, LINK = (colors.HexColor(c) for c in ("#1a1a1a", "#666666", "#d9d9d9", "#1a55c4"))
TRACK = {"dsa": "#0d7f83", "swe": "#a83549", "ai": "#3c5fa3", "fde": "#8f6f16", "ship": "#6a35c9"}
NAME = {"dsa": "DSA", "swe": "Software engineering", "ai": "AI / ML", "fde": "FDE, SQL and behavioral", "ship": "AI projects"}
MAP = {"dsa": 108, "swe": 96, "ai": 86, "fde": 66, "ship": 74}  # map heights in mm: two on the first page, three on the second
SITE = "https://rajryadav4.github.io/interview-roadmap/"
W = A4[0] - 36 * mm - 12  # frames have 6 pt of padding each side

REG, BOLD = "Helvetica", "Helvetica-Bold"
FONTS = "/System/Library/Fonts/Supplemental/"
if os.path.exists(FONTS + "Arial.ttf"):  # covers symbols such as √ and ⁿ, which Helvetica lacks
    pdfmetrics.registerFont(TTFont("Body", FONTS + "Arial.ttf"))
    pdfmetrics.registerFont(TTFont("Body-Bold", FONTS + "Arial Bold.ttf"))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body", boldItalic="Body-Bold")
    REG, BOLD = "Body", "Body-Bold"

def style(name, size, lead, color=INK, font=None, **kw):
    return ParagraphStyle(name, fontName=font or REG, fontSize=size, leading=lead, textColor=color, **kw)

S = {"h1": style("h1", 21, 26, font=BOLD, spaceAfter=4), "h2": style("h2", 14, 18, font=BOLD, spaceBefore=4, spaceAfter=3), "sub": style("sub", 9.5, 13, MUTED),
     "blk": style("blk", 10.5, 14, font=BOLD), "item": style("item", 9.5, 12.6), "body": style("body", 10, 14.2), "small": style("small", 8.7, 11.8),
     "right": style("right", 8.7, 13, MUTED, alignment=2), "cell": style("cell", 8.6, 10.8), "step": style("step", 10, 14.2, leftIndent=14, bulletIndent=0),
     "li": style("li", 8.7, 11.8, leftIndent=9, bulletIndent=0)}

def fix(s):
    if REG == "Helvetica":
        for a, b in {"ⁿ": "^n", "√": "sqrt ", "→": "->"}.items(): s = s.replace(a, b)
    return escape(s)

def a(url, text):
    return f'<a href="{escape(url, {chr(34): "&quot;"})}" color="#1a55c4"><u>{fix(text)}</u></a>'

class Check(Flowable):
    """A real PDF checkbox next to a paragraph."""
    n = 0

    def __init__(self, text, st="item", width=W, box=8.5):
        super().__init__()
        Check.n += 1
        self.name, self.box, self.w, self.para = f"cb{Check.n}", box, width, Paragraph(text, S[st])

    def wrap(self, aw, ah):
        _, h = self.para.wrap(self.w - self.box - 6, ah)
        self.height = max(h, self.box + 2)
        return self.w, self.height

    def draw(self):
        self.canv.acroForm.checkbox(name=self.name, x=0, y=self.height - self.box - 1.6, size=self.box, buttonStyle="check", borderColor=MUTED,
                                    fillColor=colors.white, textColor=INK, borderWidth=0.8, forceBorder=True, relative=True)
        self.para.drawOn(self.canv, self.box + 6, 0)

class Box(Flowable):
    """A bare checkbox for table cells."""
    def __init__(self, size=8.5):
        super().__init__()
        Check.n += 1
        self.name, self.width, self.height = f"cb{Check.n}", size, size

    def draw(self):
        self.canv.acroForm.checkbox(name=self.name, x=0, y=0, size=self.width, buttonStyle="check", borderColor=MUTED, fillColor=colors.white,
                                    textColor=INK, borderWidth=0.8, forceBorder=True, relative=True)

class Notes(Flowable):
    """A box to type or write in. It takes the space left on the page, and is left out if there's too little."""
    n = 0

    def wrap(self, aw, ah):
        self.width, self.height = aw, min(ah - 4, 260) if ah > 60 else 0
        return aw, self.height

    def draw(self):
        if not self.height: return
        Notes.n += 1
        c = self.canv; c.setFont(BOLD, 11); c.setFillColor(INK); c.drawString(0, self.height - 12, "My notes")
        c.acroForm.textfield(name=f"notes{Notes.n}", x=0, y=0, width=self.width, height=self.height - 19, fontName="Helvetica", fontSize=10, borderColor=RULE,
                             fillColor=colors.white, textColor=INK, borderWidth=0.8, forceBorder=True, relative=True, fieldFlags="multiline", maxlen=4000)

class Mark(Flowable):
    """An invisible bookmark, so contents entries can jump here."""
    def __init__(self, key, title, level=0):
        super().__init__()
        self.key, self.title, self.level, self.width, self.height = key, title, level, 0, 0

    def draw(self):
        self.canv.bookmarkHorizontal(self.key, 0, 30)
        self.canv.addOutlineEntry(self.title, self.key, self.level, self.level == 0)

class Net(Flowable):
    """One subject's topics as a network, left to right, with the day each one starts."""
    def __init__(self, plan, track, height):
        super().__init__()
        self.plan, self.track, self.width, self.height = plan, track, W, height

    def draw(self):
        c, T, ids = self.canv, self.plan["topics"], self.plan["order"][self.track]
        cs, rs = [T[i]["pos"][0] for i in ids], [T[i]["pos"][1] for i in ids]
        px, top, bottom = 13 * mm, 5 * mm, 13 * mm
        pos = {i: (px + T[i]["pos"][0] / max(cs) * (W - 2 * px), self.height - top - (T[i]["pos"][1] - min(rs)) / (max(rs) - min(rs)) * (self.height - top - bottom)) for i in ids}
        c.setStrokeColor(colors.HexColor("#b9b9b9")); c.setLineWidth(0.8)
        for i in ids:
            for n in (n for n in T[i]["needs"] if n in pos):  # a topic can also need one from another map
                (x1, y1), (x2, y2) = pos[n], pos[i]; d = (x2 - x1) * .42
                c.bezier(x1, y1, x1 + d, y1, x2 - d, y2, x2, y2)
        col = colors.HexColor(TRACK[self.track])
        for i in ids:
            x, y = pos[i]; first = self.plan["days"][T[i]["days"][0]]["label"].split(" ", 1)[1]
            c.setFillColor(colors.white); c.setStrokeColor(colors.white); c.circle(x, y, 7, fill=1)
            c.setFillColor(col); c.setStrokeColor(col); c.circle(x, y, 4.2, fill=1)
            lines = T[i]["label"] + [first]
            for j, t in enumerate(lines):
                f = BOLD if j < len(lines) - 1 else REG; yy = y - 13.5 - j * 8.6; w = pdfmetrics.stringWidth(t, f, 7.2)
                c.setFillColor(colors.white); c.rect(x - w / 2 - 1, yy - 1.8, w + 2, 8.4, stroke=0, fill=1)
                c.setFillColor(INK if f == BOLD else MUTED); c.setFont(f, 7.2); c.drawCentredString(x, yy, t)

def hm(m):
    h, r = divmod(m, 60)
    return f"{h} h {r} m" if h and r else f"{h} h" if h else f"{r} m"

def item_text(i):
    vids = [l for l in i["links"] if l["k"] == "watch"]
    rest = [a(l["u"], {"lc": "LeetCode", "nc": "NeetCode (free)", "sol": "Solution video"}.get(l["k"], l["n"])) for l in i["links"] if l["k"] != "watch"]
    out = fix(i["t"]) + (f' <font color="#666666">({i["tag"].lower()})</font>' if i.get("tag") else "")
    parts = []
    for j, v in enumerate(vids):
        parts.append((f"or {v['c']}, " if j else f"{fix(v['c'])}: ") + a(v["u"], v["n"]) + (f" ({v['d']}" + (f", {v['l']}" if v.get("l") else "") + ")" if v.get("d") else ""))
    parts += rest
    if not parts: return out
    return out + ("<br/>" if vids or i["k"] == "do" else "&nbsp;&nbsp; ") + f'<font size="8.7" color="#444444">{" · ".join(parts)}</font>'

def on_page(c, doc):
    c.saveState(); c.setFont(REG, 8); c.setFillColor(MUTED)
    c.drawString(18 * mm, 10 * mm, "Interview-ready by 15 Feb"); c.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page)); c.restoreState()

def front(p):
    f = [Mark("top", "Start here"), Paragraph("Interview-ready by 15 Feb", S["h1"]),
         Paragraph("2 January to 15 February 2027. DSA, software engineering, AI / ML, and forward deployed engineer roles.", S["sub"]), Spacer(1, 10)]
    vids = len({l["u"] for i in p["items"].values() for l in i["links"] if l["k"] == "watch"})
    f.append(Paragraph(f"<b>{len(p['days'])} days, {sum(d['minutes'] for d in p['days']) // 60} hours, {vids} teaching videos, and all 150 NeetCode problems.</b> "
                       f"Every blue line is a link. The boxes are real form fields, so ticks stay when you save the file. The {a(SITE, 'online tracker')} has the same plan, with an interactive map.", S["body"]))
    f += [Spacer(1, 10), Paragraph("How the days work", S["h2"])]
    for t in ["<b>2 – 13 Jan, 6 hours a day.</b> One subject a day. DSA days follow the NeetCode map. On the other days, the first hour goes back over DSA you've already done.",
              "<b>14 – 19 Jan, about 3 hours a day.</b> Building with LLMs, backtracking and system design, two days each.",
              "<b>20 Jan – 5 Feb, 3 hours a day.</b> Half DSA, half one other subject.", "<b>23 Jan, 30 Jan and 6 Feb are mock interviews.</b>",
              "<b>7 – 13 Feb, 3 hours a day.</b> AI projects. You build a RAG app and an agent, and add scores to Weatherproof.",
              "<b>14 and 15 Feb are spare.</b> Use them to finish anything you missed."]:
        f.append(Paragraph(t, S["step"], bulletText="•"))
    f += [Spacer(1, 10), Paragraph("How to work through the problems", S["h2"])]
    for n, t in enumerate(p["method"], 1): f.append(Paragraph(fix(t), S["step"], bulletText=f"{n}."))
    f += [Spacer(1, 10), Paragraph("Where the order comes from", S["h2"])]
    src = {k: v for k, v in p["source"].items()}
    import re
    md = lambda s: re.sub(r"\[(.+?)\]\((https:[^)]+)\)", lambda m: a(m[2], m[1]), s)
    f.append(Paragraph("<b>DSA:</b> the order follows the " + a("https://neetcode.io/roadmap", "NeetCode roadmap") + ".", S["body"]))
    for k in src:
        f.append(Paragraph(f"<b>{NAME[k]}:</b> " + md(src[k][0].lower() + src[k][1:]), S["body"]))
    f.append(PageBreak())
    f += [Mark("maps", "Topic maps"), Paragraph("Topic maps", S["h1"]), Paragraph("Read them left to right. Each topic leads to the ones it's joined to, with the day you start it. AI projects also build on the AI / ML map.", S["sub"]), Spacer(1, 10)]
    for k in p["order"]:
        f.append(KeepTogether([Paragraph(NAME[k], S["h2"]), Net(p, k, MAP[k] * mm), Spacer(1, 6)]))
    f.append(PageBreak())
    f += [Mark("glance", "Every day at a glance"), Paragraph("Every day at a glance", S["h1"]), Paragraph("Select a day to jump to it.", S["sub"]), Spacer(1, 6)]
    rows = [["", "Day", "What you'll do", "Subject", "Hours"]]
    for d in p["days"]:
        kind = "DSA + " + p["tracks"][d["focus"]] if len(d["dots"]) > 1 else p["short"][d["focus"]]
        rows.append([Box(), Paragraph(d["label"], S["cell"]), Paragraph(f'<a href="#{d["date"]}" color="#1a55c4"><u>{fix(d["theme"])}</u></a>', S["cell"]),
                     Paragraph(kind, S["cell"]), Paragraph(hm(d["minutes"]), S["cell"])])
    t = Table(rows, colWidths=[8 * mm, 24 * mm, W - 85 * mm, 35 * mm, 18 * mm], repeatRows=1)
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE), ("FONTNAME", (0, 0), (-1, 0), BOLD), ("FONTSIZE", (0, 0), (-1, 0), 8.6), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 1.9), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.9), ("LEFTPADDING", (0, 0), (0, -1), 0)]))
    return f + [t, PageBreak()]

def day(p, d):
    kind = f"DSA, then {p['tracks'][d['focus']]}" if len(d["dots"]) > 1 else p["focus"][d["focus"]]
    title = Table([[Paragraph(fix(d["theme"]), S["h1"]), Check("Day done", "right", 62)]], colWidths=[W - 66, 66])
    title.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    f = [Mark(d["date"], f"{d['label']}: {d['theme']}"), title, Paragraph(f"{d['long']}. {kind}, {hm(d['minutes'])}.", S["sub"]), Spacer(1, 8)]
    for b in d["blocks"]:
        name = fix(b["title"]) + (f' <font color="#666666" name="{REG}" size="9">{fix(b["sub"])}</font>' if b["sub"] else "")
        head = Table([[Paragraph(name, S["blk"]), Paragraph("Optional" if b.get("opt") else hm(b["minutes"]), S["right"])]], colWidths=[W - 26 * mm, 26 * mm])
        head.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.6, INK), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        rows = [Check(item_text(p["items"][i])) for i in b["items"]]
        f.append(KeepTogether([head, Spacer(1, 4), rows[0], Spacer(1, 4)]))
        for r in rows[1:]: f += [r, Spacer(1, 4)]
        f.append(Spacer(1, 7))
    if d["topics"]:
        f += [CondPageBreak(40 * mm), Paragraph("Key ideas", S["h2"])]
        for t in (p["topics"][t] for t in d["topics"]):
            if t["days"][0] != p["days"].index(d) and len(t["days"]) > 1:
                f += [Paragraph(f'<b>{fix(t["name"])}</b>: see <a href="#{p["days"][t["days"][0]]["date"]}" color="#1a55c4"><u>{p["days"][t["days"][0]]["label"]}</u></a>.', S["small"]), Spacer(1, 5)]; continue
            f.append(KeepTogether([Paragraph(f'<b>{fix(t["name"])}.</b> {fix(t["what"])}', S["small"]), Paragraph(f'<b>{"Spot it" if t["track"] == "dsa" else "Comes up as"}:</b> {fix(t["spot"])}', S["small"])]
                     + [Paragraph(fix(x), S["li"], bulletText="•") for x in t["remember"]] + [Paragraph("<b>Watch out:</b> " + fix(" ".join(t["watch"])), S["small"]) if t["watch"] else Spacer(1, 0), Spacer(1, 6)]))
    return f + [Notes(), PageBreak()]

if __name__ == "__main__":
    plan = json.load(open(sys.argv[1], encoding="utf-8"))
    S["small"].leftIndent, S["small"].bulletIndent = 0, 0
    doc = SimpleDocTemplate(sys.argv[2], pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=17 * mm, title="Interview-ready by 15 Feb", author="Raj Ranjit Yadav")
    story = front(plan)
    for d in plan["days"]: story += day(plan, d)
    doc.build(story[:-1], onFirstPage=on_page, onLaterPages=on_page)
    print("checkboxes:", Check.n)
