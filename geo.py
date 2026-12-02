"""Coarse geo lookup: client IP -> sales region, used for tax and shipping."""
from __future__ import annotations

import ipaddress

DEFAULT_REGION = "CN-NORTH"

# (network, region) — most specific first; maintained by the network team
_NETWORKS: list[tuple[str, str]] = [
    ("10.20.0.0/16", "CN-EAST"),
    ("10.30.0.0/16", "CN-SOUTH"),
    ("10.0.0.0/8", "CN-NORTH"),
    ("172.16.0.0/12", "HK"),
    ("192.168.0.0/16", "CN-NORTH"),
]

REGIONS = ("CN-NORTH", "CN-EAST", "CN-SOUTH", "HK")

_parsed = [(ipaddress.ip_network(net), region) for net, region in _NETWORKS]


def region_of(ip: str | None) -> str:
    if not ip:
        return DEFAULT_REGION
    try:
        addr = ipaddress.ip_address(ip.strip())
    except ValueError:
        return DEFAULT_REGION
    for net, region in _parsed:
        if addr in net:
            return region
    return DEFAULT_REGION
