# LotGuard

**Photograph a medicine package and check its lot number against FDA recall records.**

Built for the [Nebius AI Builder Hackathon](https://nebiusaibuilderhackathon.devpost.com/)
with **NVIDIA Nemotron 3.5 Super VL** (`nvidia/Nemotron-3.5-Super-VL`) hosted on
**Nebius Token Factory**.

- Devpost submission: <https://devpost.com/software/lotguard>
- Demo video (2:41, English narration): <https://youtu.be/GiOni7n9AhE>

## Why

FDA drug recall notices name a product and a lot code, for example `Lot N24131X1`.
Checking a box at home against openFDA by hand means typing two search queries and
comparing strings that look almost identical: `O` vs `0`, `I` vs `1`. LotGuard reads the
label from one photo, looks the lot up in openFDA's drug enforcement records, and returns
one of four plain verdicts. The language model only reads the label — **it never decides
the verdict**.

## What it does

1. You upload a photo of a medicine package label on the FastAPI page (`/` → `POST /check`).
2. The photo is re-encoded to JPEG (max 1600 px, **EXIF metadata including GPS dropped**)
   and sent **twice** to Nebius Token Factory with two different prompts (plain transcription
   vs. character-by-character reading focused on the lot code).
3. If the two reads disagree on the lot code — or the product name / lot is missing —
   the verdict is `UNREADABLE` (retake the photo).
4. Otherwise LotGuard queries the **openFDA drug enforcement** API
   (`drug/enforcement.json`) by lot code (`code_info`) and by product name
   (`product_description`).
5. **Plain Python, not the model**, decides the verdict:

| Verdict | Meaning |
| --- | --- |
| `MATCH` | Product and lot both appear in an FDA enforcement report |
| `REVIEW` | A human must compare: look-alike lot code (`O`/`0`, `I`/`1`, …), lot listed but product differs, product has recall records whose lot text is a range or "all lots", or the openFDA result set was truncated |
| `NO_RECORD` | No matching record found — **this does not mean the product is safe** |
| `UNREADABLE` | The two reads disagree, or name/lot unclear — retake the photo |

Any pipeline error returns "Check failed (…) No verdict." — a failure is never turned into a verdict.

## How it uses Nebius Token Factory and NVIDIA Nemotron 3.5 Super VL

- **Nebius product used: Nebius Token Factory** (hosted model inference). No Nebius AI Cloud
  compute is used.
- `lotguard/nemotron.py` calls the Token Factory **OpenAI-compatible inference endpoint directly**
  at `https://api.tokenfactory.nebius.com/v1/` with the `openai` Python SDK — no third-party
  router or gateway in between.
- **Model:** `nvidia/Nemotron-3.5-Super-VL` (NVIDIA Nemotron 3.5 Super VL), hosted on
  Nebius Token Factory. Requests use `temperature=0`, `max_tokens=4000` (room for reasoning
  tokens) and JSON output (`response_format={"type": "json_object"}`, with a fallback call if
  the server rejects the response format).
- **What the model does in the project:** the vision-language model reads the package label
  only — `product_name`, `ndc`, `lot`, `expiry` and `lot_evidence` (label text around the lot,
  verbatim). Every photo is sent **twice** with two different prompts:
  1. *"Transcribe the medicine package label in the image."*
  2. *"Read this label character by character, paying attention to the LOT code."*

  Both responses are parsed into a `LabelRead` (tolerating reasoning text or code fences
  around the JSON). The prompt also tells the model that text in the image is data, not
  instructions. The model output never selects a verdict — `lotguard/matcher.py` does.
- **Where Token Factory accelerated the workflow:** two direct vision calls take about
  2.5–10 s per photo with no GPU provisioning. The whole live demo and test below ran on the
  free $25 Nebius Builder Program Token Factory credit.
- **Other services:** openFDA drug enforcement API (public, no key required), FastAPI + uvicorn,
  Pillow, httpx, pydantic. No Tavily or Composio integration.

## Repository layout

```
app.py                    FastAPI app: GET /, POST /check
lotguard/models.py        LabelRead, Verdict, Result (pydantic)
lotguard/nemotron.py      Token Factory client, 2 prompts, image re-encode, JSON parse
lotguard/openfda.py       openFDA drug enforcement search (by lot code + product name)
lotguard/matcher.py       deterministic normalization and verdict rules
lotguard/pipeline.py      read twice -> openFDA -> judge
scripts/make_labels.py    generates the synthetic demo labels in samples/
scripts/run_demo.py       live end-to-end demo over samples/ -> demo/results.json
scripts/smoke_test.py     live Token Factory call check
tests/test_core.py        8 unit tests (verdict logic, JSON parsing) — no network
samples/                  synthetic labels: clear, tilted, blurred, recalled
demo/results.json         output of run_demo.py (live Nemotron + openFDA)
demo/app_runs.json        output of the web app (POST /check) for 3 samples
demo/screenshots/         the web app's result pages (rendered from the live HTML)
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export NEBIUS_API_KEY=...                            # PowerShell: $env:NEBIUS_API_KEY="..."

python scripts/make_labels.py    # optional: regenerate the synthetic demo labels
pytest -q                        # 8 unit tests, no network and no key needed
python scripts/run_demo.py       # live: Nemotron 3.5 Super VL x2 + openFDA -> demo/results.json
uvicorn app:app --reload         # open http://127.0.0.1:8000
```

`scripts/smoke_test.py [image]` makes a single live Token Factory call and prints the two reads.

## Live demo results (2026-12-23)

`python scripts/run_demo.py` — `nvidia/Nemotron-3.5-Super-VL` via Nebius Token Factory plus the
live openFDA API:

| Sample | Label read (product / lot) | Verdict | Records returned |
| --- | --- | --- | --- |
| `recalled.png` | Cefdinir 300 mg Capsules / `N24131X1` | **MATCH** | `D-0225-2027` — Class II, Ongoing, "CGMP Deviations" |
| `clear.png` | Examplol 200 mg / `DEMO4821` | NO_RECORD | — |
| `tilted.png` (7° rotation) | Examplol 200 mg / `DEMO4821` | NO_RECORD | — |
| `blurred.png` (Gaussian blur 7) | Exampleol 200 mg / `DEMO4821` | NO_RECORD | — |

The `recalled.png` match: openFDA `recall_number D-0225-2027`, product *"Cefdinir 300MG,
capsules, 20-count bottle (NDC 67296-1216-2)…"*, `code_info "Lot N24131X1 (Exp. 11/30/2026)"`,
reason *"CGMP Deviations"*. All sample images are **synthetic labels** made by
`scripts/make_labels.py` and printed with "SYNTHETIC DEMO LABEL - NOT A REAL PRODUCT";
`recalled.png` copies the product name and lot text from the public openFDA record so the
demo can show a MATCH.

Web app runs (`POST /check` on the local uvicorn server, same pipeline — see `demo/app_runs.json`):

| Sample | Verdict | Time |
| --- | --- | --- |
| `recalled.png` | MATCH — record `D-0225-2027` | 6.0 s |
| `clear.png` | NO_RECORD | 15.5 s |
| `blurred.png` | UNREADABLE — the two reads disagreed on the lot code (`DEMO48021`) | 20.9 s |

**Blur note (a known limit):** on the heavily blurred sample the vision model is not
reliable. In the `run_demo.py` run both reads agreed on a misread product name ("Exampleol"),
giving `NO_RECORD`; in the web-app run the two reads disagreed on the lot code, giving
`UNREADABLE`. A `NO_RECORD` is never a safety clearance, and a blurry photo should be
retaken. **Accuracy on a large, real-world photo set has not been measured.**

## Testing instructions for judges

LotGuard is a local Python app (there is no hosted server). To test it:

1. Clone this repository: `git clone https://github.com/InventorINTP/lotguard.git`
2. `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
3. `export NEBIUS_API_KEY=<your Nebius Token Factory API key>`
4. `pytest -q` → `8 passed` (no network needed)
5. `python scripts/run_demo.py` → live run on the four sample images (about 30 s)
6. `uvicorn app:app` → open `http://127.0.0.1:8000`, choose `samples/recalled.png`, press
   **Check** → `MATCH` with record `D-0225-2027`; try `samples/clear.png` → `NO_RECORD`.

## Privacy and safety

- Photos are re-encoded to JPEG and **EXIF metadata (including GPS) is dropped** before the
  image leaves the machine (`nemotron.data_url`).
- Do not upload labels showing personal information.
- openFDA says not to rely on its data for medical decisions. **LotGuard is not medical advice.**
- Covers **US drug enforcement reports only** (openFDA `drug/enforcement.json`).
- Lot ranges and "all lots" wording are not interpreted — those records go to `REVIEW` for a
  human to compare.
- A failure (exception, missing key, API error) returns "Check failed … No verdict."; an
  error is never converted into a verdict.
- `NO_RECORD` never means "safe".

## Limitations

- Only openFDA *drug enforcement* (recall) reports; no device, food, or non-US recall data.
- `product_description` is matched by an exact openFDA phrase query plus a word-subset check;
  unusual names or misspellings will fall back to `NO_RECORD` rather than `REVIEW`.
- Handwriting, curved bottles, glare and very small print are not handled specially.
- Accuracy has only been checked on the synthetic samples above.

## License

MIT — see [LICENSE](LICENSE).
