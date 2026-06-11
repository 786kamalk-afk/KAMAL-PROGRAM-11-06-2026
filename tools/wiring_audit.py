# tools/wiring_audit.py

from pathlib import Path
import ast
import json
from collections import defaultdict

PROJECT_ROOT = Path(".").resolve()

IGNORE_DIRS = {
    "__pycache__",
    ".git",
    ".venv",
    "venv",
    "build",
    "dist"
}

CRITICAL_CLASSES = [
    "RuntimeBridge",
    "PaperBroker",
    "BrokerExecutionConnector",
    "ExecutionGovernanceHub",
    "SelfImprovementController",
    "TradeMemoryStore",
    "StructuredMemoryEngine",
]

CRITICAL_METHODS = [
    "record_trade",
    "store_trade",
    "close_position",
    "open_position",
    "emit_ai_analysis",
    "execute_trade",
]

def should_skip(path: Path):
    return any(part in IGNORE_DIRS for part in path.parts)

def get_py_files():
    return [
        p for p in PROJECT_ROOT.rglob("*.py")
        if not should_skip(p)
    ]

report = {
    "files": {},
    "class_usage": defaultdict(list),
    "method_usage": defaultdict(list),
    "duplicate_candidates": [],
}

for py_file in get_py_files():

    try:
        source = py_file.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        tree = ast.parse(source)

        imports = []
        classes_defined = []
        class_inits = []
        method_calls = []

        for node in ast.walk(tree):

            if isinstance(node, ast.Import):
                for n in node.names:
                    imports.append(n.name)

            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                imports.append(module)

            elif isinstance(node, ast.ClassDef):
                classes_defined.append(node.name)

            elif isinstance(node, ast.Call):

                if isinstance(node.func, ast.Name):
                    fname = node.func.id

                    if fname in CRITICAL_CLASSES:
                        class_inits.append(fname)
                        report["class_usage"][fname].append(
                            str(py_file)
                        )

                elif isinstance(node.func, ast.Attribute):
                    method_name = node.func.attr

                    if method_name in CRITICAL_METHODS:
                        method_calls.append(method_name)
                        report["method_usage"][method_name].append(
                            str(py_file)
                        )

        report["files"][str(py_file)] = {
            "imports": imports,
            "classes_defined": classes_defined,
            "critical_class_inits": class_inits,
            "critical_method_calls": method_calls,
        }

    except Exception as e:
        report["files"][str(py_file)] = {
            "error": str(e)
        }

# duplicate candidates
all_names = defaultdict(list)

for f in report["files"]:
    name = Path(f).name.lower()
    all_names[name].append(f)

for name, files in all_names.items():
    if len(files) > 1:
        report["duplicate_candidates"].append({
            "name": name,
            "files": files
        })

# save json
with open("PROJECT_WIRING_REPORT.json", "w", encoding="utf-8") as fp:
    json.dump(report, fp, indent=2)

# markdown
with open("PROJECT_WIRING_REPORT.md", "w", encoding="utf-8") as fp:

    fp.write("# PROJECT WIRING REPORT\n\n")

    fp.write("## Critical Classes\n\n")

    for cls in CRITICAL_CLASSES:
        refs = report["class_usage"].get(cls, [])

        fp.write(f"### {cls}\n")
        fp.write(f"References: {len(refs)}\n\n")

        for r in refs:
            fp.write(f"- {r}\n")

        fp.write("\n")

    fp.write("\n## Critical Methods\n\n")

    for method in CRITICAL_METHODS:

        refs = report["method_usage"].get(method, [])

        fp.write(f"### {method}\n")
        fp.write(f"References: {len(refs)}\n\n")

        for r in refs:
            fp.write(f"- {r}\n")

        fp.write("\n")

    fp.write("\n## Duplicate Candidates\n\n")

    for dup in report["duplicate_candidates"]:

        fp.write(f"### {dup['name']}\n")

        for f in dup["files"]:
            fp.write(f"- {f}\n")

        fp.write("\n")

print("✅ PROJECT_WIRING_REPORT.json generated")
print("✅ PROJECT_WIRING_REPORT.md generated")