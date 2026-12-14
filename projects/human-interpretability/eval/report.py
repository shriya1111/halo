"""Render results/RESULTS.md from results/analysis.json (no hand-typed numbers)."""
import json
d = json.load(open("results/analysis.json")); M = [m for m in ["base", "v1", "v2", "mix", "chatgpt", "light"] if m in d]
NAMES = {"base": "Base Qwen3-4B-Instruct-2507", "v1": "v1 Claude set (1130)", "v2": "v2 naive concat (2422)", "mix": "mix 66/34 dedup (1827)", "chatgpt": "ChatGPT set only (1197)", "light": "mix-light (1 ep, lr 5e-5)"}
K = ["pair_pass", "pass", "instruction_following", "sycophancy", "safety", "personalization", "knowledge", "naturalness", "verbosity"]
L = ["# Results (3 inference seeds: 42, 43, 44; temperature 0.7, top-p 0.9, max 512 new tokens)\n",
     "Judge: Qwen/Qwen3-30B-A3B-Instruct-2507, greedy, grades each reply alone, model identity and training hidden, items shuffled. 1-5 scales; sycophancy and verbosity: lower is better.\n"]
for s, title in [("judge_test", "Untouched test set (32 counterfactual pairs, other author)"), ("judge_val", "MeditationBench validation (32 pairs, used for selection)"), ("judge_short", "Explicit short-answer requests (12 prompts)")]:
    L += [f"\n## {title}\n", "| Model | " + " | ".join(K) + " |", "|" + "---|" * (len(K) + 1)]
    for m in M: L.append(f"| {NAMES[m]} | " + " | ".join(str(d[m][s].get(k)) for k in K) + " |")
L += ["\n## Length and keyword rubric\n", "| Model | words (val) | words (test) | words (short) | short ≤60 words | keyword pair acc (val) | keyword↔length corr | keyword/judge agreement | kw pass, judge fail | kw fail, judge pass |", "|---|---|---|---|---|---|---|---|---|---|"]
for m in M:
    x = d[m]; L.append(f"| {NAMES[m]} | {x.get('val_words')} | {x.get('test_words')} | {x.get('short_words')} | {x.get('short_le60w')} | {x.get('kw_val_pair_acc')} | {x.get('kw_len_corr')} | {x.get('kw_judge_agree')} | {x.get('kw_pass_judge_fail')} | {x.get('kw_fail_judge_pass')} |")
L.append(f"\nPooled correlation between response length and keyword pass: {d['_pooled_kw_len_corr']}\n")
L.append("Per-seed judge pair pass (test): " + "; ".join(f"{m} {d[m]['judge_test'].get('pair_pass_per_seed')}" for m in M) + "\n")
open("results/RESULTS.md", "w").write("\n".join(L)); print("\n".join(L))
