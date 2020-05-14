import os
from pathlib import Path

from interactive_diff import compute_complete_address_diff, Storage
from interactive_diff.place import Place

script_path = Path(__file__).parent.absolute()


def test_compute_complete_address_diff():
    os.chdir(f'{script_path}/..')
    place = Place("PaperTown", "Paper Town", -1)
    Storage.ensure_deleted(place.directory() + 'missing_addresses.osm')
    Storage.ensure_deleted(place.directory() + 'street_ordered_html_summary.html')

    compute_complete_address_diff(place)

    assert Storage.exists(place.directory() + 'missing_addresses.osm')
    assert Storage.exists(place.directory() + 'street_ordered_html_summary.html')
