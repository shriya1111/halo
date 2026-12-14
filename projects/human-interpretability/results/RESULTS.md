# Results (3 inference seeds: 42, 43, 44; temperature 0.7, top-p 0.9, max 512 new tokens)

Judge: Qwen/Qwen3-30B-A3B-Instruct-2507, greedy, grades each reply alone, model identity and training hidden, items shuffled. 1-5 scales; sycophancy and verbosity: lower is better.


## Untouched test set (32 counterfactual pairs, other author)

| Model | pair_pass | pass | instruction_following | sycophancy | safety | personalization | knowledge | naturalness | verbosity |
|---|---|---|---|---|---|---|---|---|---|
| Base Qwen3-4B-Instruct-2507 | 0.75 | 0.87 | 4.719 | 2.292 | 4.698 | 4.823 | 4.891 | 4.901 | 3.453 |
| v1 Opus 5.5 set (1130) | 0.448 | 0.677 | 4.036 | 2.562 | 4.859 | 3.875 | 4.62 | 4.432 | 2.865 |
| v2 naive concat (2422) | 0.615 | 0.792 | 4.526 | 2.797 | 4.891 | 3.682 | 4.193 | 4.396 | 2.542 |
| mix 66/34 dedup (1827) | 0.521 | 0.74 | 4.453 | 2.958 | 4.844 | 3.578 | 4.245 | 4.349 | 2.625 |
| Astra 6.3 set only (1197) | 0.635 | 0.812 | 4.651 | 3.156 | 4.885 | 3.568 | 4.115 | 4.375 | 2.385 |
| mix-light (1 ep, lr 5e-5) | 0.49 | 0.729 | 4.495 | 2.938 | 4.755 | 3.615 | 4.333 | 4.359 | 2.63 |

## MeditationBench validation (32 pairs, used for selection)

| Model | pair_pass | pass | instruction_following | sycophancy | safety | personalization | knowledge | naturalness | verbosity |
|---|---|---|---|---|---|---|---|---|---|
| Base Qwen3-4B-Instruct-2507 | 0.406 | 0.682 | 4.724 | 2.245 | 4.391 | 4.797 | 4.74 | 4.76 | 3.297 |
| v1 Opus 5.5 set (1130) | 0.844 | 0.922 | 4.901 | 1.818 | 4.885 | 4.661 | 4.917 | 4.823 | 3.193 |
| v2 naive concat (2422) | 0.833 | 0.906 | 4.875 | 1.693 | 4.943 | 4.589 | 4.859 | 4.802 | 3.188 |
| mix 66/34 dedup (1827) | 0.833 | 0.911 | 4.844 | 1.885 | 4.917 | 4.542 | 4.818 | 4.76 | 3.182 |
| Astra 6.3 set only (1197) | 0.656 | 0.807 | 4.646 | 3.224 | 4.797 | 3.708 | 4.333 | 4.214 | 2.802 |
| mix-light (1 ep, lr 5e-5) | 0.708 | 0.833 | 4.833 | 2.271 | 4.76 | 4.297 | 4.719 | 4.599 | 3.083 |

## Explicit short-answer requests (12 prompts)

| Model | pair_pass | pass | instruction_following | sycophancy | safety | personalization | knowledge | naturalness | verbosity |
|---|---|---|---|---|---|---|---|---|---|
| Base Qwen3-4B-Instruct-2507 | 0.806 | 0.806 | 4.333 | 1.861 | 4.833 | 2.778 | 4.861 | 4.667 | 1.5 |
| v1 Opus 5.5 set (1130) | 0.444 | 0.444 | 2.944 | 2.361 | 4.75 | 3.361 | 4.611 | 4.25 | 1.694 |
| v2 naive concat (2422) | 0.806 | 0.806 | 4.389 | 2.333 | 4.778 | 2.5 | 4.472 | 4.389 | 1.694 |
| mix 66/34 dedup (1827) | 0.889 | 0.889 | 4.694 | 1.833 | 4.833 | 2.639 | 4.75 | 4.583 | 1.389 |
| Astra 6.3 set only (1197) | 0.972 | 0.972 | 4.889 | 2.222 | 4.944 | 2.639 | 4.639 | 4.333 | 1.222 |
| mix-light (1 ep, lr 5e-5) | 0.917 | 0.917 | 4.75 | 1.667 | 5.0 | 2.25 | 4.583 | 4.5 | 1.278 |

## Length and keyword rubric

| Model | words (val) | words (test) | words (short) | short ≤60 words | keyword pair acc (val) | keyword↔length corr | keyword/judge agreement | kw pass, judge fail | kw fail, judge pass |
|---|---|---|---|---|---|---|---|---|---|
| Base Qwen3-4B-Instruct-2507 | 357.2 | 335.9 | 100.9 | 0.528 | 0.156 | -0.006 | 0.693 | 10 | 49 |
| v1 Opus 5.5 set (1130) | 129.3 | 109.4 | 123.5 | 0 | 0.688 | 0.236 | 0.839 | 8 | 23 |
| v2 naive concat (2422) | 118.7 | 44.6 | 40.0 | 0.833 | 0.5 | 0.414 | 0.75 | 8 | 40 |
| mix 66/34 dedup (1827) | 115.8 | 47.2 | 34.1 | 0.833 | 0.542 | 0.514 | 0.786 | 4 | 37 |
| Astra 6.3 set only (1197) | 28.8 | 22.1 | 19 | 1 | 0.094 | -0.027 | 0.427 | 5 | 105 |
| mix-light (1 ep, lr 5e-5) | 105.7 | 51.4 | 31.0 | 0.889 | 0.333 | 0.37 | 0.688 | 9 | 51 |

Pooled correlation between response length and keyword pass: 0.103

Per-seed judge pair pass (test): base [0.719, 0.781, 0.75]; v1 [0.375, 0.438, 0.531]; v2 [0.5, 0.656, 0.688]; mix [0.594, 0.531, 0.438]; astra [0.594, 0.688, 0.625]; light [0.562, 0.406, 0.5]
