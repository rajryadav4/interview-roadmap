# Interview-ready by 15 Feb

**Open the tracker:** https://rajryadav4.github.io/interview-roadmap/
**Download the PDF:** [Interview-Ready by 15 Feb.pdf](https://rajryadav4.github.io/interview-roadmap/Interview-Ready%20by%2015%20Feb.pdf)

A day-by-day plan for software engineering, AI / ML and forward deployed engineer interviews, from 2 Jan to 6 Feb 2027, then a week of AI projects and two spare days, so everything is done by 15 Feb.

- **2 – 13 Jan, 6 h a day:** one subject a day. DSA days follow the NeetCode roadmap: watch the videos that teach the idea, then solve that topic's problems.
- **14 – 19 Jan, about 3 h a day:** building with LLMs, backtracking and system design, two days each.
- **20 Jan – 5 Feb, 3 h a day:** half DSA, half one other subject.
- **23 Jan, 30 Jan and 6 Feb:** mock interviews.
- **7 – 13 Feb, 3 h a day:** AI projects. A RAG app with scores, an agent with its own MCP server, and scores for [Weatherproof](https://github.com/rajryadav4/weatherproof).
- **14 and 15 Feb:** spare, to finish anything you missed.

## What's in the tracker

| View | What it does |
|---|---|
| Day | Today's videos, problems and exercises, each with its links, plus a 20-minute timer, key ideas and your notes |
| Map | Topics as a network. Each dot is a video or problem, and lines light up when a topic is finished |
| Videos | 214 teaching videos and 150 solution videos, by topic, in study order |
| Notes | Your notes, plus key ideas, common mistakes, interview lines and tips for all 85 topics |

## Where the order comes from

| Subject | Follows |
|---|---|
| DSA | [NeetCode roadmap](https://neetcode.io/roadmap), all 150 problems |
| Software engineering | [roadmap.sh](https://roadmap.sh/computer-science), [System Design Primer](https://github.com/donnemartin/system-design-primer), [awesome-low-level-design](https://github.com/ashishps1/awesome-low-level-design), [Hello Interview](https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction) |
| AI / ML | [roadmap.sh](https://roadmap.sh/ai-engineer), [LLM Course](https://github.com/mlabonne/llm-course), [Machine Learning Interviews](https://github.com/alirezadir/Machine-Learning-Interviews), [AI Engineering Field Guide](https://github.com/alexeygrigorev/ai-engineering-field-guide) |
| FDE | No standard roadmap exists, so it's based on working FDEs' talks and interview write-ups |
| AI projects | [CodeWithHarry's AI engineer roadmap for 2027](https://www.youtube.com/watch?v=qi95XCEGgrA), on the parts the other subjects don't cover |

Videos were picked on views, likes and community recommendations, and checked as live on 29 Dec 2026.

## Sync across browsers

Progress is always saved in the browser you use. To see it everywhere, select **Sync** and follow the steps. In short: create a fine-grained GitHub token that can only read and write the private repo `interview-roadmap-data`, then paste it once in each browser. Ticks merge one by one, and for notes the newer one wins.

## Changing the plan

Everything is in `build/content/`: `dsa.py`, `dsa_videos.py`, `swe.py`, `ai.py`, `fde.py`, `ship.py` (AI projects) and `tips.py`. Then run:

```bash
pip install reportlab
./build/build_all.sh
```

To move the whole plan, change `START` and `END` in `build/plan_data.py`. Ticks are saved by item and notes by day key, so both stay with their topic. Renaming an exercise or a topic's `id` resets its tick.
