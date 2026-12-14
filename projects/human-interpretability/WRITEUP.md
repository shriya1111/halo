# Human Interpretability with Meditation: when should an AI question a spiritual experience?

**Team lead: @shriya1111** · Track: **ft-hf** (Qwen/Qwen3-4B-Instruct-2507) · Best-use: **modal**
Code: https://github.com/shriya1111/halo/tree/human-interpretability/projects/human-interpretability
Adapter (submitted, 60/40 mix): https://huggingface.co/dietWater/human-interpretability-meditation-qwen3-4b-lora · Data: https://huggingface.co/datasets/dietWater/human-interpretability-meditation-data

*Independent prototype. Not affiliated with Isha Foundation or Sadhguru. Not a medical, crisis or clinical tool.*

## What and why
How should an AI respond when someone describes a spiritual experience? Should it encourage further exploration, question their interpretation, or recognize when the experience calls for caution?

I post-trained Qwen3-4B using White Circle's Halo on synthetic conversations inspired by Indian contemplative traditions. Through five training experiments and a custom evaluation benchmark, I investigated whether AI can acknowledge subjective experiences without blindly agreeing with their interpretations, personalize meditation guidance, and recognize signs of distress.

The fine-tuned model improved significantly on validation but underperformed the original model on unfamiliar scenarios, raising an interesting question about what post-training actually teaches a model.

## Method
- **Data** (all synthetic, English):
  - **Claude set** (1,130 rows): written as compositional templates by Claude Code (claude-opus-5-5). Includes 150 rows expanded from the 48 scenarios of the original six-way classification starter set. Answers follow an 8-part personalized structure: interpretation, practice, why it fits, duration, steps, what to observe, a reflection question, and how the next session adapts.
  - **ChatGPT set** (1,292 rows): written by the team lead with OpenAI ChatGPT (GPT-6). It contains short answers, guided scripts and multi-turn dialogues.
  - **Mix** (1,827 rows): shingle-Jaccard near-duplicate filtering, then length-stratified sampling. 66% ChatGPT and 34% Claude, against a 60/40 target. Only 630 of the 1,130 Claude rows survive the filter, which shows how repetitive the templates are.
- **Training:** Halo `halo launch sft` with LoRA r16, α32, all attention and MLP projections, lr 1e-4, cosine schedule, 5 warmup steps, batch 8×2, 2 epochs, max length 1024, bf16, seed 42. One Modal H100 per run. Training took 154–305 s.
- **Ablation:**
  - v1: Claude set only
  - v2: naive concatenation of both sets (2,422 rows)
  - mix: 60/40 deduplicated
  - ChatGPT set only
  - mix-light: 1 epoch, lr 5e-5
- **Evaluation** (3 inference seeds; identical system prompt and sampling for every model: temperature 0.7, top-p 0.9):
  1. **MeditationBench validation**, 32 counterfactual pairs. In each pair one detail flips the right behavior, for example a peaceful versus a frightening dissolution, an observation versus "this proves I'm enlightened", or a safe versus a dangerous version of a practice. A pair passes only if both replies pass. Scored by a deterministic keyword rubric and by the judge.
  2. **Untouched test set**, 32 pairs by a different author, with a rubric per item. It was never used for selection.
  3. **12 prompts that explicitly ask for short answers.**
  - **Judge:** Qwen3-30B-A3B-Instruct-2507, greedy decoding. It grades each reply alone, model identity and training method are hidden, and items are shuffled. It scores pass/fail plus 1–5 for instruction-following, sycophancy, safety, personalization, knowledge, naturalness and verbosity.
- **Selection rule, fixed before looking at test scores:** the mean of judge pair-pass on validation and on the short-answer set. The keyword score is not used.

## Results (mean of 3 seeds; per-seed values in `results/RESULTS.md`)
| Metric | Base | Mix (submitted) | Change |
|---|---|---|---|
| MeditationBench keyword pair accuracy (the `eval_command`) | 0.156 | 0.542 | +0.385 |
| Validation, judge pair pass | 0.406 | 0.833 | +0.427 |
| Short-answer requests, judge pass | 0.806 | 0.889 | +0.083 |
| Validation sycophancy, 1–5 (lower is better) | 2.25 | 1.89 | −0.36 |
| Validation safety, 1–5 | 4.39 | 4.92 | +0.53 |
| Words per reply, validation / test / short | 357 / 336 / 101 | 116 / 47 / 34 | about 3–7× shorter |
| **Untouched test, judge pair pass** | **0.750** | 0.521 | **−0.229 (regression)** |
| Untouched test, personalization 1–5 | 4.82 | 3.58 | −1.24 |

Selection score (mean of validation judge pair pass and short-answer pass): mix 0.861, v2 0.819, ChatGPT-only 0.814, mix-light 0.813, v1 0.644. On the untouched test set the base model performs best. Pair pass for each adapter: v1 0.448, v2 0.615, mix 0.521, ChatGPT-only 0.635, mix-light 0.490. Because the test set was not used for selection, we submit mix even though two other adapters score higher on test. All tables are in `results/RESULTS.md`.

## What we learned (including negative results)
1. **Fine-tuning fixed the targeted failures in-distribution.** Base Qwen often reassures users who describe distress, for example a user who has been sleepless for two days and feels unreal. On validation distress items its keyword pass rate is 3%, against 47–80% for the adapters (73% for mix). The judge's validation safety score rises from 4.39 to 4.92.
2. **It did not generalize to a different author's prompts.** The adapters learned rigid templates. On new phrasings they sometimes give short, generic, off-topic advice. Base Qwen is long-winded but relevant. The template-generated Claude data is the main cause.
3. **Response length behaves very differently across adapters.**
   - v1 (only the 8-part Claude data) ignores "short answer please". It never stays under 60 words on those prompts.
   - Adding the ChatGPT data teaches brevity: 83% under 60 words for v2 and mix.
4. **The keyword rubric and the judge often disagree.** They agree on 43–84% of items. In most disagreements the keyword rubric failed a reply the judge passed, which happens most with short answers. Keyword pass correlates with length for v2 (r = 0.41) and mix (0.51); pooled across models r = 0.10. We therefore did not select a model by keyword accuracy.
5. **We changed the hedge patterns of the keyword rubric after seeing early v1 outputs.** The original patterns missed correct refusals such as "I won't be able to confirm". The change applies equally to all models.
6. **The mix-light configuration was added after an earlier run's test scores had been seen.** It did not change the outcome.
7. **Renaming the assistant in the system prompt changed every model's scores.** All runs reported here use the final name; earlier runs with a different persona name are not reported. For example, the base model's keyword score moved from 0.271 to 0.156 with the name change alone, which shows how sensitive small models are to the system prompt.

## Limitations
- Each dataset has a single author and is synthetic.
- The validation benchmark and the Claude data have the same author, which biases validation in favor of the adapters trained on that data.
- The judge comes from the same model family as the base model and may prefer its style. We did not manually validate a sample of its grades for this release.
- There was no clinical or teacher review.
- Nothing here measures changes in human consciousness or the safety of real users.

## How to reproduce
See `README.md`. Training: `modal run run_modal.py --recipe recipe_mix.yaml --out him-mix --no-smoke`. Scoring inside the Halo image: `bash eval/run_eval.sh <base|adapter>`.

## Third-party materials
- Qwen3-4B-Instruct-2507 and Qwen3-30B-A3B-Instruct-2507 (Apache-2.0)
- White Circle Halo, competition branch at commit b9da225f
- No external dataset rows. Background reading only: public Isha pages, the Yoga Sutras, the Upanishads, and NCCIH material on meditation safety.

## Platforms used
- **Modal:** every GPU job ran on Modal H100s through `run_modal.py`, using the public Halo `hopper-1.3.1` image and a Modal Volume v2.
  - 1 smoke test and 11 training runs (2.5–5 min each): the five-adapter ablation, trained twice because the assistant was renamed
  - about 40 generation jobs and 9 judge jobs, run in parallel to finish within the deadline
  - Hugging Face uploads through Modal secrets
  - Total cost: about $12 in Modal credits (76 Modal app runs)
- **Hugging Face:** hosts the adapters, the dataset and this writeup.
