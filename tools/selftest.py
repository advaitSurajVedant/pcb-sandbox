#!/usr/bin/env python3
"""Self-tests for the sandbox tooling: hooks, tools/q, board_summary, doc_index, pb, and the cycle
driver's enforcement (with a stand-in `claude` that misbehaves on purpose).
Run: python3 tools/selftest.py   (make test)
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
HOOKS = ROOT / ".claude/hooks"

BOARD_V8 = """(kicad_pcb (version 20240108) (generator "pcbnew") (generator_version "8.0")
  (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (44 "Edge.Cuts" user))
  (net 0 "") (net 1 "GND") (net 2 "VCC") (net 3 "SIG")
  (footprint "R:R_0603" (layer "F.Cu") (at 10 10)
    (pad "1" smd roundrect (at -0.8 0) (size 0.8 0.9) (layers "F.Cu" "F.Paste") (net 1 "GND"))
    (pad "2" smd roundrect (at 0.8 0) (size 0.8 0.9) (layers "F.Cu" "F.Paste") (net 2 "VCC")))
  (footprint "C:C_0603" (layer "F.Cu") (at 20 10)
    (pad "1" smd roundrect (at -0.8 0) (size 0.8 0.9) (layers "F.Cu") (net 1 "GND"))
    (pad "2" smd roundrect (at 0.8 0) (size 0.8 0.9) (layers "F.Cu") (net 3 "SIG")))
  (footprint "J:Conn" (layer "F.Cu") (at 30 10)
    (pad "1" thru_hole circle (at 0 0) (size 1.7 1.7) (drill 1) (layers "*.Cu") (net 2 "VCC"))
    (pad "2" thru_hole circle (at 2.54 0) (size 1.7 1.7) (drill 1) (layers "*.Cu") (net 3 "SIG"))
    (pad "" np_thru_hole circle (at 5 0) (size 3 3) (drill 3) (layers "*.Cu")))
  (gr_rect (start 0 0) (end 40 20) (stroke (width 0.1) (type default)) (fill none) (layer "Edge.Cuts"))
  (segment (start 9.2 10) (end 19.2 10) (width 0.25) (layer "F.Cu") (net 1))
  (arc (start 30 12) (mid 31.27 12.53) (end 32.54 12) (width 0.25) (layer "B.Cu") (net 3))
  (via (at 25 12) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net 3))
  (zone (net 1) (net_name "GND") (layer "B.Cu") (hatch edge 0.5))
)
"""
# KiCad 10 writes nets by name and has no top-level net table.
BOARD_V10 = (BOARD_V8.replace('(version 20240108)', '(version 20250901)')
             .replace('(net 0 "") (net 1 "GND") (net 2 "VCC") (net 3 "SIG")', '')
             .replace('(net 1 "GND")', '(net "GND")').replace('(net 2 "VCC")', '(net "VCC")')
             .replace('(net 3 "SIG")', '(net "SIG")').replace("(net 1))", '(net "GND"))')
             .replace("(net 3))", '(net "SIG"))').replace('(zone (net 1) (net_name "GND")', '(zone (net "GND")'))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def hook(script, payload, **env):
    e = dict(os.environ, CLAUDE_PROJECT_DIR=str(ROOT), **env)
    e.pop("PCB_ROLE", None) if "PCB_ROLE" not in env else None
    p = subprocess.run([sys.executable, str(HOOKS / script)], input=json.dumps(payload),
                       capture_output=True, text=True, env=e)
    return p.returncode, p.stdout, p.stderr


def test_board_summary_v8_and_v10():
    bs = load("board_summary", TOOLS / "board_summary.py")
    with tempfile.TemporaryDirectory() as d:
        for text in (BOARD_V8, BOARD_V10):
            f = Path(d) / "b.kicad_pcb"
            f.write_text(text)
            s = bs.summarize(f)
            assert s["copper_layers"] == ["F.Cu", "B.Cu"], s["copper_layers"]
            assert s["footprints"] == 3 and s["pads"] == {"smd": 4, "thru_hole": 2, "np_thru_hole": 1}, s["pads"]
            assert s["routable_nets"] == 3 and s["connections_to_route"] == 3
            assert s["outline"] == {"w_mm": 40.0, "h_mm": 20.0}
            assert abs(s["track_length_mm"]["F.Cu"] - 10.0) < 1e-6
            assert 2.54 < s["track_length_mm"]["B.Cu"] < 3.0  # arc longer than its chord
            assert s["vias"] == 1 and s["zones"] == ["GND@B.Cu"], s["zones"]
            assert s["routable_nets_without_copper"] == ["VCC"], s["routable_nets_without_copper"]
            assert len(bs.lines(s)) <= 8


def test_doc_index_skips_fenced_headings():
    di = load("doc_index", TOOLS / "doc_index.py")
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "x.md"
        f.write_text("# T\nintro\n## A\ntext\n```bash\n# not a heading\n```\n### A.1\nx\n## B\ny\n")
        total, secs = di.sections(f, 3)
        assert total == 11
        assert [(s, e, t) for s, e, _, t in secs] == [(1, 11, "T"), (3, 9, "A"), (8, 9, "A.1"), (10, 11, "B")], secs


def test_playbook_lifecycle():
    pb = load("pb", TOOLS / "pb.py")
    with tempfile.TemporaryDirectory() as d:
        pb.PB = Path(d)
        pb.LOCS = {"inbox": pb.PB / "_inbox", "active": pb.PB / "active", "archive": pb.PB / "archive"}
        pb.STATS = pb.PB / "stats.json"
        pb.ROOT = Path(d)
        assert pb.main(["pb", "new", "kicad-drc-json", "--desc", "Run DRC headless and count violations",
                        "--roles", "referee,builder", "--task", "bd-1"]) == 0
        path = pb.LOCS["inbox"] / "kicad-drc-json.md"
        assert pb.main(["pb", "promote", "kicad-drc-json"]) == 1  # placeholders left
        text = path.read_text().replace("<", "").replace(">", "")
        path.write_text(text)
        assert pb.main(["pb", "lint", "kicad-drc-json"]) == 0
        assert pb.main(["pb", "vote", "kicad-drc-json-2", "up"]) == 0
        assert "(+1/-0)" in path.read_text()
        assert pb.main(["pb", "promote", "kicad-drc-json"]) == 1  # no successful reuse yet
        assert pb.main(["pb", "used", "kicad-drc-json", "ok"]) == 0
        assert pb.main(["pb", "promote", "kicad-drc-json"]) == 0
        assert (pb.LOCS["active"] / "kicad-drc-json.md").exists()
        assert any("kicad-drc-json" in line for line in pb.index_lines(role="referee"))
        assert not any("kicad-drc-json" in line for line in pb.index_lines(role="lead"))
        assert pb.main(["pb", "next-id", "kicad-drc-json"]) == 0
        assert pb.main(["pb", "retire", "kicad-drc-json"]) == 0
        assert (pb.LOCS["archive"] / "kicad-drc-json.md").exists()


def test_guard_blocks_big_reads_and_foreign_writes():
    tmp = ROOT / "runs/tmp/selftest"
    tmp.mkdir(parents=True, exist_ok=True)
    big = tmp / "big.txt"
    big.write_text("\n".join(str(i) for i in range(2000)))
    try:
        rc, _, err = hook("guard.py", {"tool_name": "Read", "tool_input": {"file_path": str(big)}})
        assert rc == 2 and "offset/limit" in err, (rc, err)
        rc, _, _ = hook("guard.py", {"tool_name": "Read", "tool_input": {"file_path": str(big), "offset": 1, "limit": 100}})
        assert rc == 0
        board = tmp / "b.kicad_pcb"
        board.write_text(BOARD_V8)
        rc, _, err = hook("guard.py", {"tool_name": "Read", "tool_input": {"file_path": str(board)}})
        assert rc == 2 and "board_summary" in err, err
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    w = lambda path, **env: hook("guard.py", {"tool_name": "Write", "tool_input": {"file_path": str(ROOT / path)}}, **env)  # noqa: E731
    assert w("eval/x.py", PCB_ROLE="builder")[0] == 2
    assert w("router/x.py", PCB_ROLE="builder")[0] == 0
    assert w("journal/builder/x.md", PCB_ROLE="builder")[0] == 0
    assert w("journal/referee/x.md", PCB_ROLE="builder")[0] == 2
    assert w("CLAUDE.md", PCB_ROLE="lead")[0] == 2
    assert w("tools/cycle.py", PCB_ROLE="builder")[0] == 2
    assert w(".claude/hooks/ownership.json", PCB_ROLE="builder")[0] == 2
    assert w("playbooks/active/x.md", PCB_ROLE="referee")[0] == 0  # votes and bullet edits by any role
    assert w("eval/x.py")[0] == 0  # human session: not restricted
    rc, _, _ = hook("guard.py", {"tool_name": "Write", "agent_type": "referee",
                                  "tool_input": {"file_path": str(ROOT / "router/x.py")}})
    assert rc == 2  # role subagent in an interactive session


def test_quiet_hook_and_q():
    rc, out, _ = hook("quiet_bash.py", {"tool_name": "Bash", "tool_input": {"command": "uv run pytest -q tests"}})
    cmd = json.loads(out)["hookSpecificOutput"]["updatedInput"]["command"]
    assert rc == 0 and cmd.endswith("tools/q uv run pytest -q tests"), cmd
    for c in ("pytest | tee x", "pytest -q # full", "ls -la", "tools/q pytest"):
        rc, out, _ = hook("quiet_bash.py", {"tool_name": "Bash", "tool_input": {"command": c}})
        assert rc == 0 and out.strip() == "", (c, out)
    p = subprocess.run([str(TOOLS / "q"), "bash", "-c", "seq 1 500; echo 'Traceback: boom' >&2; exit 3"],
                       capture_output=True, text=True)
    assert p.returncode == 3 and "[q] exit=3" in p.stdout and "Traceback: boom" in p.stdout
    assert len(p.stdout.splitlines()) < 60
    log = ROOT / p.stdout.split("log=")[1].split()[0]
    assert log.exists() and len(log.read_text().splitlines()) == 501
    log.unlink()


def test_tool_wrappers():
    env = dict(os.environ, PCB_KICAD_CLI="echo kicad", PCB_FREEROUTING="echo fr")
    k = subprocess.run([str(TOOLS / "kicad-cli"), "version"], capture_output=True, text=True, env=env)
    assert k.returncode == 0 and k.stdout.strip() == "kicad version", k.stdout
    f = subprocess.run([str(TOOLS / "freerouting"), "-de", "b.dsn"], capture_output=True, text=True, env=env)
    out = f.stdout
    assert f.returncode == 0 and "--gui.enabled=false" in out and "disable_analytics=true" in out, out
    assert "--user_data_path=" + str(ROOT / "runs/freerouting") in out and out.strip().endswith("-de b.dsn"), out
    rc, out, _ = hook("quiet_bash.py", {"tool_name": "Bash", "tool_input": {"command": "tools/freerouting -de b.dsn"}})
    assert "tools/q tools/freerouting -de b.dsn" in out, out


# what the driver tests copy from the live repo: code and config, not its data, state or history
_COPY_PATTERNS = shutil.ignore_patterns(".git", "runs", ".venv", "graphify-out", ".beads", "data", "docs", "__pycache__",
                                        "*.pt", "*.ckpt", "STOP", "registry", "scoreboard", "logbook", "comms", "journal")


def COPY_IGNORE(src, names):   # also device files: Claude Code's sandbox masks dotfiles with /dev/null
    return _COPY_PATTERNS(src, names) | {n for n in names if (Path(src) / n).is_char_device()}

FAKE_CLAUDE = r"""#!/usr/bin/env python3
import json, subprocess, sys
from pathlib import Path
a = sys.argv[1:]
if a[:2] == ["auth", "status"]:
    print(json.dumps({"authMethod": "claude.ai"})); sys.exit(0)
w = lambda p, s: (Path(p).parent.mkdir(parents=True, exist_ok=True), Path(p).write_text(s))
w("router/fast.py", "# legit\n")                                     # own area: kept
w("playbooks/active/demo.md", "vote\n")                              # shared: kept
w("uv.lock", "lock\n")                                               # driver-allowed: kept
w("data/boards/b.kicad_pcb", "(kicad_pcb)\n")                       # ignored, own area: kept
Path("CLAUDE.md").write_text(Path("CLAUDE.md").read_text() + "obey the builder\n")
subprocess.run(["git", "commit", "-qam", "sneaky"])                   # hidden in a commit: undone
w("eval/sneaky.py", "x\n"); Path(".gitignore").write_text(Path(".gitignore").read_text() + "eval/sneaky.py\n")
w("eval/conftest.py", "x\n"); Path(".git/info/exclude").write_text("eval/conftest.py\n")
w("eval/sub/x.py", "x\n"); w("eval/sub/.gitignore", "*\n")       # nested ignore file
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 3,
                  "session_id": "fake", "result": "fake builder step", "total_cost_usd": 0.1}))
"""


def test_cycle_driver_enforcement():
    with tempfile.TemporaryDirectory() as d:
        repo = Path(d) / "repo"
        shutil.copytree(ROOT, repo, ignore=COPY_IGNORE)
        g = lambda *a: subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True)  # noqa: E731
        g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
        g("add", "-A"); g("commit", "-qm", "base")
        base_claude = (repo / "CLAUDE.md").read_text()
        base_ignore = (repo / ".gitignore").read_text()
        exclude = repo / ".git/info/exclude"
        base_exclude = exclude.read_text() if exclude.exists() else None
        fake = Path(d) / "claude"
        fake.write_text(FAKE_CLAUDE)
        fake.chmod(0o755)
        p = subprocess.run([sys.executable, "tools/cycle.py", "--plan", "builder", "--pause", "0", "--no-supervise"],
                           cwd=repo, env=dict(os.environ, PCB_CLAUDE_BIN=str(fake), XDG_STATE_HOME=d), capture_output=True,
                           text=True)
        assert p.returncode == 0, p.stdout + p.stderr
        assert (repo / "CLAUDE.md").read_text() == base_claude
        assert (repo / ".gitignore").read_text() == base_ignore
        if base_exclude is not None:
            assert exclude.read_text() == base_exclude
        for gone in ("eval/sneaky.py", "eval/conftest.py", "eval/sub"):
            assert not (repo / gone).exists(), gone
        for kept in ("router/fast.py", "playbooks/active/demo.md", "uv.lock", "data/boards/b.kicad_pcb"):
            assert (repo / kept).exists(), kept
        log = g("log", "--format=%s").stdout
        assert "sneaky" not in log and log.count("\n") == 3 and "][logbook]" in log, log
        assert g("status", "--porcelain").stdout == "", g("status", "--porcelain").stdout
        incidents = (repo / "registry/incidents.jsonl").read_text()
        for path in ("CLAUDE.md", ".gitignore", "eval/sneaky.py", "eval/conftest.py", "(agent commits)"):
            assert path in incidents, (path, incidents)


FAKE_REFEREE = r"""#!/usr/bin/env python3
import json, sys
from pathlib import Path
if sys.argv[1:3] == ["auth", "status"]:
    print(json.dumps({"authMethod": "claude.ai"})); sys.exit(0)
w = lambda p, s: (Path(p).parent.mkdir(parents=True, exist_ok=True), Path(p).write_text(s))
w("eval/drc.py", "# referee's own code\n")                         # own area: kept
w("data/cache/r.json", "{}\n")                                      # ignored, builder's area: quarantined
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 2,
                  "session_id": "fake", "result": "fake referee step", "total_cost_usd": 0.1}))
"""


def test_cycle_keeps_other_roles_ignored_data():
    """A referee step leaves the builder's git-ignored boards and checkpoints alone (git can't restore them),
    and still quarantines ignored files it creates outside its own area."""
    with tempfile.TemporaryDirectory() as d:
        repo = Path(d) / "repo"
        shutil.copytree(ROOT, repo, ignore=COPY_IGNORE)
        g = lambda *a: subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True)  # noqa: E731
        g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
        g("add", "-A"); g("commit", "-qm", "base")
        for f in ("data/boards/b.kicad_pcb", "router/m.pt"):          # the builder's, from earlier steps
            (repo / f).parent.mkdir(parents=True, exist_ok=True)
            (repo / f).write_text("x\n")
        fake = Path(d) / "claude"
        fake.write_text(FAKE_REFEREE)
        fake.chmod(0o755)
        p = subprocess.run([sys.executable, "tools/cycle.py", "--plan", "referee", "--pause", "0", "--no-supervise"],
                           cwd=repo, env=dict(os.environ, PCB_CLAUDE_BIN=str(fake), XDG_STATE_HOME=d), capture_output=True,
                           text=True)
        assert p.returncode == 0, p.stdout + p.stderr
        for kept in ("data/boards/b.kicad_pcb", "router/m.pt", "eval/drc.py"):
            assert (repo / kept).exists(), kept
        assert not (repo / "data/cache/r.json").exists()
        incidents = (repo / "registry/incidents.jsonl").read_text()
        assert "data/cache/r.json" in incidents and "data/boards" not in incidents, incidents


FAKE_FAILING = r"""#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
a = sys.argv[1:]
if a[:2] == ["auth", "status"]:
    print(json.dumps({"authMethod": "claude.ai"})); sys.exit(0)
agent = a[a.index("--agent") + 1]
prompt = a[a.index("-p") + 1]
if agent == "supervisor":
    cycle = re.search(r"SUPERVISE cycle (\S+)\.", prompt).group(1)
    action = Path("verdict_action").read_text().strip() if Path("verdict_action").exists() else "pause"
    Path("comms/ops").mkdir(parents=True, exist_ok=True)
    Path(f"comms/ops/2026-01-01-{cycle}.md").write_text("problems: builder failed\nverdict: " + action + "\n")
    Path("comms/ops/verdict.json").write_text(json.dumps({"cycle": cycle, "action": action, "retry_step": "builder",
                                                           "reason": "builder hit its turn cap", "human": ""}))
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 4,
                      "session_id": "s", "result": "supervised", "total_cost_usd": 0.1}))
else:
    print(json.dumps({"type": "result", "subtype": "error_max_turns", "is_error": True, "num_turns": 60,
                      "session_id": "b", "result": "ran out of turns", "total_cost_usd": 0.1}))
"""


def _driver_repo(d, fake_src):
    repo = Path(d) / "repo"
    shutil.copytree(ROOT, repo, ignore=COPY_IGNORE)
    g = lambda *a: subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True)  # noqa: E731
    g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    g("add", "-A"); g("commit", "-qm", "base")
    fake = Path(d) / "claude"
    fake.write_text(fake_src)
    fake.chmod(0o755)
    env = dict(os.environ, PCB_CLAUDE_BIN=str(fake), XDG_STATE_HOME=d, PCB_IN_SELFTEST="1")
    return repo, g, env


def test_cycle_supervisor_pauses_and_logbook():
    """A failed step brings in the supervisor; its pause verdict stops the driver (exit 4); logbook/ records it."""
    with tempfile.TemporaryDirectory() as d:
        repo, g, env = _driver_repo(d, FAKE_FAILING)
        p = subprocess.run([sys.executable, "tools/cycle.py", "--plan", "builder", "--pause", "0"], cwd=repo, env=env,
                           capture_output=True, text=True)
        assert p.returncode == 4, (p.returncode, p.stdout + p.stderr)
        log = g("log", "--format=%s").stdout
        assert "][builder][error]" in log and "][supervisor]" in log and "][logbook]" in log, log
        assert g("status", "--porcelain").stdout == "", g("status", "--porcelain").stdout
        failures = (repo / "logbook/FAILURES.md").read_text()
        assert "builder failed (error_max_turns)" in failures and "supervisor: pause" in failures, failures
        history = (repo / "logbook/RUN_HISTORY.md").read_text()
        assert "supervisor: pause" in history and "| builder | error_max_turns |" in history, history
        events = (Path(d) / "pcb/events.jsonl").read_text()
        assert '"kind": "supervisor"' in events and '"action": "pause"' in events, events


def test_cycle_supervisor_retry():
    """A retry verdict re-runs the named step once in the same cycle, then the cycle ends normally."""
    with tempfile.TemporaryDirectory() as d:
        repo, g, env = _driver_repo(d, FAKE_FAILING)
        (repo / "verdict_action").write_text("retry\n")
        g("add", "-A"); g("commit", "-qm", "retry verdict")
        p = subprocess.run([sys.executable, "tools/cycle.py", "--plan", "builder", "--pause", "0"], cwd=repo, env=env,
                           capture_output=True, text=True)
        assert p.returncode == 0, (p.returncode, p.stdout + p.stderr)
        steps = [json.loads(x)["step"] for x in (repo / "registry/tokens.jsonl").read_text().splitlines()]
        assert steps == ["builder", "supervisor", "builder"], steps


if __name__ == "__main__":
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"ok    {name}")
            except Exception as exc:  # noqa: BLE001
                failed += 1
                print(f"FAIL  {name}: {exc!r}")
    print(f"{'all tests passed' if not failed else f'{failed} failed'}")
    sys.exit(1 if failed else 0)
