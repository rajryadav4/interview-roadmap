#!/bin/sh
# Rebuild plan.json, the PDF and the site. Needs reportlab: pip install reportlab
set -e
cd "$(dirname "$0")"
python3 plan_data.py plan.json
python3 gen_pdf.py plan.json "../docs/Interview-Ready by 31 Jan.pdf"
python3 build_site.py plan.json template.html ../docs/index.html
