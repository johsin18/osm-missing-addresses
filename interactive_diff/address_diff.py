from datetime import datetime
from typing import List, Tuple
from csv import writer

from typing import IO, TextIO

from missing_addresses import Address, Storage
from . import OsmPrimitive
from .address_diff_computation import AddressDiffMetaData, AddressDiffComputation
from .addresses_to_osm_file_writer import AddressesToOsmFileWriter
from .addresses_to_kml_file_writer import AddressesToKmlFileWriter
from .csv_address_list_import import CsvAddressListImport
from .diff_ordered_by_street import DiffOrderedByStreet
from .overpass_address_list_import import OverpassAddressListImport
from .place import Place
from .street_ordered_html_summary import StreetOrderedHtmlSummary


def compute_complete_address_diff(place: Place) -> None:
    """
    Compute the diff of the reference address set and the addresses mappedly covered by the latest state of the
    OpenStreetMap map.
    """
    print(f'Computing diff for {place.name} on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')

    reference_addresses_file_name = 'reference_addresses.csv'
    print(f'Reading reference addresses from {reference_addresses_file_name}...')
    reference_addresses_file: TextIO
    with Storage.open(place.directory() + reference_addresses_file_name, 'r') as reference_addresses_file:
        reference = CsvAddressListImport.read_reference(reference_addresses_file)
        reference_date: datetime = Storage.modified_time(place.directory() + reference_addresses_file_name)

    mapped_addresses_file_name = 'mapped_addresses.csv'
    if place.area_id is not None and place.area_id >= 0:
        print(f'Getting mapped addresses of area {place.area_id} from Overpass...')
        mapped: List[Tuple[Address, OsmPrimitive]] = OverpassAddressListImport().read(place.area_id, print_query=True)
        with Storage.open(place.directory() + mapped_addresses_file_name, 'w') as file:
            write_mapped(mapped, file)
        mapped_date: datetime = datetime.now()
    else:
        with Storage.open(place.directory() + mapped_addresses_file_name, 'r') as mapped_addresses_file:
            mapped = CsvAddressListImport.read_mapped(mapped_addresses_file)
        mapped_date: datetime = Storage.modified_time(place.directory() + mapped_addresses_file_name)

    diff_metadata = AddressDiffMetaData(place.name, datetime.now(), mapped_date, reference_date)

    addresses_to_ignore_file_name = 'addresses_to_ignore.csv'
    print(f'Reading addresses to ignore from {addresses_to_ignore_file_name}...')
    addresses_to_ignore_file: TextIO
    with Storage.open(place.directory() + addresses_to_ignore_file_name, 'r') as addresses_to_ignore_file:
        ignored = CsvAddressListImport.read_to_be_ignored(addresses_to_ignore_file)

    print("Computing diff...")
    diff = AddressDiffComputation().compute(reference, mapped, ignored)

    missing_addresses_file_name = 'missing_addresses.osm'
    print(f'Writing missing addresses to {missing_addresses_file_name}')
    missing_addresses_file: TextIO
    with Storage.open(place.directory() + missing_addresses_file_name, "w") as missing_addresses_file:
        AddressesToOsmFileWriter().write_missing(diff.missing, missing_addresses_file)

    kml_file_name = 'missing_and_surplus.kml'
    print(f'Writing missing and surplus addresses to {kml_file_name}')
    kml_file: TextIO
    with Storage.open(place.directory() + kml_file_name, "w") as kml_file:
        AddressesToKmlFileWriter().write(diff.missing, diff.surplus, place.name, kml_file)
    # served through the wsgi application, since static files under places/ are not directly web-accessible
    kml_download_url = f'index.py/?place={place.id}&query=kml'
    kml_download_filename = f'{place.id}_{kml_file_name}'  # what the browser suggests as the saved file's name

    diff_ordered_by_streets = DiffOrderedByStreet().create_view(diff)
    summary_html_file_name = 'street_ordered_html_summary.html'
    print(f'Writing summary ordered by street to {summary_html_file_name}...')
    summary_file: TextIO
    with Storage.open(place.directory() + summary_html_file_name, "w") as summary_file:
        StreetOrderedHtmlSummary().write(diff_ordered_by_streets, diff, diff_metadata, summary_file,
                                         place.allow_import, kml_download_url, kml_download_filename)
    print('Done.')


def write_mapped(addresses: List[Tuple[Address, OsmPrimitive]], csvfile: IO):
    w = writer(csvfile, lineterminator='\n')
    w.writerow(('addr:street', 'addr:place', 'addr:housenumber', '@type', '@id', '@lat', '@lon'))
    for (a, p) in addresses:
        w.writerow([a.street, '', str(a.housenumber), p.type, p.id, p.coordinate.lat, p.coordinate.lon])
