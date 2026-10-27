"""Option 6A of comms/rfc/2026-10-10-place-v1-release.md (accepted in 77c5561, the letter confirmed in f2afd0b): the
placement scorer p1 is released beside evaluator e6 and changes nothing that scores a routed board. Every file under
eval/ outside the placement set, PROTOCOL.md, README.md, RELEASES and VERSION has the bytes it had at e6's release
commit (compared by git blob id, the sha1 of the bytes), except the files evaluator e7 changed or added (E7_FILES;
comms/rfc/2026-10-11-pad-model-drill-offset.md, option A): those have exactly the bytes of e7's content, pinned here
by blob id, so the test still fails on any other edit under eval/. The comparison release g1
(comms/rfc/2026-10-11-promote-comparison-release.md) replaces two more files, pinned the same way
(G1_FILES). A later evaluator release changes this test in its own RFC; a later placement release may edit files
of PLACEMENT only. The four track-width suites of e8's rule 4C (eval/suites/w1/: per suite its manifest, each
board's neck file and, on the boards whose rule file the designer's widths change, that rule file; REVIEW
c20261014-132608 R7) are left out of the e6/e7 comparison only through their own pin: the manifests by blob id
(W1_MANIFESTS), every other file by the sha256 its manifest lists; w1_problems names a file not listed, a listed
file missing and a changed byte. Evaluator e9 (eval/PROTOCOL.md section 13; program.md Goal contract, approved
2026-10-14) pins its scoring files (E9_FILES), its reader plumbing (E9_READER_FILES) and its two rule-set suites
(eval/suites/rs/: each manifest by blob id, each board's six overlay files by the sha256 its manifest lists) the
same way."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from eval.baselines import publish

ROOT = Path(__file__).resolve().parents[2]
E6_RELEASE = "cce1b7cd7646cd12916b5f73ea33da4d79d507c1"
PLACEMENT = (  # the placement set, by name: what scorer p1 is made of (eval/PROTOCOL.md section 11)
    "eval/e2e.py", "eval/e2e_kinds.py", "eval/grid_pack.py", "eval/make_place_v1.py", "eval/place_suite.py",
    "eval/place_v1_make_input.py", "eval/placement.py", "eval/suites/place-v1.json",
    "eval/tests/p0_fixtures.py", "eval/tests/test_e2e.py", "eval/tests/test_e2e_kinds.py",
    "eval/tests/test_grid_pack.py", "eval/tests/test_p1_release.py", "eval/tests/test_place_v1.py",
    "eval/tests/test_placement.py",
)
DOCS = ("eval/PROTOCOL.md", "eval/README.md")
# The hidden test's placement path (eval/PROTOCOL.md section 10): a runner and its test, added after p1.
# It calls p1's and the hidden test's functions and holds no scoring code of its own.
HIDDEN = ("eval/holdout_place.py", "eval/tests/test_holdout_place.py")
# The second placement suite place-v2 (eval/PROTOCOL.md section 11): its rule, its suite file and their test, added
# after p1. They are no part of scorer p1: PLACEMENT above is unchanged and stays pinned to p1's release commit.
PLACE_V2 = ("eval/make_place_v2.py", "eval/suites/place-v2.json", "eval/tests/test_place_v2.py")
P1_RELEASE = "c7abc45a1fc996faf9eb8cfd5c24bc9e874b158d"
EXEMPT = set(PLACEMENT) | set(DOCS) | set(publish.BOOKKEEPING) | set(HIDDEN) | set(PLACE_V2)
# Evaluator e7 = e6 + the pad model with a drill offset. Its files outside the placement set, by the git
# blob id of the release content (git hash-object); test_pad_offset.py is new, the others replace e6's.
E7_FILES = {
    "eval/canaries/expected.json": "b9fed054e8b20db2924d86b524dbef9fa0370f13",
    "eval/canaries/make.py": "29dcf4c1f7504bf66eac85a43e0bdff66be974b4",
    "eval/geom.py": "330c387cfdcc106f5fd877d94c93f15b5fda32d1",
    "eval/metrics.py": "911c8b63b24f7ad34e3903e3a1028387b8c546cc",
    "eval/tests/test_pad_offset.py": "26c7c064b149ddb59d4009bb2290c37e0617a2cc",
}
# Comparison release g1 = the promote comparison's clean-board half leaves out the boards that flip between the
# champion's rows. Two files, both replace e6's; neither scores a board.
G1_FILES = {
    "eval/compare.py": "c6d013aa1b2e756aef860695929d7569eddcc813",
    "eval/tests/test_compare.py": "cc90e253e5b21d980ccc17834ea0f2fd98f08b82",
}
# Evaluator e8 = e7 + the track-width limit from the designer's board and the neck check (eval/PROTOCOL.md
# section 12). Its files outside the placement set, by blob id: three replace e7's, two are new.
E8_FILES = {
    "eval/canaries/expected.json": "2752a7815431df86425ea141209e7d257d3d7de9",
    "eval/canaries/make.py": "5d2b3c72ab1366566d588ea77f4bf6baaeca3231",
    "eval/metrics.py": "e74ac5ddfd412f6bd91600de67883dea954656fe",
    "eval/tests/test_widths.py": "a3bfa4ec9ee978183e5da6e4f5ec415afbf7d739",
    "eval/widths.py": "0dc04bfb303b96b8953bdb0fd5a28b8ff12684b6",
}
# e8's four suites with the designer's widths (rule 4C): eval/suites/w1/<suite>/<suite>.json by blob id; the files
# beside it, <suite>/<board id>/input.necks.json (every board) and input.kicad_pro (rule_file "changed"), by the
# sha256 the manifest lists. 4 manifests + 222 neck files + 120 rule files = 346 files.
# e8's reader plumbing (pcb-n0h7 S6a; REVIEW c20261014-135129 R12 (a), covered by the human's yes of
# 2026-10-14 12:16): each w1 board's rule file and neck file reach the input tiers() scores. What tiers()
# computes is not changed: no scoring file of e8 is here. Two files are new, three replace earlier bytes
# (e2e.py and place_suite.py are of the placement set: pinned here instead of p1's bytes). S6b (REVIEW
# c20261014-141430 R16): on w1 boards the input's rule files win over a placer's (e2e.input_rules).
E8_READER_FILES = {
    "eval/e2e.py": "bc85948a7cb33fb370984a69282efd8a107540d0",
    "eval/place_suite.py": "f61510e5cf113ac96aeb258fd8a9cd72edad5930",
    "eval/run_suite.py": "85900ae0e1d9c63b4a505816fa6bd86b9e6373d5",
    "eval/tests/test_w1_cases.py": "dd1cf7eb4f85627ae20a8364bbdec4cc88214a0d",
    "eval/w1_cases.py": "e22dbdf7a4c1afaee5ae5b86539af3cfe5a236c7",
}
# S7a (pcb-n0h7; REVIEW c20261014-145507 R22): e2e.py and run_suite.py keep the two labels neck_check and
# track_width_limit in each stored row (DETAIL_KEYS, nothing else changed); their bytes above are S7a's.
# e8's hidden-test plumbing (S7a; R19, R24): width form C in every hidden summary, a neck file or a 1A row stops
# before the verdict, and on the hidden placement path the input's rule files sit beside the placed board before
# P0. holdout_place.py and its test are exempt above (HIDDEN): pinned here and by the e8 tree guard.
E8_HIDDEN_FILES = {
    "eval/holdout.py": "8ffa7a0764bca240435c91725a7acf6d6b972650",
    "eval/holdout_place.py": "c801e050407a514807f5514d5cd0d102b6524cb1",
    "eval/tests/test_holdout.py": "f1ecea082b5870643f6780c20a1b745fafd19102",
    "eval/tests/test_holdout_place.py": "a31ec19396af186735e46493ae91c3841f0213a4",
}

W1_DIR = "eval/suites/w1"
W1_MANIFESTS = {
    "dev-v1-w1": "d1becae5b8e179ac593b7415397d608ad1b0de17",
    "dev-v2-w1": "a635bc4b88a0f1c25b53dedf98746f6c68e62cc5",
    "place-v1-w1": "c44581cb2fb1f582cb582db646d25e41c329438c",
    "place-v2-w1": "4d8bb74529eebcde3ac7ca85256afb0f4a614f7e",
}
W1_FILES = 346
# Evaluator e9 = e8 with one rule set a board in place of e8's per-net width rule (eval/PROTOCOL.md section 13):
# the designer list left out of T3, zones refilled before DRC, KiCad's report limit completed on tiles, T2 over the
# designer's required joins, the four layout numbers. Its scoring files by blob id: metrics.py replaces e8's, the
# others are new.
E9_FILES = {
    "eval/connectivity.py": "dcf980fceed3f506a6588e76c9ad37acc0a11a75",
    "eval/layout.py": "553a7987f07f541c4e6629a5211f8716a8ca6d04",
    "eval/metrics.py": "a151d8cca1426670d844ecbfacbb63096e4d3967",
    "eval/refill.py": "60e5239a360fe8c1f669a4211877eddff3c72c97",
    "eval/refill_pcbnew.py": "00d1007c4e3f822e118b1e5378e28e90ef5d8ea0",
    "eval/rulesets.py": "07c5d3a1e3241a86a2ad93370869fb8622bd01ea",
    "eval/tests/test_caps_e9.py": "7f2c8e0217ded7ce16cf37295eebe0668ba1916e",
    "eval/tests/test_connectivity.py": "e747d27f31ec59fb47ab249f9816681b97d0c8d1",
    "eval/tests/test_layout.py": "740edf6d8b3df291420f19f106baaba68f405c56",
    "eval/tests/test_refill.py": "9cae27d6ba3aae3af389eed53db40c2c8211a709",
    "eval/tests/test_rs_e9.py": "1551056d08ed4cc0ed2437422373da859a7d6664",
    "eval/tests/test_rulesets.py": "80668d88ecdf1d520f94361a64532b015878ceba",
}
# e9's reader plumbing: the rs suites reach the input tiers() scores (rs_cases.py), rows keep the e9 detail keys
# (run_suite.py, e2e.py), a placed board carries the rule set, designer list, required joins and layout file
# (e2e.CARRY_EXTS), and the placement job entry of REVIEW c20261015-040054 R14 (jobs/place_release.py: it stays
# as committed). e2e.py and place_suite.py are of the placement set: checked by the hidden-path test below.
E9_READER_FILES = {
    "eval/e2e.py": "96d27d73bfcb03a0bf51cea10d56ce59fe06d794",
    "eval/jobs/place_release.py": "e28b8c5e21875574e6608101f903c616f0c2ad25",
    "eval/place_suite.py": "5b5589cddf000cf36ad902baa0ab23cbed12553e",  # pin34: + --pin-spec (was 80f04241)
    "eval/rs_cases.py": "3ae88327459669a48b370e94f76f59cd5b616390",
    "eval/run_suite.py": "b90ae86b18a53567663e4866b04c1a50559e97e6",
    "eval/tests/test_w1_cases.py": "8a03ab637f7d50488a1b8e0737c14c8b78527c0c",
}
RS_DIR = "eval/suites/rs"
RS_MANIFESTS = {
    "dev-v2-rs": "b7adf8d7e2cf5b9192ca82979f66da7f6ff36a76",
    "place-v2-rs": "873b1e5c2783a08067318fe0aa892b7310f8ee4e",
    # e10 (pcb-u6kj): the e9 rs suites with the designers' wide widths (eval/wide.py); dev-v2-rs2 has 600 s a board
    "dev-v2-rs2": "c439207fcc31d561d96e033cc9c41b6d0b247048",
    "place-v2-rs2": "5e4a95aea6ede7fb4901ddd23261b9e37907dcc2",
}
RS_OVERLAY = ("input.kicad_pro", "input.kicad_dru", "input.rules.json", "input.designer.json", "input.required.json",
              "input.layout.json")
RS_FILES = 1096  # e9: 2 manifests + 91 boards x 6 overlay files; e10 the same again (rs2)
# Pin release pin34 (eval/PROTOCOL.md section 11 "Pin move"; the lead's ruling option b, REVIEW c20261016-164638):
# eval/place_suite.py gains --pin-spec (its E9_READER_FILES blob above is the new one) and this test of it is new.
PIN34_FILES = {
    "eval/tests/test_place_pin_spec.py": "a97515427967f08edf2948e2394acd15db914e31",
}
# Evaluator e10 (pcb-u6kj; the owner's answers (a) and (c) of 2026-10-20): the rs2 suites' generator and its test are
# new; metrics.py changes its EVALUATOR name only, run_suite.py reads an rs suite's own budget (budget_of).
E10_FILES = {
    "eval/metrics.py": "c27ca549ccdce71dd35f8652dfe7f7590615869b",
    "eval/run_suite.py": "cc0cfc5c6b1d42682388f509819034c69ee54feb",
    "eval/tests/test_wide.py": "02be6cbdccf63bc23c41cc833427550d88913201",
    "eval/wide.py": "ec465a7319e6084c97091ae72fafd8bb2cab1ee8",
}
# Evaluator e11 (pcb-nc4l; program.md's structure score, shown and counting for nothing, the owner's default (a) after
# the stored-runs check said no twice): eval/structure.py, its two frozen record files and its test are new; metrics.py
# (detail.structure and the EVALUATOR name) and run_suite.py (the row keeps detail.structure) replace e10's bytes.
# Part 4 (the owner's answer (A) of 2026-10-21 20:18, pours): eval/pours.py and its test are new; integrity.py (added
# zones judged by the pour rule), refill.py (only=), metrics.py (detail.added_zones, the added zones' refill),
# run_suite.py (the row keeps detail.added_zones), the canaries (4 pour canaries, 2 controls) and test_w1_cases.py (the
# reader-key pin) replace their bytes. A board without an added zone scores as before.
# The request (pcb-mxj1): eval/PROTOCOL.md gains sections 14 (e10), 15 (structure) and 16 (pours). It is one of DOCS
# (exempt above); its pin here is what e10_tree_rule.only_e11_stage reads, and the test below checks its bytes.
E11_FILES = {
    "eval/PROTOCOL.md": "c85c1631722e99d8af9544823127828c7631ce68",
    "eval/canaries/expected.json": "84cda1d22463121a6685a9b521a68c5d7e495e3e",
    "eval/canaries/make.py": "b7bec790722ddfeaccb83a7c5bdd2a1231b7fa31",
    "eval/integrity.py": "06a5845a9d4b047657098a9407e3ff24ec569e21",
    "eval/metrics.py": "9a177fdde57f39c55b388968aeee8f81dfb374a7",
    "eval/pours.py": "8340b83e4f8efd3e8cf26acd498e5f9c0cc1a98a",
    "eval/refill.py": "958ed3118aa94abb68173f5d2d47467c5d02718f",
    "eval/run_suite.py": "aadc3aa18797813f5fd7d72ce4faa3a77e90ab59",
    "eval/structure.py": "961a5093ac6300eb88e094be82f6fa43184273da",
    "eval/structure_records/dev-v2-rs2.json": "4afbcaf7019c2c6adc078418b1b1a903c1b58bed",
    "eval/structure_records/place-v2-rs2.json": "ff2370aaacdb16b9d783dcc71beb83dc6714fb52",
    "eval/tests/test_pours.py": "d68b5936e26bfea6b3f091a3d88f19daf7f819a7",
    "eval/tests/test_structure.py": "42fe465e9d6dcd7fe1e513f0589ea86b669fba4a",
    "eval/tests/test_w1_cases.py": "cee4676f540efa095d4cc125d6322cf204593afb",
}
# e2e.py (placement set) keeps detail.structure and detail.added_zones in a placement row too; its only change.
E11_READER_FILES = {
    "eval/e2e.py": "b3cfaeba9bbb25c46fdf4d562bab4eea1463f0c0",
}
# Evaluator e12 (pcb-932l; the owner's answer (A) of 2026-10-22 06:34, tidier routing): the tidiness numbers shown
# on every row (eval/tidy.py, its two frozen record files and its test are new); metrics.py (detail.tidy, the
# EVALUATOR name), run_suite.py and test_w1_cases.py (the row keeps detail.tidy) and eval/PROTOCOL.md (section 17)
# replace e11's bytes. e11_tree_rule.only_e12_stage reads these pins.
E12_FILES = {
    "eval/PROTOCOL.md": "786852a93d28a27878de26093d22f9b1e65daf80",
    "eval/metrics.py": "6da41801ef2116f2ac68cd25cd3c0b621a5b51c5",
    "eval/run_suite.py": "43a385b8b451026276203d452175b61d6f6e996a",
    "eval/tests/test_tidy.py": "6c3033c41355325f926fcf823bc273422dbabbb6",
    "eval/tests/test_w1_cases.py": "35dd56cb89bed90ae407ce9f7e73470850b8fa87",
    "eval/tidy.py": "b9b2eea9e780be093aff76504edf1ebe4be18253",
    "eval/tidy_records/dev-v2-rs2.json": "40e14c41c7d31082f067bc066b5abc597832bf5a",
    "eval/tidy_records/place-v2-rs2.json": "6bf634c72f5de68376aca92b2ec5b74dfb838efe",
}
# e2e.py (placement set) keeps detail.tidy in a placement row too; its only change.
E12_READER_FILES = {
    "eval/e2e.py": "08b1ddf9716f981ce474d986a8c32e6b93fc020f",
}
# Evaluator e13 (pcb-d7l7; the owner's time plan of 2026-10-25): each board's time budget from its required
# connections (eval/budget.py, its two frozen record files, its test); run_suite.py and holdout.py read it.
E13_FILES = {
    "eval/PROTOCOL.md": "a2c0fb21a11154bd307e6028c4dce9c2c1692974",
    "eval/budget.py": "67473fca014a330679012eda4a990c647b7778ed",
    "eval/budget_records/dev-v2-rs2-e14.json": "8c18dfdc50e2007e4eef9acfb3df23f95187bbcc",
    "eval/budget_records/dev-v2-rs2.json": "a3ca1e126d248fcba7913a2f2aef489723a724f1",
    "eval/budget_records/place-v2-rs2-e14.json": "e5aa3825093eccd37ae3bf5abc24bf11406bc7bc",
    "eval/budget_records/place-v2-rs2.json": "a1dc73c3f0ad3408c3ad3723578f61364790f222",
    "eval/holdout.py": "86f855c65a94deddc1bd856d163d7a128b8daab9",
    "eval/metrics.py": "20dca74c83c2c7729bd7177f7539a0f607ff7ad8",
    "eval/run_suite.py": "5f08ba97a04dce2ac2f493f3a7e8d94ece5bf00a",
    "eval/tests/test_budget.py": "456fbbad3d9aee3d789cf2367e72c1edf7aee3a6",
    "eval/tests/test_holdout.py": "6a5cc06b05a7af8726a08e72c2d3ffcee876a3cf",
}
# the placement runners read the same budget; their only change.
E13_READER_FILES = {
    "eval/holdout_place.py": "60b01fd3d3c7d5472a5d0d67381e825d9976eb56",
    "eval/place_suite.py": "853b46d049456333fa857eaa0fca1e1b2852eef7",
}


def _git(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True).stdout


def _blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def w1_problems(root: Path) -> list[str]:
    """Every file under root (eval/suites/w1/ or a copy of it) against the pins: each manifest by its blob id, each
    other file by the sha256 its manifest lists. Returns the problems, [] when there are none."""
    problems: list[str] = []
    want: dict[str, str] = {}  # path under root -> sha256 its manifest lists
    for suite, blob in W1_MANIFESTS.items():
        rel = f"{suite}/{suite}.json"
        data = (root / rel).read_bytes() if (root / rel).is_file() else None
        if data is None or _blob_id(data) != blob:
            problems.append(f"manifest missing or not its pinned content: {rel}")
            continue
        for b in json.loads(data)["boards"]:
            for n in ["input.necks.json"] + (["input.kicad_pro"] if b["rule_file"] == "changed" else []):
                want[f"{suite}/{b['id']}/{n}"] = b["sha256"][n]
    found = {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file() or p.is_symlink()}
    manifests = {f"{s}/{s}.json" for s in W1_MANIFESTS}
    problems += [f"not listed: {rel}" for rel in sorted(set(found) - set(want) - manifests)]
    for rel, digest in sorted(want.items()):
        p = found.get(rel)
        if p is None:
            problems.append(f"listed and missing: {rel}")
        elif p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            problems.append(f"not the sha256 its manifest lists: {rel}")
    return problems


def rs_problems(root: Path) -> list[str]:
    """Every file under root (eval/suites/rs/ or a copy of it) against e9's pins: each manifest by its blob id, each
    board's six overlay files by the sha256 its manifest lists. Returns the problems, [] when there are none."""
    problems: list[str] = []
    want: dict[str, str] = {}
    for suite, blob in RS_MANIFESTS.items():
        rel = f"{suite}/{suite}.json"
        data = (root / rel).read_bytes() if (root / rel).is_file() else None
        if data is None or _blob_id(data) != blob:
            problems.append(f"manifest missing or not its pinned content: {rel}")
            continue
        for b in json.loads(data)["boards"]:
            for n in RS_OVERLAY:
                want[f"{suite}/{b['id']}/{n}"] = b["sha256"][n]
    found = {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file() or p.is_symlink()}
    manifests = {f"{s}/{s}.json" for s in RS_MANIFESTS}
    problems += [f"not listed: {rel}" for rel in sorted(set(found) - set(want) - manifests)]
    for rel, digest in sorted(want.items()):
        p = found.get(rel)
        if p is None:
            problems.append(f"listed and missing: {rel}")
        elif p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            problems.append(f"not the sha256 its manifest lists: {rel}")
    return problems


def test_everything_outside_the_placement_set_is_e6_or_e7s_pinned_content():
    assert publish.release_commit("e6", ROOT) == E6_RELEASE  # the e6 line of eval/RELEASES is found as before
    then: dict[str, str] = {}
    for entry in _git("ls-tree", "-r", "-z", E6_RELEASE, "--", "eval").split(b"\0"):
        if entry:
            head, path = entry.split(b"\t", 1)
            then[path.decode()] = head.split()[2].decode()
    assert "eval/metrics.py" in then and "eval/run_suite.py" in then  # the listing is e6's eval/ tree
    # tracked files and untracked ones that .gitignore does not cover: a new file under eval/ is seen too
    now = [p.decode() for p in
           _git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "eval").split(b"\0") if p]
    assert len(set(PLACEMENT)) == 15
    assert not sorted(p for p in PLACEMENT + DOCS + publish.BOOKKEEPING if p not in now)
    # e7's files are pinned to its content: each really differs from e6's bytes, and one is new
    assert not [p for p in E7_FILES if p in EXEMPT or then.get(p) == E7_FILES[p]]
    assert [p for p in E7_FILES if p not in then] == ["eval/tests/test_pad_offset.py"]
    # g1's two files replace e6's bytes: none is exempt, new or one of e7's
    assert not [p for p in G1_FILES if p in EXEMPT or p in E7_FILES or then.get(p) in (None, G1_FILES[p])]
    # e8's five files: none is exempt or one of g1's; three replace e7's content, two are new
    assert not [p for p in E8_FILES if p in EXEMPT or p in G1_FILES or then.get(p) == E8_FILES[p]]
    assert sorted(p for p in E8_FILES if p not in then) == ["eval/tests/test_widths.py", "eval/widths.py"]
    assert sorted(p for p in E8_FILES if p in E7_FILES and E8_FILES[p] != E7_FILES[p]) == [
        "eval/canaries/expected.json", "eval/canaries/make.py", "eval/metrics.py"]
    frozen = {"eval/metrics.py", "eval/widths.py", "eval/drc.py", "eval/geom.py", "eval/PROTOCOL.md"}
    assert not [p for p in E8_READER_FILES if p in frozen or p.startswith("eval/canaries/") or p in E8_FILES
                or p in G1_FILES or p in E7_FILES]
    assert sorted(p for p in E8_READER_FILES if p not in then) == ["eval/tests/test_w1_cases.py", "eval/w1_cases.py"]
    assert not [p for p in E8_HIDDEN_FILES if p in frozen or p.startswith("eval/canaries/") or p in E8_FILES
                or p in E8_READER_FILES]
    # e9's files: none is exempt or of the hidden-test plumbing; metrics.py replaces e8's bytes, the rest are new
    assert not [p for p in E9_FILES if p in EXEMPT or p in E8_HIDDEN_FILES or p in E8_READER_FILES or p in G1_FILES]
    assert sorted(p for p in E9_FILES if p in then or p in E8_FILES) == ["eval/metrics.py"]
    assert E9_FILES["eval/metrics.py"] not in (E8_FILES["eval/metrics.py"], then["eval/metrics.py"])
    # e9's readers: no scoring file; run_suite.py and test_w1_cases.py replace e8's reader bytes
    assert not [p for p in E9_READER_FILES if p in frozen or p.startswith("eval/canaries/") or p in E9_FILES
                or p in E8_HIDDEN_FILES]
    assert sorted(p for p in E9_READER_FILES if p not in then) == [
        "eval/jobs/place_release.py", "eval/rs_cases.py", "eval/tests/test_w1_cases.py"]
    assert not [p for p in E9_READER_FILES if p in E8_READER_FILES and E9_READER_FILES[p] == E8_READER_FILES[p]]
    want = then | E7_FILES | G1_FILES | E8_FILES | {p: b for p, b in E8_READER_FILES.items() if p not in EXEMPT}
    want |= {p: b for p, b in E8_HIDDEN_FILES.items() if p not in EXEMPT}
    want |= E9_FILES | {p: b for p, b in E9_READER_FILES.items() if p not in EXEMPT}
    assert not [p for p in PIN34_FILES if p in want or p in EXEMPT]  # pin34 adds a file, replaces none here
    want |= PIN34_FILES
    # e10: two new files; metrics.py and run_suite.py replace e9's bytes; none exempt or of the placement set
    assert not [p for p in E10_FILES if p in EXEMPT]
    assert sorted(p for p in E10_FILES if p not in want) == ["eval/tests/test_wide.py", "eval/wide.py"]
    assert not [p for p in E10_FILES if want.get(p) == E10_FILES[p]]
    want |= E10_FILES
    # e11: the structure code, its two record files and its test are new; metrics.py and run_suite.py replace e10's
    assert [p for p in E11_FILES if p in EXEMPT] == ["eval/PROTOCOL.md"]  # the one doc, pinned for the stage guard
    assert E11_FILES["eval/PROTOCOL.md"] != E12_FILES["eval/PROTOCOL.md"]  # e12 adds section 17
    assert sorted(p for p in E11_FILES if p not in want) == [
        "eval/pours.py", "eval/structure.py", "eval/structure_records/dev-v2-rs2.json",
        "eval/structure_records/place-v2-rs2.json", "eval/tests/test_pours.py", "eval/tests/test_structure.py"]
    assert not [p for p in E11_FILES if want.get(p) == E11_FILES[p]]
    want |= E11_FILES
    # e12: the tidiness code, its two record files and its test are new; metrics.py, run_suite.py, test_w1_cases.py
    # and PROTOCOL.md (the one doc, pinned for the stage guard) replace e11's bytes
    assert [p for p in E12_FILES if p in EXEMPT] == ["eval/PROTOCOL.md"]
    assert _blob_id((ROOT / "eval/PROTOCOL.md").read_bytes()) == E13_FILES["eval/PROTOCOL.md"]  # e13 owns it now
    assert sorted(p for p in E12_FILES if p not in want) == [
        "eval/tests/test_tidy.py", "eval/tidy.py", "eval/tidy_records/dev-v2-rs2.json",
        "eval/tidy_records/place-v2-rs2.json"]
    assert not [p for p in E12_FILES if want.get(p) == E12_FILES[p]]
    want |= E12_FILES
    # e13: the budget code, its two record files and its test are new; run_suite.py and holdout.py (and the files
    # in extra_files.json) replace e12's bytes
    assert sorted(p for p in E13_FILES if p not in want) == [
        "eval/budget.py", "eval/budget_records/dev-v2-rs2-e14.json", "eval/budget_records/dev-v2-rs2.json",
        "eval/budget_records/place-v2-rs2-e14.json", "eval/budget_records/place-v2-rs2.json",
        "eval/tests/test_budget.py"]
    want |= E13_FILES
    # eval/suites/w1/ is new since e6 and none of e7's, g1's or e8's code: it is left out below only by its own pin
    assert not [p for p in set(want) | EXEMPT if p.startswith(W1_DIR + "/")]
    w1 = {p for p in now if p.startswith(W1_DIR + "/")}
    problems = w1_problems(ROOT / W1_DIR)
    assert not problems, f"eval/suites/w1/ is not its pinned content: {problems[:10]}"
    assert len(w1) == W1_FILES, f"eval/suites/w1/ holds {len(w1)} files git sees, not {W1_FILES}"
    now = [p for p in now if p not in w1]
    # eval/suites/rs/ (e9's two rule-set suites) likewise: left out below only by its own pin
    assert not [p for p in set(want) | EXEMPT if p.startswith(RS_DIR + "/")]
    rs = {p for p in now if p.startswith(RS_DIR + "/")}
    problems = rs_problems(ROOT / RS_DIR)
    assert not problems, f"eval/suites/rs/ is not its pinned content: {problems[:10]}"
    assert len(rs) == RS_FILES, f"eval/suites/rs/ holds {len(rs)} files git sees, not {RS_FILES}"
    now = [p for p in now if p not in rs]
    changed = sorted(p for p in now if p not in EXEMPT and (
        p not in want or not (ROOT / p).is_file() or _blob_id((ROOT / p).read_bytes()) != want[p]))
    gone = sorted(p for p in want if p not in EXEMPT and p not in now)
    assert not changed, f"not e6's bytes (cce1b7c) and not e7's or g1's pinned content: {changed[:10]}"
    assert not gone, f"in e6's eval/ or in e7's list and no longer here: {gone[:10]}"
    assert len([p for p in now if p not in EXEMPT]) == len([p for p in want if p not in EXEMPT])


def test_the_hidden_test_path_leaves_p1_as_released():
    """Every file of the placement set except this test has the bytes of p1's release commit: a p1 row
    scored before the hidden-test path was added is scored by the same code after it."""
    assert publish.release_commit("p1", ROOT) == P1_RELEASE
    then = {}
    for entry in _git("ls-tree", "-r", "-z", P1_RELEASE, "--", "eval").split(b"\0"):
        if entry:
            head, path = entry.split(b"\t", 1)
            then[path.decode()] = head.split()[2].decode()
    changed = sorted(p for p in PLACEMENT if p != "eval/tests/test_p1_release.py"
                     and _blob_id((ROOT / p).read_bytes())
                     != E13_READER_FILES.get(p, E12_READER_FILES.get(p, E11_READER_FILES.get(p, E9_READER_FILES.get(p, E8_READER_FILES.get(p, then.get(p)))))))
    assert sorted(p for p in PLACEMENT if p in E11_READER_FILES) == ["eval/e2e.py"]
    assert sorted(p for p in PLACEMENT if p in E8_READER_FILES) == ["eval/e2e.py", "eval/place_suite.py"]
    assert sorted(p for p in PLACEMENT if p in E9_READER_FILES) == ["eval/e2e.py", "eval/place_suite.py"]
    assert not changed, f"not p1's bytes (c7abc45) and not e9's reader plumbing: {changed}"
    assert all((ROOT / p).is_file() for p in HIDDEN) and not set(HIDDEN) & set(then)
