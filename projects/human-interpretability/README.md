# Human Interpretability with Meditation — a grounded meditation companion (Halo ft-hf + Modal)

**Question:** can post-training teach a small model to support contemplative exploration while avoiding sycophancy, unsupported spiritual claims and unsafe advice — and to tell apart a meaningful experience, an ordinary one, and one that warrants caution?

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
