import time

from backend.memory.session import SessionMemoryStore
from backend.security.rate_limit import SlidingWindowRateLimiter


def test_session_store_tenant_isolation_and_ttl_pruning():
    store = SessionMemoryStore(redis_url=None, max_turns=4, ttl_seconds=1)
    store.append_turn("s1", "user", "Bonjour BNA", tenant_id="BNA")
    store.append_turn("s1", "user", "Bonjour BEA", tenant_id="BEA")

    assert len(store.get_history("s1", tenant_id="BNA")) == 1
    assert store.get_history("s1", tenant_id="BNA")[0]["content"] == "Bonjour BNA"
    assert store.get_history("s1", tenant_id="BEA")[0]["content"] == "Bonjour BEA"

    time.sleep(1.05)
    # Trigger prune via another session write
    store.append_turn("s2", "user", "New", tenant_id="BRIDGE")
    assert "chat:history:BNA:s1" not in store._local
    assert "chat:history:BEA:s1" not in store._local


def test_rate_limiter_sliding_window():
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=60)
    ok1, _ = limiter.allow("client-1")
    ok2, _ = limiter.allow("client-1")
    ok3, retry = limiter.allow("client-1")
    assert ok1 is True and ok2 is True
    assert ok3 is False and retry >= 1
