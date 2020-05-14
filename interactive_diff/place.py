import json
from os import pardir, listdir
from os.path import relpath, isfile
from typing import List, Optional

from missing_addresses import Storage

places_directory = "places" + Storage.separator()


def place_directory(place: str) -> Optional[str]:
    path = f'{places_directory}{place}{Storage.separator()}'
    relative_path = relpath(path, start=places_directory)
    if relative_path.startswith(pardir):  # security check preventing directory traversal
        return None
    return f'{places_directory}{place}{Storage.separator()}'


def list_place_ids() -> List[str]:
    return [candidate for candidate in listdir(places_directory)
            if isfile(f'{place_directory(candidate)}config.json')]


class Place:
    id: str
    name: str
    area_id: int
    allow_import: bool

    def __init__(self, place_id: str, name: str, area_id_mapping: int, allow_import: bool = False):
        self.id = place_id
        self.name = name
        self.area_id = area_id_mapping
        self.allow_import = allow_import

    def directory(self) -> str:
        return f'{places_directory}{self.id}{Storage.separator()}'


def read_place(place: str) -> Optional[Place]:
    try:
        with Storage.open(f'{place_directory(place)}config.json', 'r') as config_json_file:
            json_object = json.load(config_json_file)
            assert json_object['version'] == 0
            return Place(place, json_object['name'], json_object['osm_entity_id'],
                         json_object.get('allow_import', True))
    except Exception:
        return None
