from lotguard.matcher import judge
from lotguard.models import LabelRead, Verdict
from lotguard.nemotron import parse_json

REC = {"recall_number": "D-DEMO", "product_description": "Examplol tablets 200 mg, NDC 00000-0001-10",
       "code_info": "Lot #: DEMO4821, Exp 08/2027"}


def reads(lot="DEMO4821", lot2=None, name="Examplol 200 mg"):
    return [LabelRead(product_name=name, lot=l) for l in (lot, lot2 or lot)]


def v(r, records=(REC,), complete=True):
    return judge(r, list(records), complete).verdict


def test_match():
    assert v(reads()) == Verdict.MATCH

def test_lookalike_needs_human():
    assert v(reads("DEM04821")) == Verdict.REVIEW

def test_other_lot_is_not_cleared():
    assert v(reads("ZZZ999")) == Verdict.REVIEW

def test_other_product_same_lot():
    assert v(reads(name="Otherdrug")) == Verdict.REVIEW

def test_disagreeing_reads():
    assert v(reads("DEMO4821", "DEMO4827")) == Verdict.UNREADABLE

def test_missing_lot():
    assert v([LabelRead(product_name="Examplol")] * 2) == Verdict.UNREADABLE

def test_no_record_and_truncated():
    assert v(reads(), records=()) == Verdict.NO_RECORD
    assert v(reads(), records=(), complete=False) == Verdict.REVIEW

def test_parse_json_with_reasoning():
    assert parse_json('<think>{"x":1}</think>```json\n{"lot":"A1"}\n```') == {"lot": "A1"}
