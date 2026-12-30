#!/bin/sh
# Rebuild plan.json, the site and the PDF. The PDF needs reportlab: pip install reportlab
set -e
cd "$(dirname "$0")"
python3 plan_data.py plan.json
python3 build_site.py plan.json ../docs/index.html
"${PYTHON:-python3}" gen_pdf.py plan.json "../docs/Interview-Ready by 31 Jan.pdf"
