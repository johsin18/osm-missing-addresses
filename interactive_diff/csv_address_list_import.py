from typing import Dict, List, Tuple, TextIO

import csv

from missing_addresses import Address, Housenumber, Coordinate, InvalidHousenumber
from .housenumber_range_expander import HousenumberRangeExpander
from .ignored_address_information import IgnoredAddressInformation
from .osm_primitive import OsmPrimitive


class CsvAddressListImport:
    @staticmethod
    def read_reference(file: TextIO) -> Dict[Address, Coordinate]:
        reader = csv.DictReader(file)
        addresses = {}
        row: Dict
        for row in reader:
            try:
                addresses[CsvAddressListImport.get_address(row)] = Coordinate(float(row.get('lat')), float(row.get('lon')))
            except InvalidHousenumber as i:
                print(f'Invalid housenumber "{i.input_string}": {i.message} {row}"')
                # skip this address, continue with others

        return addresses

    @staticmethod
    def read_mapped(file: TextIO) -> List[Tuple[Address, OsmPrimitive]]:
        reader = csv.DictReader(file)
        addresses = []
        row: Dict
        for row in reader:
            try:
                addresses_for_housenumber = CsvAddressListImport.get_addresses(row)
                for a in addresses_for_housenumber:
                    addresses.append((a, OsmPrimitive(row.get('@type'), int(row.get('@id')), float(row.get('@lat')), float(row.get('@lon')))))
            except InvalidHousenumber as i:
                print(f'Invalid housenumber "{i.input_string}": {i.message}" {row}')
                # skip this address, continue with others

        return addresses

    @staticmethod
    def read_to_be_ignored(file: TextIO) -> Dict[Address, IgnoredAddressInformation]:
        reader = csv.DictReader(file)
        addresses = {}
        row: Dict
        for row in reader:
            ignore_date_string: str = row.get('ignore_date')
            try:
                ignore_date = IgnoredAddressInformation.parse_ignore_date(ignore_date_string)
            except (ValueError, TypeError):
                print(f'To be ignored address has invalid ignore date "{ignore_date_string}", so we assume 2020-05-01')
                ignore_date = IgnoredAddressInformation.parse_ignore_date('2020-05-01')
            try:
                addresses[CsvAddressListImport.get_address(row)] = \
                    IgnoredAddressInformation(bool(row.get('exists').lower() == "true"), row.get('reason'), ignore_date)
            except InvalidHousenumber as i:
                print(f'Invalid housenumber "{i.input_string}": {i.message} {row}"')
                # skip this address, continue with others

        return addresses

    @staticmethod
    def get_address(row) -> Address:
        return CsvAddressListImport.get_addresses(row)[0]

    @staticmethod
    def get_addresses(row) -> list:
        street: str = row.get('addr:street')
        if street is None or street == "":
            street = row.get('addr:place', "")
        housenumber_string = str(row['addr:housenumber'])
        try:
            housenumber = Housenumber(housenumber_string)
            return [Address(street, housenumber)]

        except InvalidHousenumber as i:
            housenumbers = HousenumberRangeExpander.expand(housenumber_string)
            if len(housenumbers) == 0:
                raise i
            return [Address(street, h) for h in housenumbers]
