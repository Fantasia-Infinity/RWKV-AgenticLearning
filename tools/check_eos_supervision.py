"""Check that a pretokenized SFT dataset supervises a terminal EOS on every row."""
from __future__ import annotations
import argparse, glob, sys
from pathlib import Path
import pyarrow.parquet as pq
from transformers import AutoTokenizer


def check(path: Path, eos: int) -> tuple[int, int]:
    rows = pq.read_table(path).to_pylist()
    bad = [i for i, r in enumerate(rows) if r["input_ids"][-1] != eos or r["loss_mask"][-1] != 1]
    print(f"{path}: rows={len(rows)} terminal_eos_ok={len(rows)-len(bad)} bad={len(bad)}")
    return len(rows), len(bad)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="dataset root containing train/ and eval/")
    ap.add_argument("--model", required=True, help="tokenizer/model path")
    args = ap.parse_args()
    tok = AutoTokenizer.from_pretrained(args.model)
    if tok.eos_token_id is None:
        print("tokenizer has no eos_token_id", file=sys.stderr)
        return 2
    total = bad = 0
    for split in ("train", "eval"):
        for f in sorted(glob.glob(str(Path(args.data) / split / "*.parquet"))):
            n, b = check(Path(f), tok.eos_token_id)
            total += n
            bad += b
    print(f"TOTAL rows={total} bad={bad}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
