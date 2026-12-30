"""Puts the plan, styles and script into one page: build_site.py plan.json out.html"""
import json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
def text(name):
    with open(os.path.join(here, name), encoding="utf-8") as f:
        return f.read()

plan = json.loads(open(sys.argv[1], encoding="utf-8").read())
blob = json.dumps(plan, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
page = (text("template.html").replace("__CSS__", text("style.css")).replace("__JS__", text("app.js")).replace("__PLAN__", blob))
with open(sys.argv[2], "w", encoding="utf-8") as f:
    f.write(page)
print(f"{len(page) // 1024} KB page, {len(blob) // 1024} KB of it plan data")
