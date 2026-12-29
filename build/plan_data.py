"""Builds plan.json: the day-by-day interview roadmap (29 Dec 2026 to 31 Jan 2027), one focus per day."""
import datetime as dt
import json
import os
import sys

def yt(vid):
    return "https://www.youtube.com/watch?v=" + vid

def pl(lid):
    return "https://www.youtube.com/playlist?list=" + lid

L = {
    "nc_roadmap": ("NeetCode: The best coding interview roadmap", yt("jgQjes7MgTM")),
    "nc_blind75": ("NeetCode: Blind-75 solutions (playlist)", pl("PLot-Xpze53ldVwtstag2TL4HQhAnC8ATf")),
    "tuf_arrays": ("take U forward: Arrays, basics to advanced (playlist)", pl("PLgUwDviBIf0rENwdL0nEH0uGom9no0nyB")),
    "tuf_tpsw": ("take U forward: Two pointer & sliding window (playlist)", pl("PLgUwDviBIf0q7vrFA_HEWcqRqMpCXzYAL")),
    "av_sw": ("Aditya Verma: Sliding window (playlist)", pl("PL_z_8CaSLPWeM8BDJmIYDaoQ5zuwyxnfj")),
    "av_stack": ("Aditya Verma: Stack / monotonic stack (playlist)", pl("PL_z_8CaSLPWdeOezg68SKkeLN4-T_jNHd")),
    "tuf_bs": ("take U forward: Binary search, beginner to advanced (playlist)", pl("PLgUwDviBIf0pMFMWuuvDNMAkoQFi-h0ZF")),
    "tuf_ll": ("take U forward: Linked list (playlist)", pl("PLgUwDviBIf0rAuz8tVcM0AymmhTRsfaLU")),
    "nc_trees": ("NeetCode: Trees (playlist)", pl("PLot-Xpze53ldg4pN6PfzoJY7KsKcxF1jg")),
    "tuf_trees": ("take U forward: Binary trees & BST (playlist)", pl("PLgUwDviBIf0q8Hkd7bK2Bpryj2xVJk8Vk")),
    "tuf_trie": ("take U forward: Trie series (playlist)", pl("PLgUwDviBIf0pcIDCZnxhv0LkHf5KzG9zp")),
    "av_heap": ("Aditya Verma: Heap (playlist)", pl("PL_z_8CaSLPWdtY9W22VjnPxG30CXNZpI9")),
    "nc_bt": ("NeetCode: Backtracking (playlist)", pl("PLot-Xpze53lf5C3HSjCnyFghlW0G1HHXo")),
    "av_rec": ("Aditya Verma: Recursion (playlist)", pl("PL_z_8CaSLPWeT1ffjiImo0sYTcnLzo-wY")),
    "tuf_graph": ("take U forward: Graph series (playlist)", pl("PLgUwDviBIf0oE3gA41TKO2H5bHpPd7fzn")),
    "alvin_graph": ("freeCodeCamp (Alvin): Graph algorithms for interviews", yt("tWVWeAqZ0WU")),
    "wf_graph": ("WilliamFiset: Graph theory (playlist)", pl("PLDV1Zeh2NRsDGO4--qE8yH72HFL1Km93P")),
    "wf_uf": ("WilliamFiset: Union-Find introduction", yt("ibjEGG7ylHk")),
    "wf_topo": ("WilliamFiset: Topological sort", yt("eL-KzMXSXXI")),
    "wf_dijkstra": ("WilliamFiset: Dijkstra's shortest path", yt("pSqmAO-m7Lk")),
    "av_dp": ("Aditya Verma: Dynamic programming (playlist)", pl("PL_z_8CaSLPWekqhdCPmFohncHwz8TY2Go")),
    "tuf_dp": ("take U forward: DP, recursion to tabulation (playlist)", pl("PLgUwDviBIf0qUlt5H_kiKYaNSqJ81PMMY")),
    "nc_dp": ("NeetCode: Dynamic programming (playlist)", pl("PLot-Xpze53lcvx_tjrr_m2lgD2NsRHlNO")),
    "tuf_greedy": ("take U forward: Greedy (playlist)", pl("PLgUwDviBIf0rF1w2Koyh78zafB0cz7tea")),
    "nc_merge_iv": ("NeetCode: Merge Intervals (LC 56)", yt("44H3cEC2fFM")),
    "nc_insert_iv": ("NeetCode: Insert Interval (LC 57)", yt("A8NUOmlwOlM")),
    "nc_nonoverlap": ("NeetCode: Non-overlapping Intervals (LC 435)", yt("nONCGxWoUfM")),
    "tuf_bit": ("take U forward: Bit manipulation (playlist)", pl("PLgUwDviBIf0rnqh8QsJaHyIX7KUiaPUv7")),
    "bari_algo": ("Abdul Bari: Algorithms (playlist, theory backup)", pl("PLDN4rrl48XKpZkf03iYFl-O29szjTrs_O")),

    "okhravi": ("Christopher Okhravi: Design patterns (playlist)", pl("PLrhzvIcii6GNjpARdnO4ueTUAVR9eMBpc")),
    "lld_cc": ("Concept && Coding: Low-level design (playlist)", pl("PL6W8uoQQ2c61X_9e6Net0WdYZidm7zooW")),
    "bbg_proc": ("ByteByteGo: Process vs thread", yt("4rLW7zg21gI")),
    "cs162": ("Berkeley CS162 operating systems (playlist)", pl("PL6CdojO56mZ3SeRfpzMBMObSnTziA0gfE")),
    "bbg_url": ("ByteByteGo: What happens when you type a URL", yt("AlkDbnbv7dk")),
    "kurose": ("Jim Kurose: Computer networking, ch. 1 intro", yt("74sEFYBBRAY")),
    "hi_api": ("Hello Interview: API design in system design interviews", yt("DQ57zYedMdQ")),
    "hn_acid": ("Hussein Nasser: ACID transactions explained", yt("pomxJOFVcQs")),
    "hi_index": ("Hello Interview: DB indexing (B-tree, geospatial, inverted)", yt("BHCSL_ZifI0")),
    "cmu_db": ("CMU 15-445 Intro to Database Systems (playlist)", pl("PLSE8ODhjZXjYDBpQnSymaectKjxCy6BYq")),
    "farley_tdd": ("Dave Farley: The 3 types of unit test in TDD", yt("W40mpZP9xQQ")),
    "hi_framework": ("Hello Interview: The delivery framework", yt("FkLAEAcQXcc")),
    "bbg_framework": ("ByteByteGo: System design interview step by step", yt("i7twT3x5yv8")),
    "hi_cache": ("Hello Interview: Caching", yt("1NngTUYPdpI")),
    "hi_redis": ("Hello Interview: Redis deep dive", yt("fmT5nlEkl3U")),
    "hi_shard": ("Hello Interview: Sharding", yt("L521gizea4s")),
    "gs_chash": ("Gaurav Sen: Consistent hashing", yt("zaRkONvyGr8")),
    "hi_mq": ("Hello Interview: Message queues", yt("1ISRd0bS714")),
    "hi_kafka": ("Hello Interview: Kafka deep dive", yt("DU8o-OTeoCc")),
    "hi_ratelimit": ("Hello Interview: Distributed rate limiter", yt("MIJFyUPG4Z4")),
    "hi_walk": ("Hello Interview: System design walkthroughs (playlist)", pl("PL5q3E8eRUieWtYLmRU3z94-vGRcwKr9tM")),
    "hi_deep": ("Hello Interview: Deep dives (playlist)", pl("PL5q3E8eRUieUHnsz0rh0W6AzwdVJBwEK6")),
    "gs_sd": ("Gaurav Sen: System design (playlist)", pl("PLMCXHnjXnTnvo6alSjVkgxV-VH6EPyvoX")),
    "jnl_sd": ("Jordan has no life: Systems design 2.0 (playlist)", pl("PLjTveVh7FakLdTmm42TMxbN8PvVn5g4KJ")),
    "jnl_q": ("Jordan has no life: Systems design questions 3.0 (playlist)", pl("PLjTveVh7FakLGZ36GbWAk_DMf_0xBZpGv")),
    "kleppmann": ("Martin Kleppmann: Distributed systems (playlist)", pl("PLeKd45zvjcDFUEv_ohr_HdUFe97RItdiB")),
    "mit6824": ("MIT 6.824 Distributed systems (playlist)", pl("PLrw6a1wE39_tb2fErI4-WkMbsvGQk9_UB")),
    "aced_amazon": ("Aced (Exponent): Amazon leadership principles", yt("6p1m2nCE7jE")),
    "hi_behav": ("Hello Interview: Behavioral questions broken down", yt("CAda15Tawlg")),
    "ale_story": ("A Life Engineered: How to tell a good story", yt("hU6BVxtGd5g")),

    "statquest": ("StatQuest: Machine learning (playlist)", pl("PLblh5JKOoLUICTaGLRoHQDuF_7q2GfuJF")),
    "cs229": ("Stanford CS229, Andrew Ng (playlist)", pl("PLoROMvodv4rMiGQp3WXShtMGgzqpfVfbU")),
    "3b1b_nn": ("3Blue1Brown: Neural networks (playlist)", pl("PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi")),
    "3b1b_bp": ("3Blue1Brown: Backpropagation, intuitively", yt("Ilg3gGewQ5U")),
    "k_z2h": ("Karpathy: Neural Networks, Zero to Hero (playlist)", pl("PLAqhIrjkxbuWI23v9cThsA9GvCAUhRvKZ")),
    "k_micrograd": ("Karpathy: Building micrograd (backprop)", yt("VMj-3S1tku0")),
    "3b1b_tf": ("3Blue1Brown: Transformers (ch. 5)", yt("wjZofJX0v4M")),
    "3b1b_attn": ("3Blue1Brown: Attention in transformers (ch. 6)", yt("eMlx5fFNoYc")),
    "k_gpt": ("Karpathy: Let's build GPT from scratch", yt("kCc8FmEb1nY")),
    "k_tok": ("Karpathy: Let's build the GPT tokenizer", yt("zduSFxRajkE")),
    "k_gpt2": ("Karpathy: Let's reproduce GPT-2 (124M)", yt("l8pRSuU81PU")),
    "k_intro": ("Karpathy: Intro to large language models", yt("zjkBMFhNj_g")),
    "k_deep": ("Karpathy: Deep dive into LLMs like ChatGPT", yt("7xTGNNLPyMI")),
    "cs336": ("Stanford CS336 Language modeling from scratch (playlist)", pl("PLoROMvodv4rOY23Y0BoGoBGgQ1zmU_MT_")),
    "cs229_llm": ("Stanford CS229: Building LLMs (lecture)", yt("9vM4p9NN0Ts")),
    "raschka": ("Sebastian Raschka: Building LLMs from the ground up", yt("quh7z1q7-uc")),
    "uj_rlhf": ("Umar Jamil: RLHF explained with code", yt("qGyFrqc34yc")),
    "uj_dpo": ("Umar Jamil: DPO explained", yt("hvGa5Mba4c8")),
    "uj_lora": ("Umar Jamil: LoRA explained + code", yt("PXWYUTMt-AU")),
    "lc_rag": ("LangChain: RAG from scratch (playlist)", pl("PLfaIDFEXuae2LXbO1_PKyVJiQ23ZztA0x")),
    "jl_rag": ("Jason Liu: Systematically improving RAG", yt("e668bTot45w")),
    "jl_anti": ("Jason Liu: RAG antipatterns and fixes", yt("zhrDEeOZvrs")),
    "jerry_rag": ("Jerry Liu: Building production-ready RAG", yt("TRjq7t2Ms5I")),
    "hybrid": ("Dave Ebbelaar: Hybrid search in RAG (BM25 + reranker)", yt("XvKiTfd6Xvo")),
    "barry_agents": ("Anthropic (Barry Zhang): How we build effective agents", yt("D7_ipDqhtwk")),
    "anth_agents": ("Anthropic: Building more effective AI agents", yt("uhJJgc-0iTQ")),
    "mcp_workshop": ("Anthropic (Mahesh Murag): Building agents with MCP workshop", yt("kQmXtrmQ5Zg")),
    "mcp_intro": ("Anthropic: The Model Context Protocol", yt("CQywdSdi5iA")),
    "hamel_lenny": ("Hamel Husain & Shreya Shankar: AI evals (Lenny's Podcast)", yt("BsWxPI9UM4c")),
    "hamel_15": ("Hamel Husain: AI eval concepts in 15 minutes", yt("3rlYBCDK0K4")),
    "llm_year": ("AI Engineer: Lessons from a year building with LLMs", yt("qBHfQT3YtyY")),
    "mlsd_spotify": ("Aced (Exponent): Design a recommendation system (Spotify)", yt("vyZMYlGBSBM")),
    "mlsd_insta": ("Aced (Exponent): Design a ranking model (Instagram)", yt("7_E4wnZGJKo")),
    "hi_recsys": ("Hello Interview: Recommendation system infra basics", yt("GncgOIiMII8")),

    "fde_ycomb": ("Y Combinator: The FDE playbook with Bob McGrew", yt("Zyw-YA0k3xo")),
    "fde_openai": ("Colin Jarvis (OpenAI): Forward deployed engineering", yt("cBD7_R-Cizg")),
    "fde_101": ("Kevin Bai (Anthropic): Forward Deployed Engineering 101", yt("KwhgfwOSToQ")),
    "fde_palantir": ("Palantir: The role of a forward deployed software engineer", yt("5OYy_UtINo4")),
    "fde_decomp": ("Aced: FDE decomposition interview mock (airport delays)", yt("rGBE-noOcIA")),
    "fde_decomp_tips": ("Prepfully: Palantir decomposition interview tips", yt("IslCQszgr4I")),
    "fde_15": ("Anu Sharma: I gave 15 FDE interviews, here's what they ask", yt("VnIDWlOzb6s")),
    "fde_behav": ("Aced: FDE behavioral mock interview (Rippling FDE)", yt("-Y6YmuqGLpY")),
    "fde_sierra": ("Natalie Meurer (Sierra): The dirty secret of FDE", yt("Byv311hdoHE")),
    "sql_ankit": ("Ankit Bansal: Complex SQL questions for interviews (playlist)", pl("PLBTZqjSKn0IeKBQDjLmzisazhqQy4iGkb")),
    "sql_tfq": ("techTFQ: Top 25 SQL interview questions", yt("AK7_m-aThfw")),
}

LINK_GROUPS = [
    ("DSA", ["nc_roadmap", "nc_blind75", "tuf_arrays", "tuf_tpsw", "av_sw", "av_stack", "tuf_bs", "tuf_ll",
             "nc_trees", "tuf_trees", "tuf_trie", "av_heap", "nc_bt", "av_rec", "tuf_graph", "alvin_graph",
             "wf_graph", "wf_uf", "wf_topo", "wf_dijkstra", "av_dp", "tuf_dp", "nc_dp", "tuf_greedy",
             "nc_merge_iv", "nc_insert_iv", "nc_nonoverlap", "tuf_bit", "bari_algo"]),
    ("Software engineering & system design", ["okhravi", "lld_cc", "bbg_proc", "cs162", "bbg_url", "kurose", "hi_api",
             "hn_acid", "hi_index", "cmu_db", "farley_tdd", "hi_framework", "bbg_framework", "hi_cache", "hi_redis",
             "hi_shard", "gs_chash", "hi_mq", "hi_kafka", "hi_ratelimit", "hi_walk", "hi_deep", "gs_sd", "jnl_sd",
             "jnl_q", "kleppmann", "mit6824", "aced_amazon", "hi_behav", "ale_story"]),
    ("AI / ML", ["statquest", "cs229", "3b1b_nn", "3b1b_bp", "k_z2h", "k_micrograd", "3b1b_tf", "3b1b_attn", "k_gpt",
             "k_tok", "k_gpt2", "k_intro", "k_deep", "cs336", "cs229_llm", "raschka", "uj_rlhf", "uj_dpo", "uj_lora",
             "lc_rag", "jl_rag", "jl_anti", "jerry_rag", "hybrid", "barry_agents", "anth_agents", "mcp_workshop",
             "mcp_intro", "hamel_lenny", "hamel_15", "llm_year", "mlsd_spotify", "mlsd_insta", "hi_recsys"]),
    ("FDE, SQL & behavioral", ["fde_ycomb", "fde_openai", "fde_101", "fde_palantir", "fde_decomp", "fde_decomp_tips",
             "fde_15", "fde_behav", "fde_sierra", "sql_ankit", "sql_tfq"]),
]

TRACKS = {"dsa": "DSA", "swe": "SWE & System Design", "ai": "AI / ML", "fde": "FDE · SQL · Behavioral",
          "mock": "Mock interview", "review": "Review"}

def B(track, minutes, title, items, links=()):
    return {"track": track, "minutes": minutes, "title": title, "items": list(items), "links": list(links)}

# Every day has one focus. Phase 1 (29 Dec - 13 Jan): 6 h days. A DSA day is three new patterns.
# Other days are one subject for 5 h plus a 1 h DSA warm-up that only re-solves earlier problems.
# Phase 2 (14 - 31 Jan): 1 h DSA + 1.5 h of one subject; Sundays 17, 24, 31 Jan are mock loops.

def WARM(after):
    return B("dsa", 60, "DSA warm-up (no new pattern)",
             [f"Re-solve 2 problems from {after} without notes", "Add anything you missed to your mistakes log"], ["nc_blind75"])

FOCUS = {"dsa": "DSA day", "swe": "SWE & system design day", "ai": "AI / ML day", "fde": "FDE · SQL · behavioral day",
         "mock": "Mock interview day", "review": "Light day"}

D1 = ("dsa", "Arrays, hashing & two pointers", [
 B("dsa", 120, "Arrays & Hashing I", ["Contains Duplicate", "Valid Anagram", "Two Sum", "Group Anagrams", "Top K Frequent Elements"], ["nc_roadmap", "nc_blind75"]),
 B("dsa", 120, "Arrays & Hashing II + prefix sums", ["Encode and Decode Strings", "Product of Array Except Self", "Valid Sudoku", "Longest Consecutive Sequence", "Subarray Sum Equals K (prefix sum)"], ["tuf_arrays"]),
 B("dsa", 120, "Two Pointers", ["Valid Palindrome", "Two Sum II", "3Sum", "Container With Most Water", "Trapping Rain Water"], ["tuf_tpsw"])])
SWE1 = ("swe", "Coding foundations: OOP, patterns, LLD, testing", [
 WARM("arrays, hashing & two pointers"),
 B("swe", 75, "Big-O + OOP & SOLID", ["Big-O: time/space, amortized analysis", "OOP 4 pillars", "SOLID principles with a Java example each"], ["okhravi"]),
 B("swe", 75, "Creational & behavioral patterns", ["Creational: Singleton, Factory, Builder", "Behavioral: Strategy, Observer, Command, State", "When to use each (one-line answers)"], ["okhravi"]),
 B("swe", 75, "Structural patterns + LLD approach", ["Adapter, Decorator, Facade, Proxy", "LLD approach: requirements, classes, relationships, patterns", "LLD: Parking Lot"], ["okhravi", "lld_cc"]),
 B("swe", 75, "Testing, CI/CD & containers", ["Test pyramid: unit, integration, E2E, regression, smoke", "Mocking, TDD, coverage (JUnit + Mockito)", "Git flow, CI/CD, blue-green/canary; Docker & Kubernetes basics"], ["farley_tdd"])])
AI1 = ("ai", "Classic machine learning", [
 WARM("arrays, hashing & two pointers"),
 B("ai", 75, "ML basics", ["Supervised vs unsupervised, train/val/test, cross-validation", "Bias-variance, over/underfitting", "Linear & logistic regression, gradient descent, L1/L2"], ["statquest", "cs229"]),
 B("ai", 75, "Trees, ensembles & classic models", ["Decision trees, random forest, gradient boosting (XGBoost)", "kNN, SVM, Naive Bayes in one paragraph each", "k-means clustering, PCA"], ["statquest"]),
 B("ai", 75, "Metrics & features", ["Precision, recall, F1, ROC-AUC vs PR-AUC, confusion matrix", "Imbalanced data: resampling, class weights, thresholds", "Feature engineering, leakage, scaling"], ["statquest"]),
 B("ai", 75, "Neural networks & backprop", ["Perceptron, activations, loss functions", "Backprop by hand (3B1B)", "Build micrograd (Karpathy)"], ["3b1b_nn", "3b1b_bp", "k_micrograd"])])
D2 = ("dsa", "Sliding window, stack, binary search", [
 B("dsa", 120, "Sliding Window", ["Best Time to Buy and Sell Stock", "Longest Substring Without Repeating Characters", "Longest Repeating Character Replacement", "Permutation in String", "Minimum Window Substring", "Sliding Window Maximum"], ["tuf_tpsw", "av_sw"]),
 B("dsa", 120, "Stack & monotonic stack", ["Valid Parentheses", "Min Stack", "Evaluate Reverse Polish Notation", "Generate Parentheses", "Daily Temperatures", "Car Fleet", "Largest Rectangle in Histogram"], ["av_stack"]),
 B("dsa", 120, "Binary Search", ["Binary Search", "Search a 2D Matrix", "Koko Eating Bananas (search on answer)", "Find Minimum in Rotated Sorted Array", "Search in Rotated Sorted Array", "Time Based Key-Value Store"], ["tuf_bs"])])
FDE1 = ("fde", "SQL & data modelling", [
 WARM("sliding window, stack & binary search"),
 B("fde", 75, "SQL I: joins & aggregation", ["INNER/LEFT/RIGHT/FULL/SELF joins", "GROUP BY, HAVING, COUNT DISTINCT", "Solve 4 problems"], ["sql_tfq", "sql_ankit"]),
 B("fde", 75, "SQL II: window functions", ["ROW_NUMBER, RANK, DENSE_RANK", "LAG/LEAD, running totals, moving averages", "Solve 4 problems"], ["sql_ankit"]),
 B("fde", 75, "SQL III: CTEs, subqueries, performance", ["CTEs & recursive CTEs", "Correlated subqueries", "Indexes & reading a query plan", "Solve 3 problems"], ["sql_ankit"]),
 B("fde", 75, "Data modelling & pipelines", ["Model a schema for a customer's messy data", "Ingest mixed JSON/CSV/XML; dedupe & sync two record systems", "Batch vs streaming; data quality checks"], [])])
SWE2 = ("swe", "How computers talk: OS, concurrency, networks, APIs", [
 WARM("sliding window, stack & binary search"),
 B("swe", 75, "Operating systems", ["Process vs thread, context switching, scheduling", "Virtual memory, paging, page faults, TLB", "CPU caches & locality; stack vs heap"], ["bbg_proc", "cs162"]),
 B("swe", 75, "Concurrency", ["Race conditions, mutex, semaphores", "Deadlock: 4 conditions + prevention", "Producer-consumer; Java synchronized, ExecutorService, ConcurrentHashMap"], ["cs162"]),
 B("swe", 75, "Networking", ["OSI vs TCP/IP; TCP vs UDP; 3-way handshake", "HTTP/1.1 vs 2 vs 3, HTTPS & TLS", "DNS + 'what happens when you type a URL'"], ["bbg_url", "kurose"]),
 B("swe", 75, "APIs", ["REST vs gRPC vs GraphQL vs WebSockets/SSE", "Status codes, idempotency, pagination, versioning", "Auth on APIs: API keys, OAuth2, JWT"], ["hi_api"])])
AI2 = ("ai", "Deep learning, transformers & how LLMs are trained", [
 WARM("sliding window, stack & binary search"),
 B("ai", 60, "Training deep nets", ["SGD, momentum, Adam; learning-rate schedules", "BatchNorm/LayerNorm, dropout, init, vanishing gradients", "CNN & RNN/LSTM basics; word embeddings"], ["k_z2h"]),
 B("ai", 60, "Transformers & attention", ["Embeddings + positional encoding", "Self-attention, Q/K/V, multi-head", "Encoder vs decoder; why transformers beat RNNs"], ["3b1b_tf", "3b1b_attn"]),
 B("ai", 120, "Build GPT", ["Watch 'Let's build GPT' and code along", "Explain causal masking + training loop", "Write a 1-page transformer cheat sheet"], ["k_gpt"]),
 B("ai", 60, "LLM pipeline: pretrain → SFT → RLHF", ["Tokenization (BPE)", "Pretraining, scaling laws", "SFT, RLHF, DPO, RL for reasoning"], ["k_deep", "k_tok", "uj_rlhf", "uj_dpo", "k_gpt2", "raschka", "cs336"])])
D3 = ("dsa", "Linked lists & trees", [
 B("dsa", 120, "Linked List", ["Reverse Linked List", "Merge Two Sorted Lists", "Linked List Cycle", "Reorder List", "Remove Nth Node From End", "LRU Cache", "Merge K Sorted Lists"], ["tuf_ll"]),
 B("dsa", 120, "Trees I", ["Invert Binary Tree", "Max Depth", "Diameter of Binary Tree", "Balanced Binary Tree", "Same Tree", "Subtree of Another Tree", "LCA of a BST"], ["nc_trees", "tuf_trees"]),
 B("dsa", 120, "Trees II", ["Level Order Traversal", "Right Side View", "Count Good Nodes", "Validate BST", "Kth Smallest in BST", "Construct Tree from Preorder & Inorder"], ["nc_trees"])])
SWE3 = ("swe", "Databases & system design building blocks", [
 WARM("linked lists & trees"),
 B("swe", 75, "Databases", ["B-tree indexes, composite indexes", "ACID, isolation levels & anomalies, MVCC", "Normalization; NoSQL types; SQL vs NoSQL"], ["hn_acid", "hi_index", "cmu_db"]),
 B("swe", 75, "System design fundamentals", ["Delivery framework: requirements → estimates → API → data → design → deep dive", "Scalability, latency vs throughput, back-of-envelope math", "CAP, consistency & availability patterns"], ["hi_framework", "bbg_framework"]),
 B("swe", 75, "Load balancing, CDN & caching", ["L4 vs L7 load balancers, reverse proxy, CDN push vs pull", "Cache-aside, write-through, write-behind; eviction; invalidation", "Redis use cases"], ["hi_cache", "hi_redis"]),
 B("swe", 75, "Scaling data", ["Replication: leader-follower, multi-leader", "Sharding strategies & hot keys", "Consistent hashing"], ["hi_shard", "gs_chash"])])
AI3 = ("ai", "Using LLMs: inference, fine-tuning, prompting, RAG", [
 WARM("linked lists & trees"),
 B("ai", 75, "Inference & fine-tuning", ["Decoding: temperature, top-k, top-p", "KV cache, quantization, batching, latency vs cost", "LoRA/QLoRA; fine-tune vs RAG vs prompting"], ["uj_lora", "cs229_llm"]),
 B("ai", 75, "Prompting + embeddings", ["System prompts, few-shot, CoT, structured outputs (JSON schema)", "Embeddings, cosine similarity", "Vector DBs & ANN (HNSW): pgvector, Pinecone, Chroma"], ["k_intro"]),
 B("ai", 75, "RAG I", ["Chunking strategies", "Semantic vs hybrid (BM25) search", "Reranking"], ["lc_rag", "jerry_rag", "hybrid"]),
 B("ai", 75, "RAG II + RAG evals", ["Query rewriting, citations, agentic RAG", "Retrieval metrics: recall@k, MRR; faithfulness", "Common RAG antipatterns"], ["jl_rag", "jl_anti"])])
D4 = ("dsa", "Tries, heaps & backtracking", [
 B("dsa", 120, "Trees III + Tries", ["Binary Tree Max Path Sum", "Serialize & Deserialize Binary Tree", "Implement Trie", "Design Add & Search Words", "Word Search II"], ["tuf_trie"]),
 B("dsa", 120, "Heap / priority queue", ["Kth Largest in a Stream", "Last Stone Weight", "K Closest Points", "Kth Largest Element in an Array", "Task Scheduler", "Find Median from Data Stream"], ["av_heap"]),
 B("dsa", 120, "Backtracking", ["Subsets & Subsets II", "Combination Sum & II", "Permutations", "Word Search", "Palindrome Partitioning", "N-Queens"], ["nc_bt", "av_rec"])])
FDE2 = ("fde", "The FDE interview rounds", [
 WARM("tries, heaps & backtracking"),
 B("fde", 60, "What an FDE does + the interview loop", ["Watch the FDE playbook (Bob McGrew)", "Watch FDE 101 (Kevin Bai)", "Write down the rounds: decomposition, learning, re-engineering, client sim, SQL, project deep dive"], ["fde_ycomb", "fde_101", "fde_15"]),
 B("fde", 90, "Decomposition round I", ["Watch the airport-delays decomposition mock", "Learn the steps: user, goal, data, constraints, MVP, iterate", "Practice: 'improve NYC traffic' out loud, 20 min"], ["fde_decomp", "fde_decomp_tips"]),
 B("fde", 60, "Decomposition round II", ["Practice: 'help a hospital cut ER wait times', 25 min", "Practice: 'let teams query a shared dataset without seeing raw data'", "Write down what you'd build first and why"], ["fde_decomp_tips"]),
 B("fde", 90, "Re-engineering round", ["Take an unfamiliar repo, read it top to bottom", "Find & fix a bug by tracing output backward", "Explain the fix in 2 minutes"], [])])
SWE4 = ("swe", "Distributed systems & first design problems", [
 WARM("tries, heaps & backtracking"),
 B("swe", 75, "Async & microservices", ["Message queues, pub/sub, Kafka partitions & consumer groups", "Microservices, API gateway, service discovery", "Rate limiting algorithms; circuit breakers"], ["hi_mq", "hi_kafka", "hi_ratelimit"]),
 B("swe", 75, "SD problems I", ["Design a URL shortener", "Design a distributed rate limiter", "Write each on one page"], ["hi_walk", "hi_ratelimit"]),
 B("swe", 75, "SD problems II", ["Design a news feed (fan-out on write vs read)", "Design a chat app (WhatsApp)", "Security: authN vs authZ, OAuth2, JWT, OWASP top 10"], ["hi_walk"]),
 B("swe", 75, "SD problems III", ["Design Ticketmaster (seat locking, high traffic)", "Design YouTube (upload, transcoding, CDN)", "Review all SD notes so far"], ["hi_walk"])])
AI4 = ("ai", "Agents, MCP, evals & MLOps", [
 WARM("tries, heaps & backtracking"),
 B("ai", 75, "Agents", ["Tool calling & the agent loop", "Workflows: chains, routing, parallel, orchestrator-worker, evaluator-optimizer", "When NOT to build an agent"], ["barry_agents", "anth_agents"]),
 B("ai", 75, "MCP, multi-agent & guardrails", ["MCP: hosts, clients, servers, tools/resources/prompts", "Subagents & handoffs; human-in-the-loop", "Prompt injection, tool poisoning, guardrails"], ["mcp_intro", "mcp_workshop"]),
 B("ai", 75, "Evals & LLMOps", ["Eval datasets, error analysis, LLM-as-judge", "Evals in CI", "Observability, prompt caching, cost/latency, routing & fallbacks"], ["hamel_lenny", "hamel_15", "llm_year"]),
 B("ai", 75, "MLOps", ["Training pipelines & feature stores", "Model serving, batch vs online", "Monitoring, drift, A/B tests"], [])])
D5 = ("dsa", "Graphs", [
 B("dsa", 120, "Graphs I", ["Number of Islands", "Clone Graph", "Max Area of Island", "Pacific Atlantic Water Flow", "Surrounded Regions", "Rotting Oranges"], ["tuf_graph", "alvin_graph"]),
 B("dsa", 120, "Graphs II", ["Course Schedule I & II (topological sort)", "Graph Valid Tree", "Number of Connected Components", "Redundant Connection (union-find)", "Word Ladder"], ["wf_topo", "wf_uf"]),
 B("dsa", 120, "Advanced graphs", ["Network Delay Time (Dijkstra)", "Min Cost to Connect Points (Prim)", "Cheapest Flights Within K Stops", "Swim in Rising Water", "Alien Dictionary"], ["wf_dijkstra", "wf_graph"])])

LIGHT = ("review", "Revise 29–30 Dec, evening off", [
 B("review", 120, "Light revision", ["Re-solve 3 problems from 29 Dec without looking", "Skim your OOP / patterns / testing notes", "Take the evening off"], [])])

P1 = [D1, SWE1, LIGHT, AI1, D2, FDE1, SWE2, AI2, D3, SWE3, AI3, D4, FDE2, SWE4, AI4, D5]

# Phase 2: each day is (DSA 60 min, one subject 90 min)
P2_DSA = [
 B("dsa", 60, "1-D DP I", ["Climbing Stairs", "Min Cost Climbing Stairs", "House Robber I & II", "Longest Palindromic Substring"], ["av_dp", "tuf_dp"]),
 B("dsa", 60, "1-D DP II", ["Palindromic Substrings", "Decode Ways", "Coin Change", "Maximum Product Subarray"], ["nc_dp"]),
 B("dsa", 60, "1-D DP III", ["Word Break", "Longest Increasing Subsequence", "Partition Equal Subset Sum"], ["nc_dp"]),
 B("dsa", 60, "2-D DP I", ["Unique Paths", "Longest Common Subsequence", "Best Time with Cooldown"], ["av_dp"]),
 B("dsa", 60, "2-D DP II", ["Coin Change II", "Target Sum", "Interleaving String"], ["tuf_dp"]),
 B("dsa", 60, "2-D DP III", ["Edit Distance", "Longest Increasing Path in a Matrix", "Distinct Subsequences"], ["tuf_dp"]),
 B("dsa", 60, "Greedy I", ["Maximum Subarray", "Jump Game I & II", "Gas Station"], ["tuf_greedy"]),
 B("dsa", 60, "Greedy II", ["Hand of Straights", "Partition Labels", "Valid Parenthesis String"], ["tuf_greedy"]),
 B("dsa", 60, "Intervals", ["Insert Interval", "Merge Intervals", "Non-overlapping Intervals", "Meeting Rooms II"], ["nc_merge_iv", "nc_insert_iv", "nc_nonoverlap"]),
 B("dsa", 60, "Math & geometry", ["Rotate Image", "Spiral Matrix", "Set Matrix Zeroes", "Pow(x, n)"], []),
 B("dsa", 60, "Bit manipulation", ["Single Number", "Counting Bits", "Reverse Bits", "Missing Number", "Sum of Two Integers"], ["tuf_bit"]),
 B("dsa", 60, "Redo: weakest pattern", ["Re-solve 3 problems you failed before"], ["nc_blind75"]),
 B("dsa", 60, "Redo: second-weakest pattern", ["Re-solve 3 problems you failed before"], ["nc_blind75", "bari_algo"]),
 B("dsa", 60, "Timed set", ["3 random mediums in 60 min"], []),
 B("dsa", 60, "Timed set", ["1 medium + 1 hard in 60 min"], []),
]
P2_TOPIC = [
 ("swe", "Design Uber & Dropbox", B("swe", 90, "Design Uber + Google Drive", ["Uber: geohash / quadtree, matching, location updates", "Drive: chunking, dedup, sync, conflict resolution"], ["hi_walk", "hi_deep"])),
 ("ai", "ML system design: recommendations & ranking", B("ai", 90, "Recommendations & feed ranking", ["Design a recommendation system (candidate gen → ranking)", "Design a feed ranking model: features, labels, offline vs online metrics", "Cold start & feedback loops"], ["mlsd_spotify", "mlsd_insta", "hi_recsys"])),
 ("fde", "Behavioral I: your story + Amazon LPs 1–8", B("fde", 90, "STAR, your story, LPs 1–8", ["STAR(R) method + 90-sec 'Tell me about yourself'", "LPs 1–8: Customer Obsession → Think Big", "Map one STAR story to each"], ["hi_behav", "ale_story", "aced_amazon"])),
 ("swe", "Design a crawler & typeahead", B("swe", 90, "Web crawler + typeahead", ["Design a web crawler", "Design search autocomplete (trie, top-k)"], ["jnl_q", "jnl_sd", "gs_sd"])),
 ("ai", "ML system design: fraud & ads", B("ai", 90, "Fraud detection + ads CTR", ["Design fraud detection", "Design ads CTR prediction"], [])),
 ("fde", "Behavioral II: Amazon LPs 9–16", B("fde", 90, "LPs 9–16 + story polish", ["LPs 9–16: Bias for Action → Success & Scale", "Map one STAR story to each", "Tighten your 8 best stories to 2 minutes each"], ["aced_amazon", "ale_story"])),
 ("swe", "Design notifications & a job scheduler", B("swe", 90, "Notifications + job scheduler", ["Design a notification system", "Design a distributed job scheduler"], ["hi_walk"])),
 ("fde", "Integrations & the learning round", B("fde", 90, "API integrations + learning round", ["Paging through a REST API; OAuth, SAML/SSO, SCIM basics", "Rate limits, retries with backoff, idempotency, webhooks", "Learning round: new library, 45 min, from docs only"], ["hi_api"])),
 ("ai", "AI system design: RAG bot & LLM platform", B("ai", 90, "RAG support bot + LLM gateway", ["Design a RAG support bot at scale: latency, cost, evals, guardrails, ACLs", "LLM gateway: routing, fallbacks, rate limits, caching", "Agent platform: tools, sandboxes, approvals"], ["jerry_rag", "barry_agents"])),
 ("swe", "Distributed systems: KV store, payments, consensus", B("swe", 90, "KV store, payments, consensus", ["Dynamo-style KV store: partitioning, quorum", "Payment system: idempotency, ledger", "Raft / leader election; 2PC vs Saga; exactly-once vs at-least-once"], ["kleppmann", "mit6824"])),
 ("fde", "Client simulation + SQL", B("fde", 90, "Client sim + SQL drill", ["Role-play: deliver bad news on a deadline, recorded", "Role-play: push back on a risky request; explain a trade-off to an exec", "2 hard SQL problems"], ["fde_behav", "sql_ankit"])),
 ("ai", "LLM rapid-fire + cheat sheet", B("ai", 90, "LLM rapid-fire Q&A", ["Answer 25 LLM/RAG/agent questions aloud", "Fix gaps from your notes", "Write the ML/LLM one-pager"], ["k_intro"])),
 ("fde", "Decomposition + project deep dive", B("fde", 90, "Decomposition reps + project deep dive", ["One new decomposition prompt, 25 min, out loud", "Pick 2 projects: decisions, rejected alternatives, what breaks at scale, metrics", "Rehearse both 5-min walkthroughs, timed"], ["fde_decomp_tips"])),
 ("swe", "LLD, observability & AWS", B("swe", 90, "LLD + observability + AWS", ["LLD: LRU cache class design, elevator system", "Logs, metrics, traces; SLI/SLO/SLA", "EC2, S3, Lambda, DynamoDB, SQS, IAM; write the SD one-pager"], ["lld_cc"])),
 ("fde", "Final behavioral & FDE run", B("fde", 90, "FDE behavioral mock + final run", ["Watch the FDE behavioral mock; answer 5 FDE questions out loud", "Final 'why FDE / why us' + 5 questions to ask", "Big Three: about me, best project, conflict"], ["fde_behav", "fde_sierra", "fde_openai", "fde_palantir", "hi_behav"])),
]

MOCKS = {
 dt.date(2027, 1, 17): ("mock", "SWE mock loop", [B("mock", 180, "SWE mock loop", ["2 DSA problems, 45 min, think aloud", "1 system design, 45 min", "Behavioral, 30 min (LPs)", "Write a mistakes log"], ["hi_walk"])]),
 dt.date(2027, 1, 24): ("mock", "AI/ML + FDE mock loop", [B("mock", 180, "AI/ML + FDE mock loop", ["ML system design, 45 min", "LLM/RAG questions, 30 min", "Decomposition round, 45 min", "SQL, 30 min"], ["fde_decomp", "mlsd_spotify"])]),
 dt.date(2027, 1, 31): ("mock", "Final full mock", [B("mock", 180, "Final full mock", ["DSA (2 problems), SD, behavioral back to back", "Review the full mistakes log", "Rest. You're ready."], [])]),
}

START, END, SPLIT = dt.date(2026, 12, 29), dt.date(2027, 1, 31), dt.date(2027, 1, 14)

def build():
    days = []
    p1, p2d, p2t = iter(P1), iter(P2_DSA), iter(P2_TOPIC)
    n = (END - START).days + 1
    for i in range(n):
        d = START + dt.timedelta(days=i)
        if d < SPLIT:
            focus, theme, blocks = next(p1)
            phase = "Phase 1 · Learn"
        elif d in MOCKS:
            focus, theme, blocks = MOCKS[d]
            phase = "Phase 2 · Finish + mocks"
        else:
            focus, theme, top = next(p2t)
            blocks = [next(p2d), top]
            phase = "Phase 2 · Finish + mocks"
        blocks = [dict(b, items=list(b["items"]), links=[{"title": L[k][0], "url": L[k][1]} for k in b["links"]]) for b in blocks]
        days.append({"date": d.isoformat(), "weekday": d.strftime("%a"), "label": d.strftime("%a %d %b"),
                     "day": i + 1, "phase": phase, "focus": focus, "focus_name": FOCUS[focus], "theme": theme,
                     "minutes": sum(b["minutes"] for b in blocks), "blocks": blocks})
    assert next(p1, None) is None and next(p2d, None) is None and next(p2t, None) is None
    groups = [{"name": g, "links": [{"title": L[k][0], "url": L[k][1]} for k in keys]} for g, keys in LINK_GROUPS]
    used = {k for _, ks in LINK_GROUPS for k in ks}
    assert used == set(L), set(L) ^ used
    inplan = {l["url"] for d in days for b in d["blocks"] for l in b["links"]}
    missing = [k for k in L if L[k][1] not in inplan]
    if missing:
        print("links not used on any day:", missing)
    return {"title": "Interview-Ready by 31 Jan", "start": START.isoformat(), "end": END.isoformat(),
            "tracks": TRACKS, "days": days, "resources": groups}

if __name__ == "__main__":
    plan = build()
    out = sys.argv[1]
    with open(out, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    items = sum(len(b["items"]) for d in plan["days"] for b in d["blocks"])
    hrs = sum(d["minutes"] for d in plan["days"]) / 60
    print(f"{len(plan['days'])} days, {items} checkbox items, {hrs:.1f} hours, {len(L)} links")
