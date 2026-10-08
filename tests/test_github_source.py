import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build_boardset as bb  # noqa: E402


def test_repo_license(tmp_path):
    (tmp_path / "LICENSE").write_text("MIT License\n\nPermission is hereby granted, free of charge, to any person")
    assert bb.repo_license(tmp_path) == "MIT"
    (tmp_path / "LICENSE").write_text("nothing recognisable")
    assert bb.repo_license(tmp_path) is None
