from dataclasses import dataclass

from missing_addresses import Coordinate
from .osm_primitive import OsmPrimitive


@dataclass
class MatchInformation:
    osm_primitive: OsmPrimitive
    coordinate: Coordinate
    farFromReference: bool = False
