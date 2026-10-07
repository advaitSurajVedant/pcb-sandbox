.PHONY: doctor index graph report history cycle dry lint test
doctor:
	bash tools/doctor.sh
index:
	python3 tools/doc_index.py docs/*.md > docs/INDEX.md
graph:
	graphify update .
report:
	python3 tools/token_report.py --days 7
history:
	python3 tools/runlog.py
cycle:
	python3 tools/cycle.py --cycles 1
dry:
	python3 tools/cycle.py --cycles 1 --dry-run --allow-dirty
lint:
	python3 tools/pb.py lint
test:
	python3 tools/selftest.py
