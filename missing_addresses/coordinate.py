from dataclasses import dataclass


@dataclass()
class Coordinate:
    """Coordinate of an address, comprised of latitude and longitude"""
    lat: float
    lon: float


def export(lat_or_lon: float) -> str:
    """Export to sensible precision, which is 7 digits after the comma (if needed)."""
    return f'{lat_or_lon:3.7f}'.rstrip("0")
