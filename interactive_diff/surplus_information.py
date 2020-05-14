from dataclasses import dataclass

from .ignored_address_information import IgnoredAddressInformation
from .osm_primitive import OsmPrimitive


@dataclass
class SurplusInformation:
    osm_primitive: OsmPrimitive
    ignore_information: IgnoredAddressInformation
