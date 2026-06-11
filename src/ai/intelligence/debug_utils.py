"""
Debug utilities for intelligence module
"""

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