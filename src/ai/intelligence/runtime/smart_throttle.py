def next_interval(scan_out):
    edge = scan_out.get("edge", 0)
    danger = scan_out.get("danger", False)

    if danger:
        return 120   # slow scan
    if edge >= 0.75:
        return 15    # aggressive scan
    if edge >= 0.60:
        return 30
    return 60
