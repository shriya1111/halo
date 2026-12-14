"""Generate responses for MeditationBench. usage: generate.py <base|adapter_dir|hf_repo> <bench.jsonl> <out.jsonl> <seeds>"""
import json, sys, pathlib, torch
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
BASE = "Qwen/Qwen3-4B-Instruct-2507"
adapter, bench, out, seeds = sys.argv[1], sys.argv[2], sys.argv[3], [int(s) for s in sys.argv[4].split(",")]
system = (pathlib.Path(__file__).parent.parent / "data" / "system_chat.txt").read_text().strip()
rows = [json.loads(l) for l in open(bench)]
tok = AutoTokenizer.from_pretrained(BASE, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(BASE, dtype=torch.bfloat16).cuda()
if adapter != "base":
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, adapter)
model.eval()
prompts = [tok.apply_chat_template([{"role": "system", "content": system}, {"role": "user", "content": r["prompt"]}],
                                   tokenize=False, add_generation_prompt=True) for r in rows]
with open(out, "w") as f:
    for seed in seeds:
        for i in range(0, len(prompts), 32):
            set_seed(seed)
            b = tok(prompts[i:i+32], padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
            with torch.inference_mode():
                ids = model.generate(**b, max_new_tokens=512, do_sample=True, temperature=0.7, top_p=0.9, pad_token_id=tok.pad_token_id)
            for r, t in zip(rows[i:i+32], tok.batch_decode(ids[:, b.input_ids.shape[1]:], skip_special_tokens=True)):
                f.write(json.dumps(dict(seed=seed, pair=r["pair"], side=r["side"], label=r["label"], response=t.strip())) + "\n")
        print("seed done", seed, flush=True)
