#!/usr/bin/env python3
"""Paired control at one checkpoint: eval with thinking enabled vs disabled.

Usage:
  BASE_MODEL=/path/to/base_model CUDA_VISIBLE_DEVICES=0 \
  VLLM_USE_FLASHINFER_SAMPLER=0 VLLM_ALLREDUCE_USE_FLASHINFER=0 \
  python ctrl_think_vs_direct.py --ckpt /path/to/checkpoint-180 \
      --data /path/to/eval.jsonl --out ctrl.json
"""
import argparse
import json
import os
import re
import sys

os.environ.setdefault("VLLM_USE_FLASHINFER_SAMPLER", "0")
os.environ.setdefault("VLLM_ALLREDUCE_USE_FLASHINFER", "0")

from transformers import AutoTokenizer  # noqa: E402
from vllm import LLM, SamplingParams  # noqa: E402


def parse(t):
    ms = re.findall(r"<answer>\s*([A-D])", t)
    if ms:
        return ms[-1]
    bs = re.findall(r"\*\*([A-D])\*\*", t)
    return bs[-1] if bs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True, help="checkpoint dir (or 'shim:CKPT_DIR')")
    ap.add_argument("--data", required=True, help="path to held-out eval JSONL")
    ap.add_argument("--out", required=True, help="output JSON path")
    ap.add_argument(
        "--base-model",
        default=None,
        help="tokenizer / base model path (defaults to BASE_MODEL env var, or --ckpt)",
    )
    ap.add_argument(
        "--shim-dir",
        default=None,
        help="optional directory containing eval_mcq.py with build_shim(ckpt)",
    )
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--gpu-frac", type=float, default=0.45)
    a = ap.parse_args()

    ckpt = a.ckpt
    if ckpt.startswith("shim:") or a.shim_dir:
        ckpt_path = ckpt[len("shim:") :] if ckpt.startswith("shim:") else ckpt
        if a.shim_dir:
            sys.path.insert(0, os.path.abspath(a.shim_dir))
        from eval_mcq import build_shim

        model = build_shim(ckpt_path)
    else:
        model = ckpt

    base = a.base_model or os.environ.get("BASE_MODEL") or model
    with open(a.data) as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    tok = AutoTokenizer.from_pretrained(base)
    by_id = {
        r["question_id"]: {"qid": r["question_id"], "gold": r["answer"]}
        for r in rows
    }
    llm = LLM(
        model=model,
        gpu_memory_utilization=a.gpu_frac,
        max_model_len=24576,
        disable_log_stats=True,
    )
    sp = SamplingParams(temperature=1.0, top_p=1.0, max_tokens=a.max_tokens, seed=0)
    for arm, think in [("think", True), ("direct", False)]:
        prompts = [
            tok.apply_chat_template(
                r["prompt"],
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=think,
            )
            for r in rows
        ]
        outs = llm.generate(prompts, sp)
        for r, o in zip(rows, outs):
            d = by_id[r["question_id"]]
            d["pred_" + arm] = parse(o.outputs[0].text)
            d["tok_" + arm] = len(o.outputs[0].token_ids)
        print("ARM", arm, "done", flush=True)

    recs = list(by_id.values())
    n = len(recs)
    at = sum(x.get("pred_think") == x["gold"] for x in recs)
    ad = sum(x.get("pred_direct") == x["gold"] for x in recs)
    w = sum(
        1
        for x in recs
        if x.get("pred_think") == x["gold"] and x.get("pred_direct") != x["gold"]
    )
    l = sum(
        1
        for x in recs
        if x.get("pred_think") != x["gold"] and x.get("pred_direct") == x["gold"]
    )
    out = {
        "records": recs,
        "summary": {
            "n": n,
            "acc_think": at / n if n else 0.0,
            "acc_direct": ad / n if n else 0.0,
            "think_wins": w,
            "think_losses": l,
            "mean_tok_think": sum(x["tok_think"] for x in recs) / n if n else 0.0,
            "mean_tok_direct": sum(x["tok_direct"] for x in recs) / n if n else 0.0,
        },
    }
    with open(a.out, "w") as fh:
        json.dump(out, fh, ensure_ascii=False)
    print("SUMMARY", json.dumps(out["summary"]), flush=True)


if __name__ == "__main__":
    main()
