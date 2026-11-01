from router.fr_keepout import lane_rollback as lr


def test_site_nets_lifts_lane_net_near_pad_only():
    lanes = [{"net": "/RD4"}, {"net": "/FAR"}]
    tr = {"/RD4": [((10.0, 11.0), (14.0, 11.0), "F.Cu", 0.25)], "/FAR": [((50.0, 50.0), (60.0, 50.0), "F.Cu", 0.25)]}
    sites = [[(10.0, 10.0), (30.0, 10.0)]]
    assert lr.site_nets(lanes, set(), tr, sites) == ["/RD4"]
    assert lr.site_nets(lanes, {"/RD4"}, tr, sites) == []
