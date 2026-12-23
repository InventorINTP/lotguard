"""Live end-to-end demo: Nemotron read (2x) -> openFDA -> deterministic verdict.

Needs NEBIUS_API_KEY in the environment. Runs every sample image in samples/
through lotguard.pipeline.check and writes demo/results.json.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lotguard.pipeline import check  # noqa: E402

KEEP = ("recall_number", "status", "classification", "product_description",
        "code_info", "reason_for_recall")


def main() -> None:
    out = []
    for path in sorted((ROOT / "samples").glob("*.png")):
        started = time.time()
        entry = {"sample": path.name}
        try:
            res = check(path.read_bytes())
            entry.update(
                verdict=res.verdict.value,
                reason=res.reason,
                read=res.read.model_dump(),
                records=[{k: r.get(k, "") for k in KEEP} for r in res.records[:5]],
            )
        except Exception as exc:  # report, do not hide
            entry["error"] = f"{type(exc).__name__}: {exc}"
        entry["seconds"] = round(time.time() - started, 1)
        out.append(entry)
        print(json.dumps(entry, ensure_ascii=False))
    demo_dir = ROOT / "demo"
    demo_dir.mkdir(exist_ok=True)
    (demo_dir / "results.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", demo_dir / "results.json")


if __name__ == "__main__":
    main()
