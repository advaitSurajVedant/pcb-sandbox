"""pcb-rk3p item 0 probe: class and width pcbnew resolves for nets (throwaway)."""
import sys
import pcbnew

MM = 1000000
b = pcbnew.LoadBoard(sys.argv[1])
ds = b.GetDesignSettings()
ns = ds.m_NetSettings
d = ns.GetDefaultNetclass()
print("board min track", ds.m_TrackMinWidth / MM, "default", d.GetTrackWidth() / MM,
      "classes", {k: v.GetTrackWidth() / MM for k, v in ns.GetNetclasses().items()})
for net in sys.argv[2:]:
    n = b.FindNet(net)
    k = n.GetNetClass()
    print(net, type(k).__name__, [a for a in dir(k) if "Track" in a or "Name" in a][:6])
    for getter in ("GetNetClassName", "GetEffectiveNetClass"):
        try:
            r = getattr(n, getter)()
            print("  ", getter, r if isinstance(r, str) else (r.GetName(), r.GetTrackWidth() / MM))
        except Exception as x:  # noqa: BLE001
            print("  ", getter, "ERR", repr(x)[:80])
    try:
        print("   settings.GetEffectiveNetClass", ns.GetEffectiveNetClass(net).GetTrackWidth() / MM)
    except Exception as x:  # noqa: BLE001
        print("   settings.GetEffectiveNetClass ERR", repr(x)[:80])
