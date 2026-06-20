import os
from csv import DictReader
from typing import Dict

from missing_addresses import Address, Housenumber, Coordinate, InvalidHousenumber
from reference_list_importers import write_reference_addresses, BadenWuerttembergProjection

# Source: Adressregister Baden-Württemberg ("Georeferenzierung von Adressen und Gebäuden")
# Download "adressen-bw.txt" from https://www.lgl-bw.de/Produkte/Open-Data/
# Place the file in the reference_list_importers/ directory and run this script via:
#   python -m reference_list_importers.import_WeilAmRhein
# Output is written to places/WeilAmRhein/reference_addresses.csv

MUNICIPALITY = 'Weil am Rhein'
_HERE = os.path.dirname(__file__)
INPUT_FILE = os.path.join(_HERE, '../places/WeilAmRhein/adressen-bw.txt')
OUTPUT_FILE = os.path.join(_HERE, '..', 'places', 'WeilAmRhein', 'reference_addresses.csv')


def build_housenumber(hnr: str, adz: str) -> str:
    """Combine base housenumber and optional suffix into a single housenumber string."""
    if not adz:
        return hnr
    if adz.isalpha():
        return hnr + adz  # e.g. "26a"
    return hnr + '/' + adz  # e.g. "26/1"


if __name__ == '__main__':
    addresses: Dict[Address, Coordinate] = {}
    projection = BadenWuerttembergProjection()
    count = 0
    duplicates = 0
    skipped_quality = 0
    skipped_invalid = 0

    with open(INPUT_FILE, encoding='utf-8') as f:
        csv_file = DictReader(f, delimiter=';')
        for row in csv_file:
            if row['gmd'] != MUNICIPALITY:
                continue

            # Skip rows without a real housenumber (quality C uses coordinate-derived identifiers)
            if row['qua'] == 'C':
                skipped_quality += 1
                continue

            try:
                housenumber_str = build_housenumber(row['hnr'].strip(), row['adz'].strip())
                street = row['str'].replace('Dr. Peter-Willmann-Allee', 'Dr.-Peter-Willmann-Allee')
                address = Address(street, Housenumber(housenumber_str))
                easting = float(row['ostwert'])
                northing = float(row['nordwert'])
                (lat, lon) = projection.project_to_latlon(easting, northing)
                if address in addresses:
                    duplicates += 1
                addresses[address] = Coordinate(lat, lon)
                count += 1
            except InvalidHousenumber as e:
                print(f'Invalid housenumber "{e.input_string}": {e.message} – {row}')
                skipped_invalid += 1

    print(f'Read {count} addresses, {duplicates} duplicates, '
          f'{skipped_quality} skipped (quality C), {skipped_invalid} skipped (invalid housenumber). '
          f'Writing {len(addresses)} unique addresses.')

    with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as reference_address_file:
        write_reference_addresses(addresses, reference_address_file)