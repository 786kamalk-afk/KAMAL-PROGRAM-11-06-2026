# src/ai/intelligence/system_guardian/safe_import.py

import importlib
import types
import traceback


def safe_import(module_path: str, guardian):
    try:
        return importlib.import_module(module_path)
    except Exception as e:
        guardian.report(f"IMPORT FAILED: {module_path}")
        guardian.report(str(e))
        return _create_stub_module(module_path)


def _create_stub_module(name: str):
    module = types.ModuleType(name)

    def _stub(*args, **kwargs):
        return None

    module.__dict__["__stub__"] = True
    module.__dict__["_stub"] = _stub
    return module
