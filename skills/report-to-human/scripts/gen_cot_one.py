#!/usr/bin/env python3
"""Generate full CoT completions for one model on a fixed held-out question slice.

Each invocation loads one model (or checkpoint shim), samples at a temperature
matching training rollouts, and appends full-text records to a JSONL file.

Usage:
  export BASE_MODEL=/path/to/base_model
  export VLLM_USE_FLASHINFER_SAMPLER=0 VLLM_ALLREDUCE_USE_FLASHINFER=0
  python gen_cot_one.py --model /path/to/ckpt --name ckpt180 \
      --data /path/to/eval.jsonl --out cot_samples.jsonl

Optional shim mode (for TRL checkpoints lacking preprocessor_config.json):
  python gen_cot_one.py --model shim:/path/to/ckpt --shim-dir /path/to/eval_pkg \
      --base-model /path/to/base_model --name ckpt180 \
      --data /path/to/eval.jsonl --out cot_samples.jsonl
"""
import argparse
import json
import os
import sys

os.environ.setdefault("VLLM_USE_FLASHINFER_SAMPLER", "0")
os.environ.setdefault("VLLM_ALLREDUCE_USE_FLASHINFER", "0")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

from transformers import AutoTokenizer  # noqa: E402
from vllm import LLM, SamplingParams  # noqa: E402

# Fixed deterministic slice of the eval set (indices), diverse families.
IDX = [0, 3, 7, 11, 19, 27, 35, 43, 55, 67, 79, 91]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--model",
        required=True,
        help="model dir, or 'shim:CKPT_DIR' to resolve via eval_mcq.build_shim",
    )
    ap.add_argument("--name", required=True, help="tag written to records (e.g. base_step0)")
    ap.add_argument("--out", required=True, help="JSONL output (append mode)")
    ap.add_argument("--data", required=True, help="path to held-out eval JSONL")
    ap.add_argument(
        "--base-model",
        default=None,
        help="tokenizer / base model path (defaults to BASE_MODEL env var, or --model)",
    )
    ap.add_argument(
        "--shim-dir",
        default=None,
        help="directory containing eval_mcq.py when using 'shim:CKPT_DIR'",
    )
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--top-p", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--gpu-frac", type=float, default=0.45)
    a = ap.parse_args()

    model = a.model
    if model.startswith("shim:"):
        if a.shim_dir:
            sys.path.insert(0, os.path.abspath(a.shim_dir))
        from eval_mcq import build_shim

        model = build_shim(model[len("shim:") :])

    base = a.base_model or os.environ.get("BASE_MODEL") or model
    with open(a.data) as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    sel = [rows[i] for i in IDX if i < len(rows)]

    tok = AutoTokenizer.from_pretrained(base)
    prompts = [
        tok.apply_chat_template(
            r["prompt"], tokenize=False, add_generation_prompt=True, enable_thinking=True
        )
        for r in sel
    ]
    llm = LLM(
        model=model,
        gpu_memory_utilization=a.gpu_frac,
        max_model_len=24576,
        disable_log_stats=True,
    )
    outs = llm.generate(
        prompts,
        SamplingParams(
            temperature=a.temperature,
            top_p=a.top_p,
            max_tokens=a.max_tokens,
            seed=a.seed,
        ),
    )
    with open(a.out, "a") as fh:
        for r, o in zip(sel, outs):
            fh.write(
                json.dumps(
                    {
                        "model": a.name,
                        "model_path": model,
                        "qid": r.get("question_id"),
                        "family": r.get("family"),
                        "type": r.get("type"),
                        "source": r.get("source"),
                        "gold": r["answer"],
                        "tokens": len(o.outputs[0].token_ids),
                        "finish_reason": o.outputs[0].finish_reason,
                        "text": o.outputs[0].text,
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
    print("DONE", a.name, flush=True)


if __name__ == "__main__":
    main()
