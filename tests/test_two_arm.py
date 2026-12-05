from router.fr_keepout import two_arm


def test_two_arm_keeps_info_logs_boards(tmp_path):
    inp = tmp_path / "in.kicad_pcb"
    inp.write_text("x")
    out = tmp_path / "o" / "routed.kicad_pcb"
    out.parent.mkdir()
    scores = {"via=": {"shorts": 0, "opens": 5, "errors": 1}, "via=25": {"shorts": 0, "opens": 3, "errors": 2}}
    scorer = lambda i, o: scores[o.read_text().split()[1]]
    mods = {"A": "tests.fake_arm", "B": "tests.fake_arm"}
    info = two_arm.run(str(inp), str(out), 20.0, 0, [], tag="t", extra_env={"PCB_STAGES": "1"}, mods=mods, scorer=scorer)
    e = info["e565"]
    assert e["picked"] == "B" and "via=25" in out.read_text()
    assert e["A"]["info"]["arm_via"] == "" and e["B"]["info"]["arm_via"] == "25"
    assert e["A"]["runtime_s"] < e["B"]["runtime_s"]
    assert e["A"]["info"]["stages_env"] == "1"
    for arm in "AB":
        k = out.parent / "arms" / arm
        assert (k / "stdout.txt").is_file() and (k / "stderr.txt").is_file() and (k / ("arm_%s.kicad_pcb" % arm)).is_file()
    assert (out.parent / "stages" / "01-x.kicad_pcb").is_file()
