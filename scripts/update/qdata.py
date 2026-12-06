"""Read/write the content data embedded in index.html between /*DATA-START*/ and /*DATA-END*/."""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAGE = ROOT / "index.html"
RX = re.compile(r"(/\*DATA-START\*/)(.*?)(/\*DATA-END\*/)", re.S)


def load(path=PAGE):
    m = RX.search(path.read_text(encoding="utf-8"))
    if not m:
        raise SystemExit("index.html has no /*DATA-START*/ ... /*DATA-END*/ block")
    return json.loads(m.group(2))


def save(data, path=PAGE):
    txt = path.read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False, indent=1)
    blob = blob.replace("</", "<\\/")  # never let data close the <script> tag
    path.write_text(RX.sub(lambda m: m.group(1) + blob + m.group(3), txt, count=1), encoding="utf-8")
