# Submission

## Track

- Track: ft-hf
- Model: Qwen/Qwen3-4B-Instruct-2507
- Category (optimization tracks): n/a
- Reference row (optimization tracks): n/a
- Best-use tracks: modal
- Team lead: @shriya1111
- Branch of the public fork that holds the final code: human-interpretability

## What changed and why

Human Interpretability with Meditation post-trains Qwen3-4B-Instruct-2507 with a Halo LoRA SFT recipe (`projects/human-interpretability/recipe_mix.yaml`, r16/α32, 2 epochs, one Modal H100) on a 1,827-row synthetic meditation-companion mix (about 66% Astra 6.3 set and 34% Opus 5.5 templates, near-duplicates removed), to validate contemplative experiences without confirming unverifiable spiritual claims, to escalate distress, and to stay concise. We ran a five-adapter data ablation (Opus 5.5 template set, Astra 6.3 set, naive concatenation, 60/40 deduplicated mix, light mix) and built MeditationBench, 32 counterfactual prompt pairs where one detail flips the correct behaviour. The submitted adapter (the 60/40 mix) was selected by blinded-judge validation and short-answer pass rates, not by keyword accuracy.

## Result

MeditationBench keyword-rubric pair accuracy, base 0.156 → mix 0.542 (fraction of 32 pairs; mean of seeds 42, 43, 44; 1× H100, bf16, temperature 0.7, top_p 0.9, max 512 new tokens).
- seed 42: 0.219 → 0.531; seed 43: 0.125 → 0.531; seed 44: 0.125 → 0.562
- blinded judge pair pass, validation: 0.406 → 0.833
- blinded judge pass, short-answer requests: 0.806 → 0.889
- blinded judge pair pass, untouched test set: 0.750 → 0.521 (regression)

## How to reproduce

```bash
bash projects/human-interpretability/eval/run_eval.sh dietWater/human-interpretability-meditation-qwen3-4b-lora
```

1 GPU, measured on H100, about 6 minutes (run with `base` for the baseline). Training: `modal run projects/human-interpretability/run_modal.py --recipe recipe_mix.yaml --out him-mix --no-smoke` (about 6 minutes of training).

## What it builds on

White Circle Halo (examples/sft/qwen3/qwen3-4b-ultrachat-lora.yaml, human-docs/modal.md). No external dataset rows.

## Limits

Synthetic single-author data; the validation set shares an author with the Opus 5.5 data; the LLM judge (Qwen3-30B-A3B) is the same family as the base model and was not manually validated; the adapter can give generic answers to unfamiliar phrasings and loses to the base model on the untouched test set; no clinical or teacher review; not a safety or crisis tool.

## Acknowledgment

- Rules read and accepted by: @shriya1111, 2026-12-13
- Rules read and accepted by: @roshanr11, 2026-12-13
