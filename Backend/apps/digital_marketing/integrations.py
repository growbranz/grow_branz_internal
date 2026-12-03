"""Architecture for future Meta (Facebook/Instagram) publishing. NOTHING here publishes externally yet.
See documentation/META_INTEGRATION.md for the credentials and approvals required."""
import os
class IntegrationNotConfigured(Exception): pass
class SocialPublisher:
    platform = ""
    def is_configured(self) -> bool: raise NotImplementedError
    def publish(self, content_item): raise NotImplementedError
class MetaPublisher(SocialPublisher):
    platform = "Meta"
    def is_configured(self): return all(os.environ.get(k) for k in ("META_APP_ID", "META_APP_SECRET", "META_PAGE_ACCESS_TOKEN"))
    def publish(self, content_item):
        if not self.is_configured(): raise IntegrationNotConfigured("Meta credentials are not set.")
        raise NotImplementedError("Meta Graph API publishing is not implemented yet.")
