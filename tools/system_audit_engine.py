import os
import ast
import json
import traceback
from collections import defaultdict
from datetime import datetime

# =========================================================
# SYSTEM AUDIT ENGINE
# =========================================================

class SystemAuditEngine:

    """
    =====================================================
    SYSTEM AUDIT ENGINE
    =====================================================

    Responsibilities:
    - dependency graphing
    - import tracing
    - runtime entrypoint detection
    - broker execution tracing
    - governance bypass detection
    - event bus tracing
    - thread/loop tracing
    - dead file detection
    - duplicate engine detection
    - architecture reporting
    """

    def __init__(self, root_dir="../src"):

        self.root_dir = root_dir

        # =================================================
        # STORAGE
        # =================================================

        self.python_files = []

        self.import_graph = defaultdict(list)

        self.call_graph = defaultdict(list)

        self.class_registry = defaultdict(list)

        self.function_registry = defaultdict(list)

        self.event_emitters = []

        self.broker_calls = []

        self.thread_creators = []

        self.entrypoints = []

        self.runtime_loops = []

        self.ui_bindings = []

        self.governance_paths = []

        self.dead_candidates = []

        self.circular_imports = []

        self.execution_paths = []

        self.memory_paths = []

        self.authority_violations = []

        self.errors = []

        self.duplicate_systems = []

    # =====================================================
    # RUN FULL AUDIT
    # =====================================================

    def run_full_audit(self):

        print("\n" + "=" * 90)
        print("🧠 STARTING FULL SYSTEM AUDIT")
        print("=" * 90)

        self._discover_python_files()

        self._analyze_files()

        self._detect_circular_imports()

        self._detect_dead_files()

        self._detect_duplicate_systems()

        self._generate_execution_paths()

        self._detect_authority_violations()

        self._generate_report()

        self._export_graphs()

        print("\n" + "=" * 90)
        print("✅ SYSTEM AUDIT COMPLETE")
        print("=" * 90)

    # =====================================================
    # DISCOVER FILES
    # =====================================================

    def _discover_python_files(self):

        print(
            f"\n🔍 Scanning root: "
            f"{os.path.abspath(self.root_dir)}"
        )

        if not os.path.exists(self.root_dir):

            print(
                f"\n❌ ROOT PATH NOT FOUND: "
                f"{self.root_dir}"
            )

            return

        for root, dirs, files in os.walk(self.root_dir):

            # ---------------------------------------------
            # SKIP CACHE/FOLDERS
            # ---------------------------------------------

            dirs[:] = [

                d for d in dirs

                if d not in [

                    "__pycache__",
                    ".git",
                    ".venv",
                    "venv",
                    "build",
                    "dist"
                ]
            ]

            for file in files:

                if file.endswith(".py"):

                    full_path = os.path.join(root, file)

                    self.python_files.append(full_path)

        print(
            f"\n📂 Python files found: "
            f"{len(self.python_files)}"
        )

    # =====================================================
    # ANALYZE FILES
    # =====================================================

    def _analyze_files(self):

        print("\n🧠 ANALYZING FILES...\n")

        for index, file_path in enumerate(self.python_files):

            try:

                print(
                    f"[{index+1}/{len(self.python_files)}] "
                    f"{file_path}"
                )

                with open(
                    file_path,
                    "r",
                    encoding="utf-8"
                ) as f:

                    source = f.read()

                tree = ast.parse(source)

                self._analyze_ast(
                    file_path,
                    tree
                )

            except Exception as e:

                self.errors.append({

                    "file": file_path,

                    "error": str(e)
                })

    # =====================================================
    # ANALYZE AST
    # =====================================================

    def _analyze_ast(
        self,
        file_path,
        tree
    ):

        # =================================================
        # WALK TREE
        # =================================================

        for node in ast.walk(tree):

            # -------------------------------------------------
            # IMPORTS
            # -------------------------------------------------

            if isinstance(node, ast.Import):

                for alias in node.names:

                    self.import_graph[
                        file_path
                    ].append(alias.name)

            # -------------------------------------------------

            elif isinstance(node, ast.ImportFrom):

                module = node.module

                if module:

                    self.import_graph[
                        file_path
                    ].append(module)

            # -------------------------------------------------
            # CLASSES
            # -------------------------------------------------

            elif isinstance(node, ast.ClassDef):

                self.class_registry[
                    node.name
                ].append(file_path)

            # -------------------------------------------------
            # FUNCTIONS
            # -------------------------------------------------

            elif isinstance(node, ast.FunctionDef):

                self.function_registry[
                    node.name
                ].append(file_path)

                # ENTRYPOINTS
                if node.name == "main":

                    self.entrypoints.append(
                        file_path
                    )

                # THREADS
                if any(x in node.name.lower() for x in [

                    "thread",
                    "worker",
                    "heartbeat",
                    "monitor"
                ]):

                    self.thread_creators.append({

                        "file": file_path,

                        "function": node.name
                    })

                # LOOPS
                if any(x in node.name.lower() for x in [

                    "loop",
                    "scan",
                    "cycle",
                    "watch"
                ]):

                    self.runtime_loops.append({

                        "file": file_path,

                        "function": node.name
                    })

            # -------------------------------------------------
            # CALLS
            # -------------------------------------------------

            elif isinstance(node, ast.Call):

                try:

                    call_name = self._extract_call_name(node)

                    if not call_name:

                        continue

                    self.call_graph[
                        file_path
                    ].append(call_name)

                    # EVENT BUS
                    if any(x in call_name.lower() for x in [

                        "emit",
                        "publish",
                        "broadcast"
                    ]):

                        self.event_emitters.append({

                            "file": file_path,

                            "call": call_name
                        })

                    # BROKER
                    if any(x in call_name.lower() for x in [

                        "place_order",
                        "execute_trade",
                        "fire_order",
                        "broker",
                        "kotak",
                        "order"
                    ]):

                        self.broker_calls.append({

                            "file": file_path,

                            "call": call_name
                        })

                    # GOVERNANCE
                    if any(x in call_name.lower() for x in [

                        "govern",
                        "validate",
                        "approve",
                        "risk"
                    ]):

                        self.governance_paths.append({

                            "file": file_path,

                            "call": call_name
                        })

                    # MEMORY
                    if any(x in call_name.lower() for x in [

                        "memory",
                        "learn",
                        "store"
                    ]):

                        self.memory_paths.append({

                            "file": file_path,

                            "call": call_name
                        })

                    # UI
                    if any(x in call_name.lower() for x in [

                        "widget",
                        "render",
                        "update_ui",
                        "set_text",
                        "display",
                        "label"
                    ]):

                        self.ui_bindings.append({

                            "file": file_path,

                            "call": call_name
                        })

                except:

                    pass

    # =====================================================
    # EXTRACT CALL NAME
    # =====================================================

    def _extract_call_name(self, node):

        try:

            if isinstance(node.func, ast.Attribute):

                return node.func.attr

            elif isinstance(node.func, ast.Name):

                return node.func.id

        except:

            return None

    # =====================================================
    # CIRCULAR IMPORTS
    # =====================================================

    def _detect_circular_imports(self):

        print("\n🔄 Detecting circular imports...\n")

        for file_a, imports_a in self.import_graph.items():

            base_a = os.path.splitext(
                os.path.basename(file_a)
            )[0]

            for file_b, imports_b in self.import_graph.items():

                if file_a == file_b:

                    continue

                base_b = os.path.splitext(
                    os.path.basename(file_b)
                )[0]

                if (

                    any(base_b in x for x in imports_a)

                    and

                    any(base_a in x for x in imports_b)

                ):

                    self.circular_imports.append({

                        "a": file_a,

                        "b": file_b
                    })

    # =====================================================
    # DEAD FILES
    # =====================================================

    def _detect_dead_files(self):

        print("\n☠️ Detecting dead files...\n")

        all_imported = set()

        for imports in self.import_graph.values():

            for imp in imports:

                all_imported.add(imp)

        for file_path in self.python_files:

            base = os.path.splitext(
                os.path.basename(file_path)
            )[0]

            used = any(

                base in imp

                for imp in all_imported
            )

            if not used:

                self.dead_candidates.append(
                    file_path
                )

    # =====================================================
    # DUPLICATE SYSTEMS
    # =====================================================

    def _detect_duplicate_systems(self):

        print("\n♻️ Detecting duplicate systems...\n")

        for class_name, files in self.class_registry.items():

            if len(files) > 1:

                self.duplicate_systems.append({

                    "class": class_name,

                    "files": files
                })

    # =====================================================
    # EXECUTION PATHS
    # =====================================================

    def _generate_execution_paths(self):

        print("\n🚀 Building execution paths...\n")

        execution_keywords = [

            "scan",
            "signal",
            "planner",
            "govern",
            "execute",
            "broker",
            "position",
            "portfolio",
            "memory"
        ]

        for file_path, calls in self.call_graph.items():

            matched = []

            for call in calls:

                if any(

                    keyword in call.lower()

                    for keyword in execution_keywords
                ):

                    matched.append(call)

            if matched:

                self.execution_paths.append({

                    "file": file_path,

                    "calls": matched
                })

    # =====================================================
    # AUTHORITY VIOLATIONS
    # =====================================================

    def _detect_authority_violations(self):

        print("\n🚨 Detecting authority violations...\n")

        dangerous_calls = [

            "place_order",
            "fire_order",
            "execute_trade"
        ]

        for file_path, calls in self.call_graph.items():

            has_broker = any(

                dc in call.lower()

                for call in calls

                for dc in dangerous_calls
            )

            has_governance = any(

                "govern" in call.lower()

                or

                "approve" in call.lower()

                for call in calls
            )

            if has_broker and not has_governance:

                self.authority_violations.append({

                    "file": file_path,

                    "issue":
                        "Broker execution without governance"
                })

    # =====================================================
    # REPORT
    # =====================================================

    def _generate_report(self):

        print("\n📝 Generating reports...\n")

        report = {

            "generated_at":
                self._timestamp(),

            "summary": {

                "python_files":
                    len(self.python_files),

                "entrypoints":
                    len(self.entrypoints),

                "broker_calls":
                    len(self.broker_calls),

                "event_emitters":
                    len(self.event_emitters),

                "runtime_loops":
                    len(self.runtime_loops),

                "dead_candidates":
                    len(self.dead_candidates),

                "circular_imports":
                    len(self.circular_imports),

                "duplicate_systems":
                    len(self.duplicate_systems),

                "authority_violations":
                    len(self.authority_violations),

                "errors":
                    len(self.errors)
            },

            "entrypoints":
                self.entrypoints,

            "broker_calls":
                self.broker_calls,

            "event_emitters":
                self.event_emitters,

            "runtime_loops":
                self.runtime_loops,

            "thread_creators":
                self.thread_creators,

            "ui_bindings":
                self.ui_bindings,

            "governance_paths":
                self.governance_paths,

            "memory_paths":
                self.memory_paths,

            "execution_paths":
                self.execution_paths,

            "dead_candidates":
                self.dead_candidates,

            "duplicate_systems":
                self.duplicate_systems,

            "circular_imports":
                self.circular_imports,

            "authority_violations":
                self.authority_violations,

            "errors":
                self.errors
        }

        # =================================================
        # JSON REPORT
        # =================================================

        with open(
            "SYSTEM_AUDIT_REPORT.json",
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                report,
                f,
                indent=4
            )

        # =================================================
        # MARKDOWN REPORT
        # =================================================

        markdown = []

        markdown.append("# SYSTEM AUDIT REPORT\n")

        markdown.append(
            f"Generated: {self._timestamp()}\n"
        )

        markdown.append("## SUMMARY\n")

        for k, v in report["summary"].items():

            markdown.append(f"- {k}: {v}")

        # -------------------------------------------------

        markdown.append("\n## ENTRYPOINTS\n")

        for item in self.entrypoints:

            markdown.append(f"- {item}")

        # -------------------------------------------------

        markdown.append("\n## BROKER CALLS\n")

        for item in self.broker_calls:

            markdown.append(f"- {item}")

        # -------------------------------------------------

        markdown.append("\n## AUTHORITY VIOLATIONS\n")

        for item in self.authority_violations:

            markdown.append(f"- {item}")

        # -------------------------------------------------

        markdown.append("\n## DEAD FILES\n")

        for item in self.dead_candidates:

            markdown.append(f"- {item}")

        # -------------------------------------------------

        markdown.append("\n## DUPLICATE SYSTEMS\n")

        for item in self.duplicate_systems:

            markdown.append(f"- {item}")

        # -------------------------------------------------

        markdown.append("\n## CIRCULAR IMPORTS\n")

        for item in self.circular_imports:

            markdown.append(f"- {item}")

        # -------------------------------------------------

        markdown.append("\n## ERRORS\n")

        for item in self.errors:

            markdown.append(f"- {item}")

        with open(
            "SYSTEM_AUDIT_REPORT.md",
            "w",
            encoding="utf-8"
        ) as f:

            f.write("\n".join(markdown))

    # =====================================================
    # EXPORT GRAPHS
    # =====================================================

    def _export_graphs(self):

        print("\n📊 Exporting graphs...\n")

        with open(
            "dependency_map.json",
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                self.import_graph,
                f,
                indent=4
            )

        with open(
            "call_graph.json",
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                self.call_graph,
                f,
                indent=4
            )

    # =====================================================
    # TIMESTAMP
    # =====================================================

    def _timestamp(self):

        return datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )


# =========================================================
# MAIN (FIXED PATH)
# =========================================================

if __name__ == "__main__":

    # Get the directory where THIS script is located (tools/)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # Go one level up → project root
    project_root = os.path.dirname(script_dir)
    # Point to the src folder
    src_path = os.path.join(project_root, "src")

    engine = SystemAuditEngine(root_dir=src_path)
    engine.run_full_audit()