import logging

import httpx

from backend.rag.config import settings
from backend.router.intent import Intent

logger = logging.getLogger(__name__)


class BridgeAnalyticsClient:
    """Client REST en lecture seule vers les endpoints Analytics Bridge.

    Fail-closed : si BRIDGE_API_BASE_URL est configuré sans JWT utilisateur
    et que ALLOW_MOCK_ANALYTICS est False, ne renvoie JAMAIS de faux solde.
    """

    def __init__(self) -> None:
        self.base_url = (settings.bridge_api_base_url or "").rstrip("/")
        self.service_key = settings.bridge_internal_api_key or ""
        self.allow_mock = settings.allow_mock_analytics
        self._endpoint_map = {
            Intent.ANALYTICS_BALANCE: "/api/v1/analytics/balance",
            Intent.ANALYTICS_MONTHLY_SPEND: "/api/v1/analytics/monthly-spend",
            Intent.ANALYTICS_CATEGORIES: "/api/v1/analytics/categories",
        }

    @property
    def mode(self) -> str:
        if self.base_url:
            return "live"
        return "mock" if self.allow_mock else "disabled"

    def _headers(self, user_jwt: str | None) -> dict[str, str]:
        headers: dict[str, str] = {"Accept": "application/json"}
        if user_jwt:
            headers["Authorization"] = f"Bearer {user_jwt}"
        if self.service_key:
            headers["X-Service-Key"] = self.service_key
        return headers

    async def fetch(
        self,
        intent: Intent,
        user_jwt: str | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> dict:
        if self.base_url:
            if not user_jwt:
                return {
                    "mocked": False,
                    "status": "auth_required",
                }
            path = self._endpoint_map.get(intent)
            if not path:
                return {"mocked": False, "status": "lookup_failed"}

            try:
                if client is not None:
                    resp = await client.get(
                        f"{self.base_url}{path}",
                        headers=self._headers(user_jwt),
                        timeout=10.0,
                    )
                else:
                    async with httpx.AsyncClient(timeout=10.0) as tmp:
                        resp = await tmp.get(
                            f"{self.base_url}{path}",
                            headers=self._headers(user_jwt),
                        )
                resp.raise_for_status()
                payload = resp.json()
                payload["mocked"] = False
                return payload
            except Exception as exc:
                logger.warning("Analytics lookup failed for %s: %s", intent.value, exc)
                return {
                    "error": str(exc),
                    "mocked": False,
                    "status": "lookup_failed",
                }

        if not self.allow_mock:
            return {"mocked": False, "status": "auth_required"}

        return self._mock_response(intent)

    @staticmethod
    def _mock_response(intent: Intent) -> dict:
        if intent == Intent.ANALYTICS_BALANCE:
            return {
                "mocked": True,
                "status": "ok",
                "message": "Voici le solde actuel de votre compte courant :",
                "card": {
                    "type": "balance",
                    "label": "Compte courant · •••• 4821",
                    "value": "124 500,00 DZD",
                    "subtitle": "Solde disponible · Donnée en lecture seule (mode démo)",
                },
            }

        if intent == Intent.ANALYTICS_MONTHLY_SPEND:
            return {
                "mocked": True,
                "status": "ok",
                "message": "Sur les 3 derniers mois, vos dépenses moyennes sont estimées à :",
                "card": {
                    "type": "monthly_spend",
                    "label": "Moyenne mensuelle · 3 derniers mois",
                    "value": "48 320,00 DZD",
                    "subtitle": "Calculé en lecture seule via l'API Analytics (mode démo)",
                },
            }

        return {
            "mocked": True,
            "status": "ok",
            "message": "Voici la répartition principale de vos dépenses ce mois-ci :",
            "card": {
                "type": "categories",
                "label": "Top catégories · Mois en cours",
                "value": "48 320,00 DZD",
                "subtitle": "Donnée en lecture seule (mode démo)",
                "breakdown": [
                    {"name": "Alimentation & courses", "amount": "19 400,00 DZD", "percent": 40},
                    {"name": "Factures & télécoms", "amount": "12 100,00 DZD", "percent": 25},
                    {"name": "Transport", "amount": "9 650,00 DZD", "percent": 20},
                    {"name": "Autres", "amount": "7 170,00 DZD", "percent": 15},
                ],
            },
        }
