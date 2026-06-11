import importlib
import pytest

modules_to_test = [
    "ai.intelligence.runtime.ai_runtime_router",
    "ai.intelligence.runtime.scan_loop",
    "ai.intelligence.runtime.ai_mode_governor",
]

@pytest.mark.parametrize("modname", modules_to_test)
def test_import_integrity(modname):
    mod = importlib.import_module(modname)
    assert mod is not None
