# Interview-Ready by 31 Jan

**Open the tracker:** https://rajryadav4.github.io/interview-roadmap/
**Download the PDF:** [Interview-Ready by 31 Jan.pdf](https://rajryadav4.github.io/interview-roadmap/Interview-Ready%20by%2031%20Jan.pdf)

A day-by-day plan to be ready for SWE, AI/ML and Forward Deployed Engineer interviews, from 29 Dec 2026 to 31 Jan 2027.

- **29 Dec – 13 Jan, 6 h a day.** Each day has one focus: DSA, SWE & system design, AI/ML, or FDE · SQL · behavioral. Non-DSA days start with a 1 h DSA warm-up that only re-solves earlier problems. 31 Dec is a 2 h light day.
- **14 – 31 Jan, 2.5 h a day.** 1 h DSA plus 1.5 h of one subject. Sundays 17, 24 and 31 Jan are 3 h mock interviews.
- 34 days, 326 items to tick, 104 YouTube videos and playlists.

## Sync across browsers

The tracker always saves in the browser you use. To see the same progress everywhere, click **Sync across browsers** at the top of the site and follow the steps. In short: create a fine-grained GitHub token that can only read and write the contents of the private repo `interview-roadmap-data`, then paste it once in each browser. Progress is stored in `progress.json` in that private repo. When two browsers change the same day, the newer change wins.

## Files

| Path | What it is |
|---|---|
| `docs/index.html` | The tracker site (served by GitHub Pages) |
| `docs/Interview-Ready by 31 Jan.pdf` | Printable plan with real checkboxes |
| `build/plan_data.py` | The plan itself: every day, block, item and link |
| `build/gen_pdf.py` | Makes the PDF (reportlab) |
| `build/template.html`, `build/build_site.py` | Make the site |
| `build/build_all.sh` | Rebuilds everything |

## Changing the plan

Edit `build/plan_data.py`, then run:

```bash
pip install reportlab
./build/build_all.sh
```

Keep the order of items within a day stable, because saved ticks are keyed by block and item position.
