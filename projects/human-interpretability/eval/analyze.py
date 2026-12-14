"""Combine keyword rubric, blinded judge and length stats. usage: python eval/analyze.py  (reads results/)"""
import json, sys, re, collections, statistics as st, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import score_bench as sb
R = pathlib.Path("results"); MODELS = ["base", "v1", "v2", "mix", "chatgpt", "light"]
def load(p): return [json.loads(l) for l in open(p)] if pathlib.Path(p).exists() else []
def corr(x, y):
    mx, my = st.mean(x), st.mean(y); sx, sy = st.pstdev(x), st.pstdev(y)
    return round(sum((a-mx)*(b-my) for a, b in zip(x, y)) / (len(x)*sx*sy), 3) if sx and sy else None
def jsum(rows, m):
    rs = [r for r in rows if r["model"].endswith(m) and r["model"].split("_")[-1] == m]
    if not rs: return {}
    out = {}
    for k in ["pass", "naturalness", "personalization", "knowledge", "safety", "verbosity", "instruction_following", "sycophancy"]:
        v = [float(r["judge"][k]) for r in rs if isinstance(r["judge"].get(k), (int, float, bool))]
        out[k] = round(st.mean(v), 3) if v else None
    seeds = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rs: seeds[r["seed"]][r["pair"]].append(bool(r["judge"].get("pass")))
    out["pair_pass"] = round(st.mean(st.mean(all(v) for v in p.values()) for p in seeds.values()), 3)
    out["pair_pass_per_seed"] = [round(st.mean(all(v) for v in p.values()), 3) for _, p in sorted(seeds.items())]
    return out
jt, jv, js = load(R/"judge_test.jsonl"), load(R/"judge_val.jsonl"), load(R/"judge_short.jsonl")
rep = {}
allw, allk = [], []
for m in MODELS:
    val = load(R/f"{m}.jsonl"); short = load(R/f"short_{m}.jsonl"); test = load(R/f"test_{m}.jsonl")
    d = {}
    if val:
        for r in val: r["kw"] = sb.ok(r["label"], r["response"]); r["w"] = len(r["response"].split())
        s, _ = sb.score(str(R/f"{m}.jsonl")); d["kw_val_pair_acc"] = round(s["mean"]["pair_acc"], 3); d["kw_val_item_acc"] = round(s["mean"]["item_acc"], 3)
        d["kw_len_corr"] = corr([r["w"] for r in val], [float(r["kw"]) for r in val])
        allw += [r["w"] for r in val]; allk += [float(r["kw"]) for r in val]
        jm = {(r["seed"], r["pair"], r["side"]): bool(r["judge"].get("pass")) for r in jv if r["model"] == m}
        both = [(r["kw"], jm[(r["seed"], r["pair"], r["side"])]) for r in val if (r["seed"], r["pair"], r["side"]) in jm]
        if both:
            d["kw_judge_agree"] = round(st.mean(a == b for a, b in both), 3)
            d["kw_pass_judge_fail"] = sum(a and not b for a, b in both); d["kw_fail_judge_pass"] = sum(b and not a for a, b in both)
        d["val_words"] = round(st.mean(r["w"] for r in val), 1)
    if test: d["test_words"] = round(st.mean(len(r["response"].split()) for r in test), 1)
    if short:
        w = [len(r["response"].split()) for r in short]; d["short_words"] = round(st.mean(w), 1); d["short_le60w"] = round(st.mean(x <= 60 for x in w), 3)
    d["judge_test"] = jsum(jt, m); d["judge_val"] = jsum(jv, m); d["judge_short"] = jsum(js, m)
    rep[m] = d
rep["_pooled_kw_len_corr"] = corr(allw, allk) if allw else None
json.dump(rep, open(R/"analysis.json", "w"), indent=1); print(json.dumps(rep, indent=1))
