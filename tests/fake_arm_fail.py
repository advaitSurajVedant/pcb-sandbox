"""Fake arm that crashes: exit 1, no board."""
import sys

print("boom", file=sys.stderr)
sys.exit(1)
