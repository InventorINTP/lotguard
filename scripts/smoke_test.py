"""Live check of the Token Factory + Nemotron integration. Needs NEBIUS_API_KEY."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lotguard import nemotron  # noqa: E402

client = nemotron.make_client()
ids = [m.id for m in client.models.list().data]
print("Nemotron models:", [i for i in ids if "nemotron" in i.lower()])
path = sys.argv[1] if len(sys.argv) > 1 else "samples/clear.png"
for read in nemotron.read_twice(client, Path(path).read_bytes()):
    print(read.model_dump())
