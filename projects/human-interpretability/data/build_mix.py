"""60/40 mixture (ChatGPT set / Claude set) with near-duplicate removal and length diversity.
usage: python data/build_mix.py <chatgpt_train.jsonl>  -> data/train_mix.jsonl, data/train_chatgpt.jsonl"""
import json, random, re, sys, collections
R = random.Random(42)
SYS = open("data/system_chat.txt").read().strip()
def norm(rows):
    out = []
    for r in rows:
        m = [x for x in r["messages"] if x["role"] != "system"]
        out.append({"messages": [{"role": "system", "content": SYS}] + m})
    return out
def shingles(t, k=5):
    t = re.sub(r"\W+", " ", t.lower()); return {t[i:i+k] for i in range(0, max(1, len(t)-k), 2)}
def dedup(rows, thr):
    kept, sigs, buckets = [], [], collections.defaultdict(list)
    for r in rows:
        s = shingles(r["messages"][1]["content"] + " || " + r["messages"][-1]["content"][:400])
        key = r["messages"][-1]["content"][:25]
        if any(len(s & o) / len(s | o) > thr for o in buckets[key]): continue
        buckets[key].append(s); kept.append(r)
    return kept
gpt = norm(json.loads(l) for l in open(sys.argv[1]))
mine = norm(json.loads(l) for l in open("data/train.jsonl"))
gpt_d = dedup(gpt, 0.6)
R.shuffle(mine); mine_d = dedup(mine, 0.45)
# length-diverse subsample of the Claude set: stratify by assistant length tercile, target 40% of mix
n_mine = round(len(gpt_d) * 40 / 60)
mine_d.sort(key=lambda r: len(r["messages"][-1]["content"]))
t = len(mine_d) // 3; strata = [mine_d[:t], mine_d[t:2*t], mine_d[2*t:]]
pick = []
for s in strata: R.shuffle(s); pick += s[: n_mine // 3]
mix = gpt_d + pick; R.shuffle(mix)
open("data/train_mix.jsonl", "w").writelines(json.dumps(r) + "\n" for r in mix)
open("data/train_chatgpt.jsonl", "w").writelines(json.dumps(r) + "\n" for r in gpt_d)
st = dict(chatgpt_raw=len(gpt), chatgpt_dedup=len(gpt_d), claude_raw=len(mine), claude_dedup=len(mine_d), claude_used=len(pick), mix=len(mix),
          share_chatgpt=round(len(gpt_d)/len(mix), 3))
json.dump(st, open("data/mix_stats.json", "w"), indent=1); print(st)
