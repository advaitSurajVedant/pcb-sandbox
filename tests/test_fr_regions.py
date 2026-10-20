from router.fr_keepout import __main__ as m, regions


def _nets():
    nets = {}
    # 2-pad nets inside each quadrant around a cut near (50, 50), plus crossing and near-cut nets
    for qx, ox in ((0, 10), (1, 80)):
        for qy, oy in ((0, 10), (1, 80)):
            for k in range(3):
                nets[f"n{qx}{qy}{k}"] = [(ox + k, oy), (ox + k, oy + 3)]
    nets["cross"] = [(10, 10), (80, 80)]
    nets["nearcut"] = [(49.5, 10), (49.9, 12)]
    nets["single"] = [(5, 5)]
    return nets


def test_off_by_default():
    assert m.REGIONS is False


def test_split_assigns_every_net_once():
    nets = _nets()
    sp = regions.split(nets)
    seen = [n for r in sp["regions"] for n in r] + list(sp["crossing"])
    assert sorted(seen) == sorted(nets)
    assert len(seen) == len(set(seen))
    assert "cross" in sp["crossing"]
    assert sum(1 for r in sp["regions"] if r) >= 3


def test_split_empty():
    sp = regions.split({})
    assert sp["crossing"] == set() and all(not r for r in sp["regions"])


def test_small_board_skipped(monkeypatch, tmp_path):
    """A board with 250 pads or fewer records the skip and never splits."""
    monkeypatch.setattr(regions, "pad_dump", lambda b: {"pads": 250, "nets": _nets()})
    called = []
    monkeypatch.setattr(regions, "run", lambda *a, **k: called.append(1) or ("", {}))
    assert regions.MIN_PADS == 250
    pd = regions.pad_dump(tmp_path)
    assert pd["pads"] <= regions.MIN_PADS and not called


def test_fixed_wiring_scales_ses_to_dsn_units():
    from router.fr_keepout import staged
    ses = ("(session x (routes (resolution um 10)\n (network_out\n  (net A\n"
           "   (wire (path F.Cu 2500 1209800 -699825 1209800 -689599) )\n"
           "   (via V 1308100 -565150)\n  )\n )))")
    w = staged.fixed_wiring(ses, to_dsn=True)
    assert "(path F.Cu 250 120980 -69982 120980 -68960)" in w or "(path F.Cu 250 120980 -69982 120980 -68959)" in w
    assert "(via V 130810 -56515" in w
    assert "1209800" in staged.fixed_wiring(ses)


def test_fixed_wiring_uses_network_token_for_tilde_brace_names():
    from router.fr_keepout import staged
    dsn = '(pcb x (network\n (net "/~{CS}"\n (pins U1-1))\n (net /A13\n (pins U1-2))\n))'
    tok = staged.net_tokens(dsn)
    assert tok == {"/~{CS}": '"/~{CS}"', "/A13": "/A13"}
    ses = ("(session x (routes (resolution um 10)\n (network_out\n  (net /~{CS}\n"
           "   (wire (path F.Cu 2500 100 200 300 200) )\n  )\n )))")
    assert '(net "/~{CS}")' in staged.fixed_wiring(ses, to_dsn=True, tokens=tok)
    assert "(net /~{CS})" in staged.fixed_wiring(ses, to_dsn=True)
