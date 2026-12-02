"""Check whether a GSM8K warm-start model terminates with EOS / finish_reason=stop."""
from __future__ import annotations
import argparse, json, os, random
from pathlib import Path
import pyarrow.parquet as pq


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--data", default="/scratch-shared/szhang2/rwkv-agentic/data/gsm8k")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--max-model-len", type=int, default=4096)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    tok = AutoTokenizer.from_pretrained(args.model)
    rows = pq.read_table(Path(args.data) / "validation.parquet").to_pylist()
    random.Random(0).shuffle(rows)
    rows = rows[: args.limit]
    prompts = []
    for row in rows:
        q = row["extra_info"].get("question") or row["prompt"][0]["content"]
        text = tok.apply_chat_template(
            [{"role": "user", "content": q + ' Let\'s think step by step and output the final answer after "####".'}],
            add_generation_prompt=True, tokenize=False,
            rwkv_prompt_template="bot", rwkv_generation_prompt="open_think",
        )
        prompts.append(tok.encode(text, add_special_tokens=False))
    llm = LLM(model=args.model, tokenizer=args.model, dtype="bfloat16",
              max_model_len=args.max_model_len, enforce_eager=True,
              gpu_memory_utilization=0.6, disable_log_stats=True)
    outs = llm.generate([{"prompt_token_ids": p} for p in prompts],
                        SamplingParams(max_tokens=args.max_tokens, temperature=0.0, n=1, top_p=1.0, top_k=-1))
    recs = []
    for o in outs:
        x = o.outputs[0]
        recs.append({"finish_reason": x.finish_reason,
                     "tokens": len(x.token_ids),
                     "tail": x.text[-120:]})
    stopped = sum(r["finish_reason"] == "stop" for r in recs)
    summary = {"model": args.model, "n": len(recs), "stopped": stopped,
               "stop_rate": round(stopped / len(recs), 4),
               "eos_token": tok.convert_ids_to_tokens(tok.eos_token_id),
               "max_tokens": args.max_tokens}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps({"summary": summary, "records": recs}, ensure_ascii=False, indent=2))
    # vLLM child processes can keep the interpreter alive; exit explicitly like eval_gsm8k_avgk.py.
    os._exit(0)


if __name__ == "__main__":
    main()
