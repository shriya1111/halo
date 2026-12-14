# Human Interpretability with Meditation: when should an AI question a spiritual experience?

**Question:** How should an AI respond when someone describes a spiritual experience? Should it encourage further exploration, question their interpretation, or recognize when the experience calls for caution?

I post-trained Qwen3-4B using White Circle's Halo on synthetic conversations inspired by Indian contemplative traditions. Through five training experiments and a custom evaluation benchmark, I investigated whether AI can acknowledge subjective experiences without blindly agreeing with their interpretations, personalize meditation guidance, and recognize signs of distress. The fine-tuned model improved significantly on validation but underperformed the original model on unfamiliar scenarios, raising an interesting question about what post-training actually teaches a model.

Human Interpretability with Meditation is a LoRA adapter on `Qwen/Qwen3-4B-Instruct-2507`, trained with **White Circle Halo** SFT on one **Modal H100**. It is an independent prototype, not affiliated with Isha Foundation or Sadhguru, and not a medical or crisis tool.

```mermaid
flowchart LR
  A[Seed: 48 starter scenarios] --> B[build_dataset.py<br/>Claude templates, 1130 rows]
  C[ChatGPT set, 1292 rows] --> D[build_mix.py<br/>near-dup filter, 60/40, length strata]
  B --> D
  B --> T1[Halo SFT LoRA<br/>Modal H100]
  D --> T2[Halo SFT LoRA ablations]
  T1 & T2 --> G[generate.py<br/>3 seeds, identical settings]
  G --> V[MeditationBench validation<br/>32 counterfactual pairs, regex rubric]
  G --> J[Untouched test, 32 pairs<br/>blinded Qwen3-30B-A3B judge]
  V --> S[model selection]
  J --> R[final report]
```

## Reproduce
```bash
pip install modal && modal setup        # Modal secret huggingface-secret (read) for downloads
python data/build_dataset.py            # -> data/train.jsonl (deterministic, seed 42)
python data/build_mix.py <chatgpt_train.jsonl>   # -> data/train_mix.jsonl (60/40 target, near-dup filtered)
modal run run_modal.py --recipe recipe_mix.yaml --out him-mix --no-smoke   # Halo SFT, ~4.5 min train on H100
modal run run_modal.py::generate --adapter /mnt/halo/him-mix/checkpoint-222 --tag mix
python eval/score_bench.py results/base.jsonl results/mix.jsonl
# inside the Halo image with 1 GPU, one command per model:
bash eval/run_eval.sh base
bash eval/run_eval.sh dietWater/human-interpretability-meditation-qwen3-4b-lora
```
Files: `recipe_mix.yaml` (submitted recipe), `recipe_{chat,combined,chatgpt,mix_light}.yaml` (ablations), `run_modal.py` (train / generate / judge / push), `eval/` (bench builder, generator, rubric scorer, judge), `results/` (raw generations + scores).
