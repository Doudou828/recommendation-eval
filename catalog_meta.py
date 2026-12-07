"""Product metadata (titles, brands, weights) mirrored from the PIM system."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    id: str
    title: str
    brand: str
    weight_g: int
    tags: tuple[str, ...] = ()


_PRODUCTS = [
    Product("PRODUCT-0", "Stainless Steel Water Bottle 750ml", "Hydra", 380, ("outdoor", "kitchen")),
    Product("PRODUCT-1", "Wireless Earbuds Pro", "Sonix", 60, ("audio", "electronics")),
    Product("PRODUCT-2", "Ceramic Pour-Over Coffee Set", "Brewly", 900, ("kitchen", "coffee")),
    Product("PRODUCT-3", "Trail Running Shoes", "Stride", 640, ("outdoor", "sports")),
    Product("PRODUCT-4", "Cotton Bath Towel Set", "Softa", 1200, ("home", "bath")),
    Product("PRODUCT-5", "Mechanical Keyboard 87-key", "Keyon", 980, ("electronics", "office")),
    Product("PRODUCT-6", "Scented Soy Candle", "Glow", 300, ("home",)),
    Product("PRODUCT-7", "Insulated Camping Mug", "Hydra", 280, ("outdoor", "kitchen")),
    Product("PRODUCT-8", "Desk Lamp with USB-C", "Lumo", 1100, ("office", "home")),
    Product("PRODUCT-9", "Yoga Mat 6mm", "Stride", 1500, ("sports",)),
]

BY_ID: dict[str, Product] = {p.id: p for p in _PRODUCTS}


def get(product_id: str) -> Product | None:
    return BY_ID.get(product_id)


def all_products() -> list[Product]:
    return list(_PRODUCTS)


def by_tag(tag: str) -> list[str]:
    return [p.id for p in _PRODUCTS if tag in p.tags]
