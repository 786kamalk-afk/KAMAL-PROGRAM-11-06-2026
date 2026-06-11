from src.intelligence.debug_imports import trace

def heatmap_alert(scan_out, threshold=75):
    zones = scan_out.get("hot_zones", [])
    if scan_out.get("hunt_mode") == "ATTACK" and zones:
        hot = [z for z in zones if z["heat"] >= threshold]
        if hot:
            trace("ALERT", "ATTACK ZONE DETECTED", hot[0])
            return {"type": "ATTACK", "zone": hot[0]}
    return None
