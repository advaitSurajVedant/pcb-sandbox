import sys
sys.path.insert(0, "scripts")
import e583_paired as P, e584_rotation as R
b = "kitspace_120-channel-test-board"
fo, *_ = P.load("ours", b); fd, *_ = P.load("des", b)
n = 0
for ref in fo:
    if ref in fd:
        c = R.classify(fo[ref], fd[ref])
        if c in ("n/a", 90, 270) and n < 6:
            n += 1
            print(ref, c, fo[ref]["rot"], fd[ref]["rot"], fo[ref]["side"], fd[ref]["side"], fo[ref]["pads"][:3], fd[ref]["pads"][:3])
