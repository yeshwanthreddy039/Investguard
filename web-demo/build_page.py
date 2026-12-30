"""Builds index.html: inlines config.json and engine.js into index.src.html."""
from pathlib import Path

HERE = Path(__file__).parent
src = (HERE / "index.src.html").read_text(encoding="utf-8")
config = (HERE / "config.json").read_text(encoding="utf-8").replace("</", "<\\/")
engine = (HERE / "engine.js").read_text(encoding="utf-8").replace("</script", "<\\/script")
assert src.count("/*CONFIG*/") == 1 and src.count("/*ENGINE*/") == 1
out = src.replace("/*CONFIG*/", config).replace("/*ENGINE*/", engine)
(HERE / "index.html").write_text(out, encoding="utf-8")
print(f"wrote index.html ({len(out.encode()):,} bytes)")
