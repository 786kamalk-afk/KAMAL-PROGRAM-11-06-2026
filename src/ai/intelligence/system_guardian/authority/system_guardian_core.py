class SystemGuardian:

    def __init__(self):
        self.health_monitor = CodeHealthMonitor()
        self.dependency_watcher = DependencyWatcher()
        self.import_repair = ImportPathRepairAgent()
        self.anomaly_detector = RuntimeAnomalyDetector()
        self.patch_engine = AutoPatchEngine()
        self.regression_guard = RegressionGuard()
        self.reporter = SystemReporter()

    def observe(self):
        issues = []
        issues += self.health_monitor.scan()
        issues += self.dependency_watcher.scan()
        issues += self.anomaly_detector.scan()
        return issues

    def heal(self, issues):
        for issue in issues:
            self.patch_engine.apply_fix(issue)

    def report(self):
        return self.reporter.generate()
