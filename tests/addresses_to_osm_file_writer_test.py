from typing import Dict

from interactive_diff.addresses_to_osm_file_writer import AddressesToOsmFileWriter
from interactive_diff.missing_address_information import MissingAddressInformation

from interactive_diff import *


def test_write():
    target_file_name = 'addresses.osm'
    Storage.ensure_deleted(target_file_name)

    addresses: Dict[Address, MissingAddressInformation] = {
        Address('Albrecht-Dürer-Straße', '5'): MissingAddressInformation(Coordinate(5.0, 5.1), None)
    }
    with Storage.open(target_file_name, "w") as target_file:
        AddressesToOsmFileWriter().write_missing(addresses, target_file)

    assert Storage.exists(target_file_name)
    with Storage.open(target_file_name, 'r') as target_file:
        target_file_content: str = target_file.read()
        assert target_file_content.find('Albrecht-Dürer-Straße') >= 0
