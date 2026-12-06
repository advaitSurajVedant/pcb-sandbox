from router import passlog

L = ["x no stamp",
     "2026-12-05 23:12:10.992 INFO a",
     "2026-12-05 23:12:12.176 INFO [c] Auto-routing pass #1 on board 'b' was completed in 1.14 seconds with score 9.0 (4 unrouted and 0 violations), using 0",
     "cont"]


def test_convert():
    t0 = passlog.line_t(L[1]) - 10
    raw, rows = passlog.convert(L, t0, "f")
    assert raw[0].startswith("[      ?s]")
    assert raw[1].startswith("[   10.0s]")
    assert rows == [{"file": "f", "pass": 1, "unrouted": 4, "t_s": 11.18}]
    assert raw[3].startswith("[   11.2s]")


def test_write(tmp_path):
    (tmp_path / "fr-work").mkdir()
    (tmp_path / "fr-work" / "freerouting.log").write_text("\n".join(L))
    assert passlog.write(tmp_path, passlog.line_t(L[1]) - 10) == 1
    assert (tmp_path / "fr_raw.log").read_text().startswith("# fr-work/freerouting.log")
