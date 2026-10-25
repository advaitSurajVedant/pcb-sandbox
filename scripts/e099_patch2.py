from pathlib import Path
p = Path("router/fr_keepout/ripup.py"); t = p.read_text()
t = t.replace("kept_hist[-2:].count(True) > 0", "_recent_kept(info)")
t = t.replace("    kept_hist: list = []  # per target: was a try kept\n", "")
t = t.replace("\ndef ripup(", '''
def _recent_kept(info: dict) -> bool:
    """E099: did one of the last two targets get a kept try."""
    return any(a.get("kept") or any(isinstance(x, dict) and x.get("kept") for x in a.get("tries", []))
               for a in info["attempts"][-2:])


def ripup(''', 1)
p.write_text(t)
