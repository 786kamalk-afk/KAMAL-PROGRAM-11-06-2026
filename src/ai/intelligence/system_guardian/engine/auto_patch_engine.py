class AutoPatchEngine:

    def apply_fix(self, issue):

        if issue.type == "IMPORT_ERROR":
            self.fix_import(issue)

        if issue.type == "MISSING_METHOD":
            self.stub_method(issue)

        if issue.type == "SIGNATURE_MISMATCH":
            self.align_signature(issue)
