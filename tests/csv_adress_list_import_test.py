from pathlib import Path

from interactive_diff import *

script_path = Path(__file__).parent.absolute()


def test_read_reference():
    with open(Path(script_path, 'reference_addresses.csv')) as reference_addresses_file:
        addresses = CsvAddressListImport.read_reference(reference_addresses_file)
        assert len(addresses) == 1
        for (a, c) in addresses.items():
            assert a.street != ""
            assert isinstance(a.housenumber, Housenumber)
            assert c is not None


def test_read_mapped():
    with open(Path(script_path, 'mapped_addresses.csv')) as mapped_addresses_file:
        addresses = CsvAddressListImport.read_mapped(mapped_addresses_file)
        assert len(addresses) == 4
        for (a, p) in addresses:
            assert a.street != ""
            assert isinstance(a.housenumber, Housenumber)
            assert p.type in ['node', 'way', 'relation']
            assert isinstance(p.id, int)


def test_read_mapped_with_housenumber_ranges():
    with open(Path(script_path, 'addresses_with_housenumber_ranges.csv')) as addresses_file:
        addresses = CsvAddressListImport.read_mapped(addresses_file)
        assert len(addresses) == 12  # from 4 valid ranges and a single housenumber


def test_read_to_be_ignored():
    with open(Path(script_path, 'addresses_to_be_ignored.csv'), encoding='utf=8') as addresses_file:
        addresses = CsvAddressListImport.read_to_be_ignored(addresses_file)
        assert len(addresses) == 2
        assert addresses[Address('Heumahden', '2')] == \
               IgnoredAddressInformation(False, "building does not exist", IgnoredAddressInformation.parse_ignore_date('2020-05-07'))
        assert addresses[Address('Hauptstraße', '4')] == \
               IgnoredAddressInformation(True, "custom reason", IgnoredAddressInformation.parse_ignore_date('2020-05-01'))
