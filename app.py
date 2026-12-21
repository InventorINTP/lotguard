from html import escape

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse

from lotguard.pipeline import check

app = FastAPI(title="LotGuard")
MAX_BYTES = 8 * 1024 * 1024

PAGE = """<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>LotGuard</title>
<style>body{{font:16px system-ui;max-width:640px;margin:2rem auto;padding:0 1rem}}
.v{{font-size:1.6rem;font-weight:700}}pre{{white-space:pre-wrap;background:#f4f4f4;padding:.75rem}}</style>
<h1>LotGuard</h1><p>Check a package photo against FDA recall records.
Do not upload labels showing personal information. Not medical advice.</p>
<form method="post" action="/check" enctype="multipart/form-data">
<input type="file" name="photo" accept="image/*" required> <button>Check</button></form>{body}"""


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE.format(body="")


@app.post("/check", response_class=HTMLResponse)
def run(photo: UploadFile = File(...)):
    raw = photo.file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        return PAGE.format(body="<p>Image too large (8 MB max).</p>")
    try:
        res = check(raw)
    except Exception as e:  # never turn a failure into a verdict
        return PAGE.format(body=f"<p>Check failed ({escape(type(e).__name__)}). No verdict.</p>")
    r = res.read
    body = (f'<p class="v">{res.verdict.value}</p><p>{escape(res.reason)}</p>'
            f"<pre>name: {escape(str(r.product_name))}\nlot: {escape(str(r.lot))}\n"
            f"label text: {escape(str(r.lot_evidence))}</pre>")
    for rec in res.records:
        body += "<pre>" + "\n".join(
            f"{k}: {escape(str(rec.get(k, '')))}" for k in
            ("recall_number", "status", "classification", "product_description",
             "code_info", "reason_for_recall")) + "</pre>"
    return PAGE.format(body=body)
