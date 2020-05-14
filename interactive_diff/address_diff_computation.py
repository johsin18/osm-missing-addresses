import math
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Tuple, List

from missing_addresses import Address, Coordinate
from .ignored_address_information import IgnoredAddressInformation
from .match_information import MatchInformation
from .missing_address_information import MissingAddressInformation
from .osm_primitive import OsmPrimitive
from .surplus_information import SurplusInformation


@dataclass
class AddressDiff:
    """
    Diff between reference and mapped set of addresses.
    """
    matches: Dict[Address, MatchInformation]
    missing: Dict[Address, MissingAddressInformation]
    surplus: List[Tuple[Address, SurplusInformation]]  # can have multiple surplus for an address, e.g. a building outline and an office
    num_reference: int
    num_matches: int
    num_missing_not_ignored: int
    num_missing_ignored: int
    num_surplus_not_ignored: int
    num_surplus_ignored: int
    coverage_in_percent: str


@dataclass
class AddressDiffMetaData:
    """Metadata for the diff between reference and mapped set of addresses, e.g. dates of the input data."""
    area_name: str
    generation_date: datetime
    mapped_date: datetime
    reference_date: datetime


def distance_meters(lat1, lon1, lat2, lon2):
    lat_mean = math.radians((lat1 + lat2) / 2)
    dy = (lat2 - lat1) * 111_320
    dx = (lon2 - lon1) * 111_320 * math.cos(lat_mean)
    return math.sqrt(dx ** 2 + dy ** 2)

def too_far_apart(reference_address_position, mapped_address_position: Coordinate) -> bool:
    return distance_meters(reference_address_position.lat, reference_address_position.lon, mapped_address_position.lat, mapped_address_position.lon) > 50

class AddressDiffComputation:
    @staticmethod
    def compute(reference: Dict[Address, Coordinate], mapped: List[Tuple[Address, OsmPrimitive]],
                ignored: Dict[Address, IgnoredAddressInformation]) -> AddressDiff:
        """
        :param reference: reference set of addresses
        :param mapped: addresses mappedly contained in OpenStreetMap
        :param ignored: addresses to be ignored
        :return: address diff
        """
        assert isinstance(reference, dict)
        assert isinstance(mapped, list)
        assert isinstance(ignored, dict)

        matches = {}
        surplus = []
        for (a, p) in mapped:
            if a in reference:
                reference_address_position = reference[a]
                matches[a] = MatchInformation(p, reference_address_position, too_far_apart(reference_address_position, p.coordinate))
            else:
                ignore_information = ignored.get(a, None)
                surplus.append((a, SurplusInformation(p, ignore_information)))

        mapped_set = set()
        for (a, c) in mapped:
            mapped_set.add(a)

        missing = {}
        for a, c in reference.items():
            if a not in mapped_set:
                ignore_information = ignored.get(a, None)
                missing[a] = MissingAddressInformation(c, ignore_information)

        num_matches: int = len(matches)
        num_missing_not_ignored: int = len([a for a in missing.values() if a.ignore_information is None])
        s: SurplusInformation
        num_surplus_not_ignored: int = len([a for (a, s) in surplus if s.ignore_information is None])
        num_reference_without_ignored = len(matches) + num_missing_not_ignored

        coverage_in_percent = f'{num_matches / num_reference_without_ignored * 100:5.1f}%'
        if coverage_in_percent == '100.0%' and num_matches < num_reference_without_ignored:
            coverage_in_percent = ' 99.9%'
        return AddressDiff(matches,  missing, surplus, len(reference), num_matches,
                           num_missing_not_ignored, len(missing) - num_missing_not_ignored,
                           num_surplus_not_ignored, len(surplus) - num_surplus_not_ignored,
                           coverage_in_percent)

    def pretty_diff(self, reference, mapped, ignored) -> AddressDiff:
        print(f"reference       {len(reference):>6} addresses")
        print(f"mapped          {len(mapped):>6} addresses")
        diff = self.compute(reference, mapped, ignored)
        print(f"missing         {len(diff.missing):>6} addresses")
        print(f"ign missing     {diff.num_missing_not_ignored:>6} addresses")
        print(f"surplus         {len(diff.surplus):>6} addresses")
        print(f"identical       {diff.num_matches:>6} addresses")
        print(f"coverage        {diff.coverage_in_percent}")
        return diff
