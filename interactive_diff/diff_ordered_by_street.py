from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from missing_addresses import *
from .address_diff_computation import AddressDiff
from .match_information import MatchInformation
from .missing_address_information import MissingAddressInformation
from .surplus_information import SurplusInformation

HILBERT_CURVE_DIMENSION = 20  # points being mapped to the same position are less than 40m apart


@dataclass()
class StreetDiff:
    matches: Dict[Address, MatchInformation]
    missing: Dict[Address, MissingAddressInformation]
    surplus: List[Tuple[Address, SurplusInformation]]
    position: int
    num_missing_not_ignored: int
    num_surplus_not_ignored: int


class DiffOrderedByStreet:

    @staticmethod
    def xy_to_hilbert(x, y, order):
        """Convert (x, y) in [0, 2^order) to Hilbert curve distance d."""
        d = 0
        s = 2 ** (order - 1)
        while s > 0:
            rx = 1 if (x & s) > 0 else 0
            ry = 1 if (y & s) > 0 else 0
            d += s * s * ((3 * rx) ^ ry)
            # Rotate/reflect quadrant
            if ry == 0:
                if rx == 1:
                    x = s - 1 - x
                    y = s - 1 - y
                x, y = y, x
            s //= 2
        return d

    @staticmethod
    def coord_to_space_filling_curve_position(coordinate: Coordinate) -> int:
        lat = coordinate.lat
        if lat < 0:
            lat = lat + 180
        lat = int(lat * (2 ** HILBERT_CURVE_DIMENSION / 180))

        lon = coordinate.lon
        if lon < 0:
            lon = lon + 360
        lon = int(lon * (2 ** HILBERT_CURVE_DIMENSION / 360))

        return DiffOrderedByStreet.xy_to_hilbert(lat, lon, HILBERT_CURVE_DIMENSION)

    def create_view(self, diff: AddressDiff) -> Dict[str, StreetDiff]:
        """

        :param diff: diff to create view on
        :return: mapping from street to results per street
        """
        streets = {}

        a: Address
        for a, i in diff.matches.items():
            street_diff: StreetDiff = DiffOrderedByStreet.get_or_create_street_diff(a.street, streets)
            street_diff.matches[a] = i
            if street_diff.position == -1:
                street_diff.position = self.coord_to_space_filling_curve_position(i.coordinate)

        for a, m in diff.missing.items():
            street_diff: StreetDiff = DiffOrderedByStreet.get_or_create_street_diff(a.street, streets)
            street_diff.missing[a] = m
            if street_diff.position == -1:
                street_diff.position = self.coord_to_space_filling_curve_position(m.coordinate)

        si: SurplusInformation
        for (a, si) in diff.surplus:
            street_diff: StreetDiff = DiffOrderedByStreet.get_or_create_street_diff(a.street, streets)
            street_diff.surplus.append((a, si))

        sd: StreetDiff
        for sd in streets.values():
            m: MissingAddressInformation
            sd.num_missing_not_ignored = len([a for (a, m) in sd.missing.items() if m.ignore_information is None])
            s: SurplusInformation
            sd.num_surplus_not_ignored = len([a for (a, s) in sd.surplus if s.ignore_information is None])

        return streets

    @staticmethod
    def get_or_create_street_diff(street_name: str, streets):
        assert isinstance(street_name, str)
        if street_name not in streets:
            streets[street_name] = StreetDiff({}, {}, [], -1, -1, -1)
        street_diff: StreetDiff = streets[street_name]
        return street_diff
