import json
import time
from collections import defaultdict


class SessionMemoryStore:
    """Mémoire conversationnelle hybride (Redis si dispo, sinon cache en mémoire avec TTL)."""

    def __init__(self, redis_url: str | None = None, max_turns: int = 10, ttl_seconds: int = 1800) -> None:
        self.max_turns = max_turns
        self.ttl_seconds = ttl_seconds
        self._redis = None
        self._local: dict[str, list[dict]] = defaultdict(list)
        self._expiry: dict[str, float] = {}

        if redis_url:
            try:
                import redis
                client = redis.from_url(redis_url, decode_responses=True)
                client.ping()
                self._redis = client
            except Exception:
                self._redis = None

    @property
    def backend_name(self) -> str:
        return "redis" if self._redis is not None else "in-memory"

    def _prune_expired(self, session_id: str) -> None:
        exp = self._expiry.get(session_id)
        if exp is not None and time.time() > exp:
            self._local.pop(session_id, None)
            self._expiry.pop(session_id, None)

    def get_history(self, session_id: str) -> list[dict]:
        if self._redis is not None:
            raw = self._redis.lrange(f"chat:history:{session_id}", 0, -1)
            return [json.loads(item) for item in raw]

        self._prune_expired(session_id)
        return list(self._local.get(session_id, []))

    def append_turn(self, session_id: str, role: str, content: str) -> None:
        entry = {"role": role, "content": content}
        if self._redis is not None:
            key = f"chat:history:{session_id}"
            self._redis.rpush(key, json.dumps(entry, ensure_ascii=False))
            self._redis.ltrim(key, -self.max_turns, -1)
            self._redis.expire(key, self.ttl_seconds)
            return

        self._prune_expired(session_id)
        self._local[session_id].append(entry)
        self._local[session_id] = self._local[session_id][-self.max_turns :]
        self._expiry[session_id] = time.time() + self.ttl_seconds

    def clear(self, session_id: str) -> None:
        if self._redis is not None:
            self._redis.delete(f"chat:history:{session_id}")
            return
        self._local.pop(session_id, None)
        self._expiry.pop(session_id, None)
