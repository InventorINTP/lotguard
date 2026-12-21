"""Deterministic verdicts. The language model never decides a verdict."""
import re

from .models import LabelRead, Result, Verdict

CONFUSABLE = str.maketrans({"O": "0", "I": "1", "L": "1", "S": "5", "B": "8", "Z": "2"})
STOPWORDS = {"tablets", "tablet", "capsules", "capsule", "usp", "mg", "ml", "oral", "the",
             "and", "solution", "injection", "cream", "extra", "strength"}


def norm(code: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", (code or "").upper())


def lot_tokens(text: str) -> set[str]:
    return {norm(t) for t in re.findall(r"[A-Za-z0-9\-]{3,}", text or "")}


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]{3,}", (text or "").lower())) - STOPWORDS


def same_product(read: LabelRead, record: dict) -> bool:
    desc = record.get("product_description", "")
    ndc = re.fullmatch(r"(\d{4,5})-(\d{3,4})(-\d{1,2})?", read.ndc or "")
    if ndc and re.search(rf"(?<!\d){ndc[1]}-{ndc[2]}(?!\d)", desc):
        return True
    name = words(read.product_name)
    return bool(name) and name <= words(desc)


def agree(reads: list[LabelRead]) -> bool:
    lots = {norm(r.lot) for r in reads}
    return len(lots) == 1 and "" not in lots


def judge(reads: list[LabelRead], records: list[dict], complete: bool) -> Result:
    read = reads[0]

    def out(v, reason, recs=()):
        return Result(verdict=v, reason=reason, read=read, records=list(recs))

    if not agree(reads) or not words(read.product_name):
        return out(Verdict.UNREADABLE, "Name or lot unclear, or two reads disagree. Retake the photo.")

    lot = norm(read.lot)
    exact, near, product_only, lot_only = [], [], [], []
    for r in records:
        code = f"{r.get('code_info', '')} {r.get('more_code_info', '')}"
        tokens = lot_tokens(code)
        product = same_product(read, r)
        if lot in tokens:
            (exact if product else lot_only).append(r)
        elif product:
            looks_alike = lot.translate(CONFUSABLE) in {t.translate(CONFUSABLE) for t in tokens}
            (near if looks_alike else product_only).append(r)

    if exact:
        return out(Verdict.MATCH, "Product and lot both appear in an FDA enforcement report.", exact)
    if near:
        return out(Verdict.REVIEW, "A look-alike lot code (O/0, I/1, etc.) is listed. Compare by eye.", near)
    if lot_only:
        return out(Verdict.REVIEW, "Lot code is listed, but the product name differs.", lot_only)
    if product_only:
        return out(Verdict.REVIEW, "This product has recall records; your lot was not found as text. "
                   "Records may use ranges or 'all lots'.", product_only[:5])
    if not complete:
        return out(Verdict.REVIEW, "Too many records to check them all. Search openFDA by hand.")
    return out(Verdict.NO_RECORD, "No matching record found. This does not mean the product is safe.")
