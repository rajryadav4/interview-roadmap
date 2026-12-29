import json, sys
plan = json.load(open(sys.argv[1], encoding="utf-8"))
blob = json.dumps(plan, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
html = open(sys.argv[2], encoding="utf-8").read().replace("__PLAN__", blob)
open(sys.argv[3], "w", encoding="utf-8").write(html)
print(len(html), "bytes")
