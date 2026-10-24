for e in 3 15 60; do EPOCHS=$e uv run python router/learn/difficulty/train.py 2>&1 | tail -1; done
