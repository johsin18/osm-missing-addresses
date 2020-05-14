from typing import Dict

from dbfread import DBF

from missing_addresses import Address, Housenumber, Coordinate, InvalidHousenumber
from reference_list_importers import write_reference_addresses, SwitzerlandLv95Projection


def extract_coordinate(coordinate_string):
    if isinstance(coordinate_string, str):
        return coordinate_string.replace('.', '')
    else:
        return coordinate_string


if __name__ == '__main__':
    addresses = {}
    projection = SwitzerlandLv95Projection()
    count: int = 0
    duplicates: int = 0
    for f in ['2701.dbf', '2702.dbf', '2703.dbf']:
        table = DBF(f, load=True, encoding='utf-8')
        row: Dict
        for row in table.records:
            try:
                street_name: str = str(row.get('STRNAME'))
                address = Address(street_name, Housenumber(str(row.get('DEINR'))))
                x = extract_coordinate('0')
                y = extract_coordinate('0')
                (lat, lon) = projection.project_to_latlon(x, y)
                if address in addresses:
                    print(f'Duplicate {address}')
                    duplicates = duplicates + 1
                addresses[address] = Coordinate(lat, lon)
                count = count + 1
            except InvalidHousenumber as i:
                print(f'Invalid housenumber "{i.input_string}": {i.message}"')
                # skip this address, continue with others

    print(f'Read {count} addresses, found {duplicates} duplicates, writing {len(addresses)} unique addresses.')

    with open('reference_addresses_2701.csv', 'w', newline='', encoding='utf-8') as reference_address_file:
        write_reference_addresses(addresses, reference_address_file)
