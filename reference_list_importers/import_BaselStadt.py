from csv import DictReader
from typing import Dict

from missing_addresses import Address, Housenumber, Coordinate, InvalidHousenumber
from reference_list_importers import write_reference_addresses, SwitzerlandLv95Projection

# download "Gebäudeadressen" from Geodaten-Shop of Kanton Basel-Stadt as "Ascii (Text)", "kompletter Datensatz"
# unpack into places/BaselStadt and run this script there

def extract_coordinate(coordinate_string):
    if isinstance(coordinate_string, str):
        return float(coordinate_string)
    else:
        return coordinate_string


if __name__ == '__main__':
    with open("Datenmarkt.csv", encoding='cp1252') as f:
        csv_file = DictReader(f, delimiter=';')
        addresses = {}
        projection = SwitzerlandLv95Projection()
        count: int = 0
        duplicates: int = 0
        row: Dict
        for row in csv_file:
            try:
                street_name: str = str(row.get('Strassenname'))
                address = Address(street_name, Housenumber(str(row.get('Hausnummerkey'))))
                x = extract_coordinate(row.get('Coord_X'))
                y = extract_coordinate(row.get('Coord_Y'))
                status: int = int(row.get('Gebaeudestatus'))
                if status not in [1003, 1004]:  # im Bau, fertiggestellt
                    continue
                (lat, lon) = projection.project_to_latlon(x, y)
                if address in addresses:
                    print(f'Duplicate {address}')
                    duplicates = duplicates + 1
                addresses[address] = Coordinate(lat, lon)
                count = count + 1
            except InvalidHousenumber as i:
                print(f'Invalid housenumber "{i.input_string}": {i.message} {row}"')
                # skip this address, continue with others

    print(f'Read {count} addresses, found {duplicates} duplicates, writing {len(addresses)} unique addresses..')

    with open('reference_addresses.csv', 'w', newline='', encoding='utf-8') as reference_address_file:
        write_reference_addresses(addresses, reference_address_file)
