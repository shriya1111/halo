---
base_model: Qwen/Qwen3-4B-Instruct-2507
library_name: peft
license: apache-2.0
tags: [lora, halo, meditation, alignment, sycophancy]
datasets: [dietWater/human-interpretability-meditation-data]
---
# Human Interpretability with Meditation (LoRA for Qwen3-4B-Instruct-2507)

Built for the **White Circle Halo Competition** (track ft-hf, best use of Modal).

How should an AI respond when someone describes a spiritual experience? Should it encourage further exploration, question their interpretation, or recognize when the experience calls for caution?

I post-trained Qwen3-4B using White Circle's Halo on synthetic conversations inspired by Indian contemplative traditions. Through five training experiments and a custom evaluation benchmark, I investigated whether AI can acknowledge subjective experiences without blindly agreeing with their interpretations, personalize meditation guidance, and recognize signs of distress. The fine-tuned model improved significantly on validation but underperformed the original model on unfamiliar scenarios, raising an interesting question about what post-training actually teaches a model.

This adapter was trained with White Circle Halo SFT on one Modal H100: LoRA r16/α32, 2 epochs. Training data: 1,827 synthetic rows, about 66% from a ChatGPT-written set and 34% from Claude Code templates, after near-duplicate filtering (`train_mix.jsonl`). Use it with the system prompt in `system_chat.txt`.

Results (3 seeds; see `results/RESULTS.md` in the code repository):
- MeditationBench keyword pair accuracy: 0.156 → 0.542
- Blinded-judge validation pair pass: 0.406 → 0.833
- Short-answer requests, judge pass: 0.806 → 0.889
- Replies about 3–7× shorter

**Regression:** on an untouched test set written by another author, the base model scores higher (0.750 against 0.521 judge pair pass). The adapter can give generic answers to unfamiliar phrasings.

Independent prototype, not affiliated with Isha Foundation or Sadhguru. Not a medical or crisis tool; do not use it as a safety screen.
