from reference_list_importers import *
from pathlib import Path


script_path = Path(__file__).parent.absolute()


def test_save_reference():
    addresses = {Address('Hauptstraße', '23'): Coordinate(48.5, 8.5)}
    target_file_path = str(script_path) + Storage.separator() + 'reference_addresses.csv'
    with Storage.open(target_file_path, 'w') as target_file:
        write_reference_addresses(addresses, target_file)

    assert Storage.exists(target_file_path)
    with Storage.open(target_file_path, 'r') as f:
        target_file_content: str = f.read()
        assert target_file_content == \
'''\
addr:street,addr:housenumber,lat,lon
Hauptstraße,23,48.5,8.5
'''
