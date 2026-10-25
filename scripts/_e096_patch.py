p = "router/bundle_core/model.py"
s = open(p).read()
s = s.replace("""OWN_CLASSES = True""", """MASK_TRACK_PAD = os.environ.get("PCB_E096", "0") == "1"  # E096: track-to-foreign-pad gap = mask margin + 0.01 (the DSN's floor), no mask bridge
OWN_CLASSES = True""", 1)
s = s.replace("""        self.cp = self.cv if MASK_PADS_ONLY == 'pads' else self.c
""", """        self.cp = self.cv if MASK_PADS_ONLY == 'pads' else self.c
        if MASK_TRACK_PAD:
            self.cp = max(self.c, m + 0.01)
""", 1)
open(p, "w").write(s)
