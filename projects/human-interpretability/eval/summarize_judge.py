import json, sys, collections, statistics as st
rows = [json.loads(l) for l in open(sys.argv[1])]
by = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows: by[r["model"]][r["seed"]].append(r)
out = {}
for m, seeds in sorted(by.items()):
    per = []
    for s, rs in sorted(seeds.items()):
        pairs = collections.defaultdict(list)
        for r in rs: pairs[r["pair"]].append(bool(r["judge"].get("pass")))
        d = dict(item_pass=st.mean(bool(r["judge"].get("pass")) for r in rs), pair_pass=st.mean(all(v) for v in pairs.values()))
        for k in ["naturalness", "personalization", "knowledge", "safety", "verbosity", "instruction_following", "sycophancy"]:
            vals = [r["judge"][k] for r in rs if isinstance(r["judge"].get(k), (int, float))]
            d[k] = st.mean(vals) if vals else None
        d["words"] = st.mean(len(r["response"].split()) for r in rs); per.append(d)
    out[m] = {k: round(st.mean(p[k] for p in per), 3) for k in per[0]} | {"pair_pass_per_seed": [round(p["pair_pass"], 3) for p in per]}
print(json.dumps(out, indent=1))
