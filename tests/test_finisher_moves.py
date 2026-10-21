from router.fr_keepout.finisher import finish_line


def test_finish_line_with_moves():
    info = {"before": (0, 5, 8), "after": (0, 1, 8), "added": 3, "batches": [{"n": 4}],
            "bundle_kept": 1, "wire_kept": 0}
    assert finish_line(info, 12.4) == "finisher: opens_in=5 paths=4 bundle_kept=1 wire_kept=0 added=3 errors_out=8 s=12"


def test_bundle_moves_rejected_leaves_board_identical(tmp_path, monkeypatch):
    from router.fr_keepout import bundle_ripup, bundles, finisher, reroute, ripup
    b = tmp_path / "routed.kicad_pcb"
    b.write_bytes(b"(kicad_pcb)")
    monkeypatch.setattr(bundles, "compute_sub", lambda p: {"bundles": []})
    monkeypatch.setattr(bundle_ripup, "bundle_ripup", lambda *a, **k: {"kept": 0, "skipped": "no bundles"})
    monkeypatch.setattr(ripup, "ripup", lambda *a, **k: {"kept": 0})
    monkeypatch.setattr(reroute, "_score", lambda *a, **k: (0, 2, 8))
    info = {}
    finisher.bundle_moves(b, 1e18, info)
    assert b.read_bytes() == b"(kicad_pcb)"
    assert info["bundle_kept"] == 0 and info["wire_kept"] == 0 and info["after"] == (0, 2, 8)


def test_open_first_passed_to_ripup_only_when_asked(tmp_path, monkeypatch):
    from router.fr_keepout import bundle_ripup, bundles, finisher, reroute, ripup
    b = tmp_path / "routed.kicad_pcb"
    b.write_bytes(b"(kicad_pcb)")
    seen = []
    monkeypatch.setattr(bundles, "compute_sub", lambda p: dict(bundles=[]))
    monkeypatch.setattr(bundle_ripup, "bundle_ripup", lambda *a, **k: dict(kept=0))
    monkeypatch.setattr(ripup, "ripup", lambda *a, **k: seen.append(k.get("open_first")) or dict(kept=0))
    monkeypatch.setattr(reroute, "_score", lambda *a, **k: (0, 2, 8))
    finisher.bundle_moves(b, 1e18, {})
    finisher.bundle_moves(b, 1e18, {}, open_first=True)
    assert seen == [False, True]
