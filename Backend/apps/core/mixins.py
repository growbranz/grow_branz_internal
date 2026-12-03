from .audit import audit
class AuditMixin:
    """Audit-logs create/update/delete. Subclasses set extra_create_kwargs() for owner/created_by."""
    def extra_create_kwargs(self): return {}
    def _log(self, action, obj):
        audit(self.request.user, action, getattr(self, "module", ""), obj.__class__.__name__, obj.pk, obj)
    def perform_create(self, s):
        s.save(**self.extra_create_kwargs()); self._log("create", s.instance)
    def perform_update(self, s):
        s.save(); self._log("update", s.instance)
    def perform_destroy(self, inst):
        self._log("delete", inst); inst.delete()
