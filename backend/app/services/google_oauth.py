"""
Minimal Google OAuth 2.0 authorization-code client.

Deliberately hand-rolled instead of pulling in authlib: MeshPilot
only needs two calls (token exchange, userinfo fetch), and keeping it
this small means no extra dependency surface to audit.
"""

import httpx

from app.config import get_settings
from app.core.exceptions import AuthenticationError

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"

SCOPES = ["openid", "email", "profile"]


class GoogleOAuthClient:
    def __init__(self) -> None:
        settings = get_settings()
        self.client_id = settings.GOOGLE_CLIENT_ID
        self.client_secret = settings.GOOGLE_CLIENT_SECRET
        self.redirect_uri = settings.GOOGLE_REDIRECT_URI

    def _require_configured(self) -> None:
        if not (self.client_id and self.client_secret and self.redirect_uri):
            raise AuthenticationError(
                "Google OAuth is not configured on this server. "
                "Set GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, and GOOGLE_REDIRECT_URI."
            )

    def build_authorization_url(self) -> str:
        self._require_configured()
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": " ".join(SCOPES),
            "access_type": "offline",
            "prompt": "consent",
        }
        query = "&".join(f"{key}={value}" for key, value in params.items())
        return f"{GOOGLE_AUTH_URL}?{query}"

    async def exchange_code_for_userinfo(self, code: str) -> dict:
        self._require_configured()

        async with httpx.AsyncClient(timeout=10.0) as client:
            token_response = await client.post(
                GOOGLE_TOKEN_URL,
                data={
                    "code": code,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "redirect_uri": self.redirect_uri,
                    "grant_type": "authorization_code",
                },
            )
            if token_response.status_code != 200:
                raise AuthenticationError("Failed to exchange Google authorization code.")

            access_token = token_response.json().get("access_token")
            if not access_token:
                raise AuthenticationError("Google did not return an access token.")

            userinfo_response = await client.get(
                GOOGLE_USERINFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if userinfo_response.status_code != 200:
                raise AuthenticationError("Failed to fetch Google user info.")

            return userinfo_response.json()
