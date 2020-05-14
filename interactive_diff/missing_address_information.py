from dataclasses import dataclass

from missing_addresses import Coordinate
from .ignored_address_information import IgnoredAddressInformation


@dataclass()
class MissingAddressInformation:
    coordinate: Coordinate
    ignore_information: IgnoredAddressInformation
