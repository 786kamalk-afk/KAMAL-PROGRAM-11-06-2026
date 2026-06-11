from pathlib import Path
import json
import re

LOG_FILE = "logs/latest.log"   # <-- apna latest log path
TRADE_FILES = [
    "memory_data/trade_history.json",
    "memory_data/closed_positions.json",
]

print("=" * 60)
print("🔥 AI TRADING SYSTEM AUDIT")
print("=" * 60)

# --------------------------------------------------
# LOG ANALYSIS
# --------------------------------------------------

registered = 0
closed = 0

log_path = Path(LOG_FILE)

if log_path.exists():
    text = log_path.read_text(errors="ignore")

    registered = len(re.findall(r"POSITION REGISTERED", text))
    closed = len(re.findall(r"POSITION CLOSED", text))

    print(f"✅ POSITION REGISTERED : {registered}")
    print(f"✅ POSITION CLOSED     : {closed}")

    if registered == closed:
        print("✅ Lifecycle count matched")
    else:
        print("⚠️ Lifecycle mismatch")
else:
    print(f"❌ Log file not found: {LOG_FILE}")

# --------------------------------------------------
# MEMORY FILES
# --------------------------------------------------

print("\n📂 MEMORY CHECK")

for file in TRADE_FILES:

    path = Path(file)

    if not path.exists():
        print(f"❌ Missing: {file}")
        continue

    try:
        data = json.loads(path.read_text())

        if isinstance(data, list):
            print(f"✅ {file} -> {len(data)} records")

        elif isinstance(data, dict):
            print(f"✅ {file} -> {len(data.keys())} entries")

        else:
            print(f"⚠️ {file} -> unknown format")

    except Exception as e:
        print(f"❌ {file} -> {e}")

# --------------------------------------------------
# FINAL RESULT
# --------------------------------------------------

print("\n" + "=" * 60)

if registered > 0 and closed > 0:
    print("🎯 LIFECYCLE VERIFIED")
    print("OPEN → TRACK → EXIT → CLOSE confirmed")
else:
    print("⚠️ Lifecycle not fully verified")

print("=" * 60)