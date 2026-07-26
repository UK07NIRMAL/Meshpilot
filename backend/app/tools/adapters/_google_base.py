"""
Shared base for the three Google-backed adapters.

KNOWN GAP: MeshPilot's current OAuth flow (Milestone 4) only requests
`openid email profile` and doesn't persist a refresh token per user —
it's enough to authenticate a user, not enough to act on their Gmail/
Drive/Calendar later. These adapters accept a bare access token at
call time instead of pretending that gap doesn't exist. Wiring them to
real per-user, refreshable credentials needs: (1) requesting the
gmail/drive/calendar scopes during the OAuth consent step, (2) a
column to store the encrypted refresh token on `User`, and (3) a
token-refresh helper here. That's real follow-up work, not done in
this milestone.
"""

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import Resource, build


class GoogleAdapterBase:
    google_api_service_name: str
    google_api_version: str

    def __init__(self, access_token: str):
        self._access_token = access_token

    def _get_client(self) -> Resource:
        credentials = Credentials(token=self._access_token)
        return build(self.google_api_service_name, self.google_api_version, credentials=credentials)
