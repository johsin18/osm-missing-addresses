from csv import writer
from typing import Dict, TextIO

from missing_addresses import Address, Coordinate


def write_reference_addresses(addresses: Dict[Address, Coordinate], csvfile: TextIO):
    w = writer(csvfile, lineterminator='\n')
    w.writerow(('addr:street', 'addr:housenumber', 'lat', 'lon'))
    sorted_addresses = sorted(list(addresses.keys()), key=lambda row: (row.street, row.housenumber.sort_key()))
    for a in sorted_addresses:
        c = addresses[a]
        w.writerow([a.street, str(a.housenumber), c.lat, c.lon])
