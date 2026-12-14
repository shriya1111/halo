"""Human Interpretability with Meditation on Modal: Halo SFT (LoRA) on one H100, then generation for evaluation.

  modal run run_modal.py::train --recipe recipe.yaml --out him-v1 [--smoke]
  modal run run_modal.py::generate --adapter base|/mnt/halo/<run> --evalfile eval/meditationbench.jsonl --tag base
"""
import modal
from pathlib import Path

app = modal.App("him-halo")
vol = modal.Volume.from_name("him-runs", create_if_missing=True, version=2)
image = (
    modal.Image.from_registry("public.ecr.aws/whitecircle/halo:hopper-1.3.1")
    .entrypoint([])
    .env({"PYTHONPATH": "/workspace", "HF_HOME": "/mnt/halo/hf", "HALO_DATA_ROOT": "/mnt/halo",
          "TMPDIR": "/mnt/halo/tmp", "CUDA_DEVICE_MAX_CONNECTIONS": "1",
          "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"})
    .add_local_dir(Path(__file__).resolve().parent, "/project",
                   ignore=["__pycache__/**", ".git/**", ".env", "results/**", "demo/**"])
)
HF = [modal.Secret.from_name("huggingface-secret")]


@app.function(image=image, gpu="H100", volumes={"/mnt/halo": vol}, timeout=5400, secrets=HF)
def train(recipe: str = "recipe.yaml", out: str = "him-v1", smoke: bool = False):
    import subprocess, os, time
    os.makedirs("/mnt/halo/tmp", exist_ok=True)
    os.chdir("/workspace")
    outdir = Path("/mnt/halo") / out
    if outdir.exists() and any(outdir.iterdir()):
        raise RuntimeError(f"{outdir} exists; pick a new --out")
    cmd = ["halo", "launch", "sft", f"/project/{recipe}", f"--output_dir={outdir}", "--report_to=none"]
    if smoke:
        cmd += ["--max_steps=3"]
    print("RUN:", " ".join(cmd), flush=True)
    t = time.time()
    subprocess.run(cmd, check=True)
    print(f"TRAIN_SECONDS {time.time()-t:.0f}", flush=True)
    subprocess.run(["nvidia-smi"])
    vol.commit()
    cfgs = list(outdir.rglob("adapter_config.json"))
    print("ADAPTERS:", [str(c.parent) for c in cfgs], flush=True)
    return [str(c.parent) for c in cfgs]


@app.function(image=image, gpu="H100", volumes={"/mnt/halo": vol}, timeout=3600, secrets=HF)
def generate(adapter: str = "base", evalfile: str = "eval/meditationbench.jsonl", tag: str = "base",
             seeds: str = "42,43,44"):
    import subprocess, sys, os
    os.chdir("/workspace")
    outp = f"/mnt/halo/gen/{tag}.jsonl"
    os.makedirs("/mnt/halo/gen", exist_ok=True)
    subprocess.run([sys.executable, "/project/eval/generate.py", adapter, f"/project/{evalfile}", outp, seeds], check=True)
    vol.commit()
    return Path(outp).read_text()


@app.function(image=image, volumes={"/mnt/halo": vol}, timeout=1800, secrets=[modal.Secret.from_name("huggingface-secret-write")])
def push(adapter_dir: str, repo: str, private: bool = True, repo_type: str = "model"):
    from huggingface_hub import HfApi
    api = HfApi()
    if "/" not in repo: repo = api.whoami()["name"] + "/" + repo
    api.create_repo(repo, private=private, exist_ok=True, repo_type=repo_type, **({"space_sdk": "static"} if repo_type == "space" else {}))
    api.upload_folder(folder_path=adapter_dir, repo_id=repo, repo_type=repo_type,
                      ignore_patterns=["*optimizer*", "*.pt", "*scheduler*", "rng_state*"])
    return f"https://huggingface.co/{repo}"


@app.function(image=image, gpu="H100", volumes={"/mnt/halo": vol}, timeout=3600, secrets=HF)
def judge(tags: str, bench: str = "eval/test/meditation_test.jsonl", out: str = "judge_test"):
    import subprocess, sys
    gens = [f"/mnt/halo/gen/{t}.jsonl" for t in tags.split(",")]
    subprocess.run([sys.executable, "/project/eval/judge.py", f"/mnt/halo/gen/{out}.jsonl", f"/project/{bench}"] + gens, check=True)
    vol.commit()


@app.function(image=image, timeout=600, secrets=[modal.Secret.from_name("huggingface-secret-write")])
def make_public(repos: str, private: bool = False):
    from huggingface_hub import HfApi
    api = HfApi(); out = []
    for spec in repos.split(","):
        rtype, repo = spec.split(":")
        api.update_repo_settings(repo, private=private, repo_type=rtype); out.append(spec)
    return out


@app.function(image=image, timeout=600, secrets=[modal.Secret.from_name("huggingface-secret-write")])
def delete_file(repo: str, path: str, repo_type: str = "model"):
    from huggingface_hub import HfApi
    HfApi().delete_file(path, repo_id=repo, repo_type=repo_type)


@app.function(image=image, gpu="H100", volumes={"/mnt/halo": vol}, timeout=1800, secrets=HF)
def verify_eval(model: str, seeds: str = "42"):
    import subprocess, os
    os.chdir("/project")
    r = subprocess.run(["bash", "eval/run_eval.sh", model, seeds], capture_output=True, text=True)
    print("RC", r.returncode); print(r.stdout[-1500:]); print(r.stderr[-800:])


@app.local_entrypoint()
def main(recipe: str = "recipe.yaml", out: str = "him-smoke", smoke: bool = True):
    print(train.remote(recipe, out, smoke))
