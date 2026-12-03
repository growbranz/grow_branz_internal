# API overview (full schema: documentation/openapi.yml, live Swagger UI at /api/docs/)
Auth: POST /api/auth/login/, /refresh/, /forgot-password/, /reset-password/, /change-password/; GET/PATCH /api/auth/me/
Settings: /api/users/ (+ /{id}/activate|deactivate|reset-password|permissions), /api/roles/, /api/permissions/, /api/audit-logs/, /api/notifications/ (+ read, read-all, generate, unread-count)
Dashboard: /api/dashboard/, /api/crm/dashboard/, /api/personal/dashboard/, /api/marketing/dashboard/
CRM: /api/crm/leads/ (+ /{id}/convert/), contacts, customers (+ /{id}/history/), quotations (+ /{id}/pdf/), invoices (+ /{id}/pdf/), payments
Personal: /api/personal/{goals,yearly-goals,monthly-goals,weekly-tasks,job-applications,dream-companies,expenses,assets}/
Marketing: /api/marketing/{clients,content,campaigns}/, /calendar/?month=YYYY-MM, /reports/?client=&month=YYYY-MM|year=
Exports: GET /api/reports/ lists allowed reports; GET /api/reports/<name>/?file=xlsx|pdf&month=YYYY-MM&year=&status=...
Pagination: ?page=&page_size= (max 500). Search: ?search=. Filters: field names; date ranges via ?field__gte= / ?field__lte= where listed.
