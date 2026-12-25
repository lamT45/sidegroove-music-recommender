from pathlib import Path
import json

root = Path(__file__).resolve().parent
page = (root / "template.html").read_text(encoding="utf-8")
for name in ("catalog", "model"):
    page = page.replace(name.upper()+"_PLACEHOLDER", (root / (name+".json")).read_text(encoding="utf-8"))
(root / "demo.html").write_text(page, encoding="utf-8")
