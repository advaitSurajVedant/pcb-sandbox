for d in m15 m72; do uv run python scripts/e153_read.py runs/e143/$d; cp runs/builder/e153/s3.json runs/builder/e153/s3_$d.json; done
