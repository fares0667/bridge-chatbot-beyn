import json
import logging
import threading
import time
from collections import defaultdict

logger = logging.getLogger(__name__)


class SessionMemoryStore:
    """Mémoire conversationnelle hybride, thread-safe et cloisonnée par tenant."""

    def __init__(
        self,
        redis_url: str | None = None,
        max_turns: int = 12,
        ttl_seconds: int = 1800,
    ) -> None:
        self.max_turns = max_turns
        self.ttl_seconds = ttl_seconds
        self._redis = None
        self._lock = threading.Lock()
        self._local: dict[str, list[dict]] = defaultdict(list)
        self._expiry: dict[str, float] = {}

        if redis_url:
            try:
                import redis

                client = redis.from_url(redis_url, decode_responses=True, socket_timeout=2.0)
                client.ping()
                self._redis = client
            except Exception as exc:
                logger.warning("Redis unavailable (%s); falling back to in-memory sessions.", exc)
                self._redis = None

    @property
    def backend_name(self) -> str:
        return "redis" if self._redis is not None else "in-memory"

    @staticmethod
    def _key(session_id: str, tenant_id: str = "BRIDGE") -> str:
        return f"chat:history:{tenant_id.upper()}:{session_id}"

    def _prune_expired_unlocked(self, now: float | None = None) -> None:
        current = time.time() if now is None else now
        expired_keys = [k for k, exp in self._expiry.items() if current > exp]
        for k in expired_keys:
            self._local.pop(k, None)
            self._expiry.pop(k, None)

    def _disable_redis_on_error(self, exc: Exception) -> None:
        logger.warning("Redis error during session operation (%s); switching to in-memory fallback.", exc)
        self._redis = None

    def get_history(self, session_id: str, tenant_id: str = "BRIDGE") -> list[dict]:
        key = self._key(session_id, tenant_id)
        if self._redis is not None:
            try:
                raw = self._redis.lrange(key, 0, -1)
                return [json.loads(item) for item in raw]
            except Exception as exc:
                self._disable_redis_on_error(exc)

        with self._lock:
            self._prune_expired_unlocked()
            return list(self._local.get(key, []))

    def append_turn(
        self,
        session_id: str,
        role: str,
        content: str,
        tenant_id: str = "BRIDGE",
    ) -> None:
        key = self._key(session_id, tenant_id)
        entry = {"role": role, "content": content}
        if self._redis is not None:
            try:
                self._redis.rpush(key, json.dumps(entry, ensure_ascii=False))
                self._redis.ltrim(key, -self.max_turns, -1)
                self._redis.expire(key, self.ttl_seconds)
                return
            except Exception as exc:
                self._disable_redis_on_error(exc)

        with self._lock:
            now = time.time()
            self._prune_expired_unlocked(now)
            self._local[key].append(entry)
            self._local[key] = self._local[key][-self.max_turns :]
            self._expiry[key] = now + self.ttl_seconds

    def clear(self, session_id: str, tenant_id: str = "BRIDGE") -> None:
        key = self._key(session_id, tenant_id)
        if self._redis is not None:
            try:
                self._redis.delete(key)
                return
            except Exception as exc:
                self._disable_redis_on_error(exc)

        with self._lock:
            self._local.pop(key, None)
            self._expiry.pop(key, None)
