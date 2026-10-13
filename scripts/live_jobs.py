import os, sys
root = "runs/jobs"
live = [d for d in sorted(os.listdir(root)) if os.path.isdir(os.path.join(root, d)) and not os.path.exists(os.path.join(root, d, "exit_code"))]
print("live:", live)
