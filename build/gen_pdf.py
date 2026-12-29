"""Renders plan.json into a tickable PDF (one page per day, clickable links)."""
import json
import sys
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (Flowable, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

INK = colors.HexColor("#1a1a1a")
MUTED = colors.HexColor("#666666")
RULE = colors.HexColor("#d9d9d9")
LINK = colors.HexColor("#1a55c4")

S = {
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=22, leading=27, textColor=INK, spaceAfter=4),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=INK, spaceAfter=2),
    "sub": ParagraphStyle("sub", fontName="Helvetica", fontSize=9.5, leading=13, textColor=MUTED),
    "blk": ParagraphStyle("blk", fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=INK),
    "item": ParagraphStyle("item", fontName="Helvetica", fontSize=9.5, leading=12.5, textColor=INK),
    "link": ParagraphStyle("link", fontName="Helvetica", fontSize=8.5, leading=11.5, textColor=LINK, leftIndent=8),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14, textColor=INK, alignment=TA_LEFT),
    "small": ParagraphStyle("small", fontName="Helvetica", fontSize=8.5, leading=11, textColor=MUTED),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=8.5, leading=10.5, textColor=INK),
}

class Check(Flowable):
    """A real PDF checkbox (AcroForm) next to a paragraph."""
    _n = 0

    def __init__(self, text, style, width, box=8.5):
        super().__init__()
        Check._n += 1
        self.name = f"cb{Check._n}"
        self.box = box
        self.para = Paragraph(text, style)
        self.width = width
        self.gap = box + 6

    def wrap(self, aw, ah):
        _, h = self.para.wrap(self.width - self.gap, ah)
        self.height = max(h, self.box + 2)
        return self.width, self.height

    def draw(self):
        c = self.canv
        y = self.height - self.box - 1.5
        c.acroForm.checkbox(name=self.name, x=0, y=y, size=self.box, buttonStyle="check", borderColor=MUTED,
                            fillColor=colors.white, textColor=INK, borderWidth=0.8, forceBorder=True, relative=True)
        self.para.drawOn(c, self.gap, 0)

class Box(Flowable):
    """A bare PDF checkbox for table cells."""

    def __init__(self, size=8):
        super().__init__()
        Check._n += 1
        self.name = f"cb{Check._n}"
        self.size = size

    def wrap(self, aw, ah):
        return self.size, self.size + 1

    def draw(self):
        self.canv.acroForm.checkbox(name=self.name, x=0, y=0, size=self.size, buttonStyle="check", borderColor=MUTED,
                                    fillColor=colors.white, textColor=INK, borderWidth=0.8, forceBorder=True,
                                    relative=True)

def hm(minutes):
    h, m = divmod(minutes, 60)
    return f"{h} h {m:02d} m" if m else f"{h} h"

def link_para(l):
    return Paragraph(f'› <a href="{escape(l["url"])}" color="#1a55c4"><u>{escape(l["title"])}</u></a>', S["link"])

def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 10 * mm, "Interview-Ready by 31 Jan · DSA · SWE · AI/ML · FDE")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page))
    canvas.restoreState()

def cover(plan, W):
    f = [Paragraph("Interview-Ready by 31 Jan", S["h1"]),
         Paragraph("Daily roadmap for SWE, AI/ML and Forward Deployed Engineer interviews · 29 Dec 2026 → 31 Jan 2027", S["sub"]),
         Spacer(1, 10)]
    items = sum(len(b["items"]) for d in plan["days"] for b in d["blocks"])
    hours = sum(d["minutes"] for d in plan["days"]) / 60
    f.append(Paragraph(f"<b>{len(plan['days'])} days · {items} checkboxes · {hours:.0f} hours of study.</b> "
                       "Tick each box as you finish it; the boxes are real form fields, so they stay ticked when you "
                       "save the file in Preview, Acrobat or Chrome. Every <font color='#1a55c4'><u>blue line</u></font> "
                       "opens a YouTube video or playlist that was checked as live on 28 Dec 2026.", S["body"]))
    f.append(Spacer(1, 12))
    f.append(Paragraph("How the days are built", S["h2"]))
    f.append(Paragraph("Every day has <b>one focus</b>, so you go deep on a single subject instead of switching between four. "
                       "On non-DSA days the first hour is a DSA warm-up that only re-solves earlier problems, so you never go "
                       "more than a day without coding.", S["body"]))
    f.append(Spacer(1, 6))
    rows = [["", "29 Dec – 13 Jan (Phase 1 · Learn)", "14 – 31 Jan (Phase 2 · Finish + mocks)"],
            ["DSA day", "6 h · three new patterns (5 DSA days: arrays → graphs)", "Every day: 1 h DSA · DP, greedy, intervals, bits, then redo weak spots"],
            ["SWE & system design day", "1 h DSA warm-up + 5 h · OOP & patterns, OS & networks, databases & SD blocks, design problems", "+ 1.5 h · two classic design problems"],
            ["AI / ML day", "1 h DSA warm-up + 5 h · classic ML, deep learning & LLM training, RAG, agents & evals", "+ 1.5 h · ML / AI system design"],
            ["FDE · SQL · behavioral day", "1 h DSA warm-up + 5 h · SQL & data modelling; the FDE interview rounds", "+ 1.5 h · Amazon LPs, integrations, client sim, deep dive"],
            ["Hours", "6 h a day · 31 Dec is a 2 h light day", "2.5 h a day · Sundays 17, 24, 31 Jan are 3 h mock loops"]]
    t = Table([[Paragraph(c, S["cell"]) for c in r] for r in rows], colWidths=[34 * mm, (W - 34 * mm) / 2, (W - 34 * mm) / 2])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, RULE), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f4f4f4")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    f += [t, Spacer(1, 12), Paragraph("Rules that make this work", S["h2"])]
    for r in ["Solve each problem yourself first (25 min max), then watch the linked video.",
              "Re-code one problem a day from memory before you go to bed.",
              "Keep a mistakes log: problem, why you got stuck, the trick. Review it every Sunday.",
              "Say system-design and decomposition answers out loud, with a timer.",
              "If you fall behind, drop a video, never a problem or a mock."]:
        f.append(Paragraph("• " + r, S["body"]))
    f.append(PageBreak())
    f.append(Paragraph(f"All {len(plan['days'])} days at a glance", S["h2"]))
    f.append(Spacer(1, 4))
    rows = [["", "Date", "Focus", "Topics", "Hours"]]
    for d in plan["days"]:
        main = [b["title"] for b in d["blocks"] if not b["title"].startswith("DSA warm-up")]
        rows.append([Box(), Paragraph(d["label"], S["cell"]),
                     Paragraph("<b>" + escape(d["focus_name"]) + "</b><br/>" + escape(d["theme"]), S["cell"]),
                     Paragraph(escape(" · ".join(main)), S["cell"]), Paragraph(hm(d["minutes"]), S["cell"])])
    t = Table(rows, colWidths=[6 * mm, 23 * mm, 50 * mm, W - 6 * mm - 23 * mm - 50 * mm - 17 * mm, 17 * mm], repeatRows=1)
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f4f4f4")),
                           ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, 0), 8.5),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]))
    f += [t, PageBreak()]
    return f

def day_page(plan, d, W):
    f = [Paragraph(f"Day {d['day']} · {d['label']}", S["h1"]),
         Paragraph(f"<b>{escape(d['focus_name'])}</b> · {escape(d['theme'])}", S["body"]),
         Paragraph(f"{d['phase']} · {hm(d['minutes'])} today", S["sub"]), Spacer(1, 8)]
    for b in d["blocks"]:
        track = plan["tracks"][b["track"]]
        head = Table([[Paragraph(f"{escape(track).upper()} · {escape(b['title'])}", S["blk"]),
                       Paragraph(hm(b["minutes"]), S["small"])]], colWidths=[W - 22 * mm, 22 * mm])
        head.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 0.8, INK), ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                                  ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                  ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        part = [head]
        for it in b["items"]:
            part += [Check(escape(it), S["item"], W), Spacer(1, 2.5)]
        if b["links"]:
            part.append(Spacer(1, 1))
            part += [link_para(l) for l in b["links"]]
        part.append(Spacer(1, 9))
        f.append(KeepTogether(part))
    f.append(Spacer(1, 4))
    f.append(Paragraph("Notes · what I learned · what to redo", S["blk"]))
    lines = Table([[""] for _ in range(5)], colWidths=[W], rowHeights=[16] * 5)
    lines.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE)]))
    f += [lines, Spacer(1, 8), Check("<b>Day complete</b>", S["item"], W), PageBreak()]
    return f

def resources(plan, W):
    f = [Paragraph("Resource index", S["h1"]),
         Paragraph("Every video and playlist used in this plan, grouped by area. All links checked live on 28 Dec 2026.", S["sub"]),
         Spacer(1, 8)]
    for g in plan["resources"]:
        f.append(Paragraph(escape(g["name"]), S["h2"]))
        f += [link_para(l) for l in g["links"]]
        f.append(Spacer(1, 8))
    return f

def main(src, out):
    plan = json.load(open(src, encoding="utf-8"))
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                            bottomMargin=16 * mm, title="Interview-Ready by 31 Jan", author="Raj Ranjit Yadav")
    W = A4[0] - 36 * mm
    story = cover(plan, W)
    for d in plan["days"]:
        story += day_page(plan, d, W)
    story += resources(plan, W)
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print("checkboxes:", Check._n)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
