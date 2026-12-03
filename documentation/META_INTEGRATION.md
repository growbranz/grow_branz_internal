# Meta (Facebook / Instagram) integration - NOT IMPLEMENTED
The app only tracks and schedules content internally. `apps/digital_marketing/integrations.py` holds the placeholder interface.
Needed before implementing: a Meta developer app + Business verification; Facebook Page + Instagram Professional account linked to it;
permissions `pages_manage_posts`, `pages_read_engagement`, `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights`
(App Review required); long-lived Page access tokens; env vars META_APP_ID, META_APP_SECRET, META_PAGE_ACCESS_TOKEN.
Publishing and analytics sync must run as Celery tasks and must only set status=Published after a successful API response.
