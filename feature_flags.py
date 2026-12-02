"""Static feature flags with percentage rollouts (stable per user)."""
from __future__ import annotations

import hashlib

# flag -> rollout percent (0-100)
_FLAGS: dict[str, int] = {
    "new_checkout_banner": 0,
    "reviews_widget": 100,
    "similar_items_v2": 25,
    "shipping_estimate": 100,
}


def bucket(user_id: str, flag: str) -> int:
    """Stable 0-99 bucket for (user, flag)."""
    digest = hashlib.sha256(f"{flag}:{user_id}".encode()).hexdigest()
    return int(digest[:8], 16) % 100


def enabled(flag: str, user_id: str | None = None) -> bool:
    pct = _FLAGS.get(flag, 0)
    if pct >= 100:
        return True
    if pct <= 0 or not user_id:
        return False
    return bucket(user_id, flag) < pct


def all_flags() -> dict[str, int]:
    return dict(_FLAGS)
