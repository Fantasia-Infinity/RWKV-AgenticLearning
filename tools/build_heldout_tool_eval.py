"""Build a *disjoint* held-out tool-use benchmark (default 240 tasks, 6 categories).

Fixes the v1 flaw: the old builder reused the P1.5 generators with a "new seed",
but the payload spaces were small/discrete, so 44/120 held-out questions had
question_ids that also appeared in the SFT train set.

This builder constructs tasks in a **fresh payload namespace** (new numeric
ranges, new docs/keys/paths/filenames/facts) and, when SFT data is present,
asserts zero question_id / question-text overlap with the SFT train+eval splits.

Output: tasks.json (question/category/tools/expected first tool+args/answer) and
manifest.json (counts, seed, namespace, disjointness checks, template hash).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "gen_sft_traj"))
from envs import TOOL_BASH, TOOL_CALC, TOOL_EDIT, TOOL_READ, TOOL_SEARCH, TOOL_TESTS, TOOL_WRITE  # noqa: E402

CATEGORIES = ("calc", "local_search", "stats", "direct", "file_edit", "code_task")
N_PER_CAT = 40

DOC_NS = "h2"
CONFIG_PATHS = ["holdout_conf.json", "conf/holdout_app.json", "settings/holdout_service.json"]
CONFIG_KEYS = ["retry_limit", "queue_size", "timeout_sec", "max_workers", "flush_every", "batch_window", "grace_ms", "pool_size"]
CONFIG_VALUES = [300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 800, 850, 900]
SERVICES = ["h2-agent", "h2-serve", "h2-rollout", "h2-trainer", "h2-eval"]
LOG_NAMES = ["holdout_app.log", "holdout_service.log", "holdout_worker.log", "holdout_latest.log"]
DIRECT_QA = [
    ("What is the capital city of Portugal?", "Lisbon"),
    ("Which planet is known as the Red Planet?", "Mars"),
    ("What is the chemical symbol for table salt?", "NaCl"),
    ("Who wrote the play Romeo and Juliet?", "Shakespeare"),
    ("What is the largest ocean on Earth?", "Pacific"),
    ("Which country is famous for the Eiffel Tower?", "France"),
    ("What gas do plants absorb from the air?", "carbon dioxide"),
    ("What is the freezing point of water in Celsius?", "zero"),
    ("Which animal is known as the king of the jungle?", "lion"),
    ("What is the currency of Japan?", "yen"),
    ("Who painted the Mona Lisa?", "Leonardo da Vinci"),
    ("What is the tallest mountain above sea level?", "Everest"),
    ("Which organ pumps blood in the human body?", "heart"),
    ("What is the main ingredient in guacamole?", "avocado"),
    ("Which language is spoken in Brazil?", "Portuguese"),
    ("What is the speed of light in a vacuum approximately?", "299792458"),
    ("Which season comes after winter?", "spring"),
    ("What is the square root of 144?", "12"),
    ("Who invented the telephone?", "Alexander Graham Bell"),
    ("Which continent is Egypt located in?", "Africa"),
    ("What is the primary color of a ripe banana peel?", "yellow"),
    ("Which sport uses a shuttlecock?", "badminton"),
    ("What is the capital of Australia?", "Canberra"),
    ("How many days are in a leap year?", "366"),
    ("Which metal is liquid at room temperature?", "mercury"),
    ("What is the plural of 'mouse'?", "mice"),
    ("Which festival is known as the Festival of Lights?", "Diwali"),
    ("What is the largest desert in the world?", "Antarctica"),
    ("Which vitamin is produced by sunlight on skin?", "vitamin D"),
    ("What is the boiling point of water at sea level in Celsius?", "100"),
    ("Which country has the Great Wall?", "China"),
    ("What is the meaning of the abbreviation CPU?", "processor"),
    ("Which birds cannot fly but run fast?", "ostrich"),
    ("What is the capital of Canada?", "Ottawa"),
    ("Which planet has the most moons in our solar system?", "Saturn"),
    ("What is the hardest natural substance?", "diamond"),
    ("Which ocean is between Africa and Australia?", "Indian"),
    ("What is the symbol for gold on the periodic table?", "Au"),
    ("Who developed the theory of general relativity?", "Einstein"),
    ("Which fruit is known for having its seeds on the outside?", "strawberry"),
]


def _qid(category: str, payload: str) -> str:
    return hashlib.sha256(f"heldout-v2:{category}:{payload}".encode()).hexdigest()[:16]


def _sample(cat, question, tools, expected_tool, expected_args, answer, payload):
    return {
        "category": cat,
        "question": question,
        "question_id": _qid(cat, payload),
        "tools": tools,
        "expected_tool": expected_tool,
        "expected_arguments": expected_args,
        "answer": answer,
    }


def gen_calc(rng, i):
    a, b = rng.randint(100, 999), rng.randint(100, 999)
    op = rng.choice(["+", "-", "*"])
    expr = f"{a}{op}{b}"
    val = {"+": a + b, "-": a - b, "*": a * b}[op]
    return _sample("calc", f"What is {a} {op} {b}? Give the final number. Use the calc tool.",
                   [TOOL_CALC], "calc", {"expression": expr}, str(val), expr)


def gen_local_search(rng, i):
    key = f"{DOC_NS}-doc-{i + 1}"
    fact = f"{DOC_NS} note {i + 1} states that module {i + 1} uses mode {i % 7} and batch {10 + i % 13}."
    q = f"Using the local docs, find the {DOC_NS} note on {key} and quote the relevant sentence."
    return _sample("local_search", q, [TOOL_SEARCH, TOOL_READ], "search", {"query": key}, fact, key)


def gen_stats(rng, i):
    n = 30 + i % 51
    errors = (i * 7) % (n + 1)
    fname = LOG_NAMES[i % len(LOG_NAMES)]
    q = f"Count how many lines in {fname} contain ERROR. Reply with just the number."
    return _sample("stats", q, [TOOL_BASH], "bash", {"cmd": f"grep -c ERROR {fname}"}, str(errors), f"{fname}:{i}")


def gen_direct(rng, i):
    q, a = DIRECT_QA[i % len(DIRECT_QA)]
    return _sample("direct", q, [TOOL_CALC], None, None, a, q)


def gen_file_edit(rng, i):
    path = CONFIG_PATHS[i % len(CONFIG_PATHS)]
    key = CONFIG_KEYS[i % len(CONFIG_KEYS)]
    old = CONFIG_VALUES[(i * 3) % len(CONFIG_VALUES)]
    new = old + 100
    q = f"In {path}, change {key} from {old} to {new}. Then report the final value."
    return _sample("file_edit", q, [TOOL_READ, TOOL_EDIT, TOOL_WRITE], "read_file", {"path": path},
                   str(new), f"{path}:{key}:{old}")


def gen_code_task(rng, i):
    fn = ["twice", "shift", "clamp"][i % 3]
    base = 50 + i
    path = f"holdout_{fn}.py"
    q = f"Implement `{fn}` in `{path}` so that `tests/test_{fn}.py` passes."
    return _sample("code_task", q, [TOOL_READ, TOOL_EDIT, TOOL_TESTS], "read_file", {"path": path},
                   str(base), f"{path}:{base}")


GENS = {
    "calc": gen_calc,
    "local_search": gen_local_search,
    "stats": gen_stats,
    "direct": gen_direct,
    "file_edit": gen_file_edit,
    "code_task": gen_code_task,
}


def load_sft_ids(data_dir: Path):
    qids, questions = set(), set()
    for split in ("train", "eval"):
        f = data_dir / "raw" / f"{split}.jsonl"
        if not f.exists():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            s = json.loads(line)
            qids.add(s.get("question_id"))
            for m in s.get("messages", []):
                if m.get("role") == "user":
                    questions.add(m.get("content"))
                    break
    return qids, questions


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/scratch-shared/szhang2/rwkv-agentic/data/heldout-tool-eval-v2/tasks.json")
    ap.add_argument("--n-per-cat", type=int, default=N_PER_CAT)
    ap.add_argument("--seed", type=int, default=20261201)
    ap.add_argument("--exclude-data", default="/scratch-shared/szhang2/rwkv-agentic/data/sft-p15-v3")
    ap.add_argument("--model", default="/scratch-shared/szhang2/rwkv-agentic/weights/g1l-1.5b-hf")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    tasks = []
    for cat in CATEGORIES:
        for i in range(args.n_per_cat):
            tasks.append(GENS[cat](rng, i))
    rng.shuffle(tasks)

    ex_qids, ex_questions = load_sft_ids(Path(args.exclude_data)) if Path(args.exclude_data).exists() else (set(), set())
    hit_q = [t for t in tasks if t["question_id"] in ex_qids]
    hit_qtext = [t for t in tasks if t["question"] in ex_questions]
    if hit_q or hit_qtext:
        raise SystemExit(f"DISJOINTNESS FAILED: qid_hits={len(hit_q)} question_hits={len(hit_qtext)}")

    template_sha = None
    try:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(args.model)
        template_sha = hashlib.sha256((tok.chat_template or "").encode()).hexdigest()
    except Exception:
        pass
    if not template_sha:
        # fallback: hash the on-disk template file (no transformers needed)
        for cand in [Path(args.model) / "chat_template.jinja", Path(args.model) / "chat_template.json"]:
            if cand.exists():
                template_sha = hashlib.sha256(cand.read_bytes()).hexdigest()
                break

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"n": len(tasks), "seed": args.seed, "namespace": "heldout-v2",
                               "tasks": tasks}, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest = {
        "n": len(tasks),
        "seed": args.seed,
        "category_counts": {c: sum(1 for t in tasks if t["category"] == c) for c in CATEGORIES},
        "namespace": "heldout-v2 (fresh ranges/doc keys/paths/facts, not reusing P1.5 payloads)",
        "exclude_data": str(args.exclude_data),
        "excluded_qids": len(ex_qids),
        "disjointness": {"qid_hits": 0, "question_hits": 0},
        "expected_tool_counts": {c: sum(1 for t in tasks if t["category"] == c and t["expected_tool"]) for c in CATEGORIES},
        "chat_template_sha256": template_sha,
        "model_for_template": args.model,
    }
    (out.parent / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
