from . import matcher, nemotron, openfda
from .models import Result


def check(raw: bytes) -> Result:
    reads = nemotron.read_twice(nemotron.make_client(), raw)
    records, complete = [], True
    if matcher.agree(reads) and reads[0].product_name:
        records, complete = openfda.search(reads[0].product_name, reads[0].lot)
    return matcher.judge(reads, records, complete)
