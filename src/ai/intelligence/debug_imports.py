import os
import importlib
import traceback
import sys

# 🔴 FIXED: Calculate paths correctly
# File is at: C:\Users\LENOVO\Desktop\kamal ji\src\ai\intelligence\debug_imports.py
# We need to go up 4 levels to get to project root
BASE_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SRC_PATH = os.path.join(BASE_PROJECT_ROOT, 'src')

# Add src directory to Python path
if SRC_PATH not in sys.path:
    sys.path.insert(0, SRC_PATH)

print(f"📁 Project root: {BASE_PROJECT_ROOT}")
print(f"📁 SRC path: {SRC_PATH}")
print(f"📁 Current file: {__file__}")

# Also add the project root itself
if BASE_PROJECT_ROOT not in sys.path:
    sys.path.insert(0, BASE_PROJECT_ROOT)

# Rest of the file continues...
BASE_PATH = os.path.dirname(__file__)  # This is: src/ai/intelligence
FAILED = []
PASSED = []

# ADD THE MISSING TRACE FUNCTION
def trace(module: str, message: str, data: dict = None):
    """
    Simple trace function for debugging
    """
    print(f"[{module}] {message}")
    if data:
        for key, value in data.items():
            print(f"  {key}: {value}")

def debug(module: str, message: str):
    """Debug level logging"""
    print(f"🔍 [{module}] {message}")

def info(module: str, message: str):
    """Info level logging"""
    print(f"ℹ️  [{module}] {message}")

def warn(module: str, message: str):
    """Warning level logging"""
    print(f"⚠️  [{module}] {message}")

def error(module: str, message: str):
    """Error level logging"""
    print(f"❌ [{module}] {message}")

# SIMPLIFIED SCAN FUNCTION
def scan_folder():
    # Just test key modules
    key_modules = [
        "ai.intelligence.options_money_brain",
        "ai.intelligence.agents.strike_selection_agent", 
        "ai.intelligence.agents.structure_decision_engine",
        "ai.intelligence.trade_governor",
        "ai.intelligence.context_builder",
    ]
    
    print("\n🔑 TESTING KEY MODULES...")
    
    for module_name in key_modules:
        try:
            importlib.import_module(module_name)
            PASSED.append(module_name)
            print(f"✅ {module_name}")
        except Exception as e:
            error_msg = str(e)
            FAILED.append((module_name, error_msg))
            print(f"❌ {module_name}: {error_msg}")

if __name__ == "__main__":
    print("\n🔍 STARTING IMPORT SCAN...\n")
    scan_folder()

    print(f"\n📊 RESULTS:")
    print(f"✅ PASSED MODULES: {len(PASSED)}")
    print(f"❌ FAILED MODULES: {len(FAILED)}\n")

    if FAILED:
        print("❌ FAILED IMPORTS:\n")
        for m, err in FAILED:
            print(f"- {m}")
            print(f"  ↳ {err}\n")
    else:
        print("🎉 KEY MODULES IMPORTED SUCCESSFULLY")