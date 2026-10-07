# ADR-0001: conventions (accepted at bootstrap)
- KiCad 9 or 10, always called through tools/kicad-cli; the version in use is recorded in every report.
  KiCad 9 and 10 files are read through the same I/O module.
- Units: millimetres everywhere in code, configs and reports.
- Coordinates: KiCad board coordinates (origin top-left, y down).
- Baseline router: Freerouting 2.4.x through tools/freerouting (headless), always with a time cap.
- Ownership: per .claude/hooks/ownership.json; human-owned files change only through comms/rfc/.
- Results: only Referee reports count; producer numbers are "informational".
