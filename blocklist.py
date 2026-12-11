"""Per-user "not interested" list: products a shopper chose to hide."""
from __future__ import annotations

_hidden: dict[str, set[str]] = {}


def hide(user_id: str, product_id: str) -> None:
    _hidden.setdefault(user_id, set()).add(product_id)


def hidden_for(user_id: str | None) -> set[str]:
    if not user_id:
        return set()
    return set(_hidden.get(user_id, ()))
