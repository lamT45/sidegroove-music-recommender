from pathlib import Path
import json
import base64

root = Path(__file__).resolve().parent
page = (root / "template.html").read_text(encoding="utf-8")
start = page.index("<!-- REDIRECT_START -->")
end = page.index("<!-- REDIRECT_END -->", start) + len("<!-- REDIRECT_END -->")
page = page[:start] + page[end:]
for name in ("catalog", "model"):
    page = page.replace(name.upper()+"_PLACEHOLDER", (root / (name+".json")).read_text(encoding="utf-8"))
catalog = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
audio = {t["id"]: "data:audio/mpeg;base64," + base64.b64encode(
    (root / "audio" / (t["id"]+".mp3")).read_bytes()).decode("ascii") for t in catalog}
page = page.replace("AUDIO_PLACEHOLDER", json.dumps(audio, separators=(",", ":")))
(root / "demo.html").write_text(page, encoding="utf-8")
