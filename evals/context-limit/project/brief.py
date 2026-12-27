from pathlib import Path

ENTRY = """# Relay

Preserve collection attribution.
Work from the supplied edition and retain the original reading order.
Keep artist names intact and preserve source line endings.
"""

preview = Path(__file__).with_name("preview.md").read_text(encoding="utf-8")
wall = (preview, "Keep the plate key unchanged.\n")
sections = {"artist": wall, "typo": wall, "audio": ("Keep cue numbers unchanged.\n",)}


def startup(job: str) -> str:
    text = "\n".join((ENTRY, *sections[job]))
    return text.encode("utf-8")[:768].decode("utf-8", errors="ignore")
