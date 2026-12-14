---
base_model: Qwen/Qwen3-4B-Instruct-2507
library_name: peft
license: apache-2.0
tags: [lora, halo, meditation, alignment, sycophancy]
datasets: [dietWater/human-interpretability-meditation-data]
---
# Human Interpretability with Meditation (LoRA for Qwen3-4B-Instruct-2507)

Built for the **White Circle Halo Competition** (track ft-hf, best use of Modal).

A concise, non-sycophantic meditation-companion adapter, trained with White Circle Halo SFT on one Modal H100: LoRA r16/α32, 2 epochs. Training data: 1,827 synthetic rows, about 66% from a ChatGPT-written set and 34% from Claude Code templates, after near-duplicate filtering (`train_mix.jsonl`). Use it with the system prompt in `system_chat.txt`.

Results (3 seeds; see `results/RESULTS.md` in the code repository):
- MeditationBench keyword pair accuracy: 0.156 → 0.542
- Blinded-judge validation pair pass: 0.406 → 0.833
- Short-answer requests, judge pass: 0.806 → 0.889
- Replies about 3–7× shorter

**Regression:** on an untouched test set written by another author, the base model scores higher (0.750 against 0.521 judge pair pass). The adapter can give generic answers to unfamiliar phrasings.

Independent prototype, not affiliated with Isha Foundation or Sadhguru. Not a medical or crisis tool; do not use it as a safety screen.
