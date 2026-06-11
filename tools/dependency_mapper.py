import ast
import os
from pathlib import Path
from collections import defaultdict

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = PROJECT_ROOT / "reports"

REPORT_DIR.mkdir(exist_ok=True)

imports_map = defaultdict(set)
function_defs = defaultdict(list)
function_calls = defaultdict(set)

all_py_files = []

print("=" * 80)
print("SHARPE AI DEPENDENCY MAPPER")
print("=" * 80)

# ==========================================================
# Scan all Python files
# ==========================================================

for py_file in PROJECT_ROOT.rglob("*.py"):

    if "__pycache__" in str(py_file):
        continue

    if "venv" in str(py_file).lower():
        continue

    all_py_files.append(py_file)

    try:
        source = py_file.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        tree = ast.parse(source)

    except Exception as e:
        print(f"ERROR: {py_file} -> {e}")
        continue

    # ------------------------------------------------------
    # Imports
    # ------------------------------------------------------

    for node in ast.walk(tree):

        if isinstance(node, ast.Import):

            for alias in node.names:
                imports_map[str(py_file)].add(alias.name)

        elif isinstance(node, ast.ImportFrom):

            if node.module:
                imports_map[str(py_file)].add(node.module)

    # ------------------------------------------------------
    # Function Definitions
    # ------------------------------------------------------

    for node in ast.walk(tree):

        if isinstance(node, ast.FunctionDef):

            function_defs[node.name].append(str(py_file))

    # ------------------------------------------------------
    # Function Calls
    # ------------------------------------------------------

    for node in ast.walk(tree):

        if isinstance(node, ast.Call):

            if isinstance(node.func, ast.Name):

                function_calls[node.func.id].add(str(py_file))

            elif isinstance(node.func, ast.Attribute):

                function_calls[node.func.attr].add(str(py_file))

# ==========================================================
# IMPORT MAP
# ==========================================================

with open(REPORT_DIR / "imports_map.txt", "w", encoding="utf-8") as f:

    for file_name, imports in sorted(imports_map.items()):

        f.write(f"\n{file_name}\n")

        for imp in sorted(imports):
            f.write(f"   -> {imp}\n")

# ==========================================================
# FUNCTION DEFINITIONS
# ==========================================================

with open(REPORT_DIR / "function_definitions.txt", "w", encoding="utf-8") as f:

    for func_name, files in sorted(function_defs.items()):

        f.write(f"\nFUNCTION: {func_name}\n")

        for file in files:
            f.write(f"   DEF IN: {file}\n")

# ==========================================================
# FUNCTION CALLS
# ==========================================================

with open(REPORT_DIR / "function_calls.txt", "w", encoding="utf-8") as f:

    for func_name, files in sorted(function_calls.items()):

        f.write(f"\nCALL: {func_name}\n")

        for file in files:
            f.write(f"   USED IN: {file}\n")

# ==========================================================
# UNUSED FILES
# ==========================================================

used_files = set()

for files in function_calls.values():
    used_files.update(files)

unused_files = []

for py_file in all_py_files:

    file_str = str(py_file)

    if file_str not in used_files:

        unused_files.append(file_str)

with open(REPORT_DIR / "unused_files.txt", "w", encoding="utf-8") as f:

    for file in sorted(unused_files):
        f.write(file + "\n")

# ==========================================================
# ARCHITECTURE MAP
# ==========================================================

with open(REPORT_DIR / "architecture_map.md", "w", encoding="utf-8") as f:

    f.write("# SHARPE AI ARCHITECTURE MAP\n\n")

    f.write(f"Total Python Files: {len(all_py_files)}\n\n")

    for file_name, imports in sorted(imports_map.items()):

        f.write(f"## {file_name}\n")

        for imp in sorted(imports):
            f.write(f"- {imp}\n")

        f.write("\n")

print("\nREPORTS GENERATED:")
print(REPORT_DIR / "architecture_map.md")
print(REPORT_DIR / "imports_map.txt")
print(REPORT_DIR / "function_definitions.txt")
print(REPORT_DIR / "function_calls.txt")
print(REPORT_DIR / "unused_files.txt")

print("\nDONE.")