from enum import Enum
from typing import Optional

from pydantic import BaseModel


class LabelRead(BaseModel):
    """What the vision model read from one photo. Unknown fields stay None."""
    product_name: Optional[str] = None
    ndc: Optional[str] = None
    lot: Optional[str] = None
    expiry: Optional[str] = None
    lot_evidence: Optional[str] = None  # label text around the lot, verbatim


class Verdict(str, Enum):
    MATCH = "MATCH"            # product and lot both appear in a recall record
    REVIEW = "REVIEW"          # a human must compare label and record
    NO_RECORD = "NO_RECORD"    # nothing found; this does NOT mean "safe"
    UNREADABLE = "UNREADABLE"  # retake the photo


class Result(BaseModel):
    verdict: Verdict
    reason: str
    read: LabelRead
    records: list[dict] = []
