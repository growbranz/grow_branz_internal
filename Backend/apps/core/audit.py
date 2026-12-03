def audit(user, action, module="", model="", record_id="", detail=""):
    from .models import AuditLog
    AuditLog.objects.create(user=user if user is not None and getattr(user, "pk", None) else None, action=action,
        module=module, model=model, record_id=str(record_id), detail=str(detail)[:300])
