# LotGuard

Photograph a medicine package and check its lot against FDA recall records.

Built for the Nebius AI Builder Hackathon with **Nemotron 3.5 Super VL** on **Nebius Token Factory**.

## How it works
1. Nemotron reads the label twice with different prompts.
2. If the two lot reads differ, LotGuard answers `UNREADABLE`.
3. openFDA drug enforcement records are fetched.
4. Plain code (not the model) returns `MATCH`, `REVIEW`, `NO_RECORD` or `UNREADABLE`.

`NO_RECORD` never means "safe".

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export NEBIUS_API_KEY=...            # never commit this
python scripts/make_labels.py
python scripts/smoke_test.py         # live API check
pytest -q
uvicorn app:app --reload             # http://127.0.0.1:8000
```

## Limits
- US drug enforcement reports only. openFDA says not to rely on it for medical decisions.
- Lot ranges and "all lots" wording are sent to human review, not interpreted.
- Demo labels are synthetic. Do not upload images containing personal information.

## Status
Initial scaffold. Accuracy has not been measured yet.

MIT License.
