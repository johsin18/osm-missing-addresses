from datetime import datetime
from typing import Dict, List, Optional
from urllib.parse import parse_qs

from missing_addresses import Address, Storage
from .address_diff import compute_complete_address_diff
from .ignored_address_information import IgnoredAddressInformation
from .ignored_addresses_keeper import IgnoredAddressesKeeper
from .place import Place, read_place, list_place_ids


def application(environment: Dict, start_response) -> List[bytes]:
    response: str = ""
    content_type: str = 'text/html'
    content_disposition: Optional[str] = None
    query_parameters: Dict = parse_qs(environment['QUERY_STRING'])
    if 'place' not in query_parameters:
        response = ("Please choose a place." +
                    ("".join(map(lambda p: f'<br/><a href="/?place={p}">{p}</a>', list_place_ids()))))
    else:
        place_id: str = query_parameters['place'][0]
        place: Optional[Place] = read_place(place_id)
        if place is not None:
            request_method: str = environment['REQUEST_METHOD']
            query: Optional[str] = query_parameters['query'][0] if 'query' in query_parameters else None
            if request_method == 'GET':
                if query == 'kml':
                    response = serve_kml(place)
                    content_type = 'application/vnd.google-earth.kml+xml'
                    content_disposition = f'attachment; filename="{place.id}_missing_and_surplus.kml"'
                else:
                    response = serve_summary(place)
            elif request_method == 'POST':
                if query == 'invalidate_ignores':
                    response = invalidate_ignores(place)
                elif query == 'ignore_address':
                    response = accept_ignored(place, "PUT", query_parameters)
                elif query == 'unignore_address':
                    response = accept_ignored(place, "DELETE", query_parameters)
                elif query == 'update':
                    response = trigger_recompute_diff(place, query_parameters)
        else:
            response = 'Place no found.'

    response_body: bytes = str.encode(response)
    headers = [
        ('Content-Type', content_type),
        ('Content-Length', str(len(response_body)))
    ]
    if content_disposition is not None:
        headers.append(('Content-Disposition', content_disposition))
    start_response('200 OK', headers)
    return [response_body]


def serve_summary(place: Place):
    summary_file_path = f'{place.directory()}street_ordered_html_summary.html'
    if not Storage.exists(summary_file_path):
        recompute_diff(place, True)
        return "Summary was generated, please reload."
    return Storage.open(summary_file_path, 'r').read()


def serve_kml(place: Place):
    kml_file_path = f'{place.directory()}missing_and_surplus.kml'
    if not Storage.exists(kml_file_path):
        recompute_diff(place, True)
    return Storage.open(kml_file_path, 'r').read()


keepers: Dict[str, IgnoredAddressesKeeper] = {}


def invalidate_ignores(place):
    if place in keepers:
        del keepers[place]  # so will be reloaded from file on next request
    return "OK"


def accept_ignored(place: Place, method: str, params: Dict):
    if place.id not in keepers:
        keepers[place.id] = IgnoredAddressesKeeper(f'{place.directory()}addresses_to_ignore.csv')
    keeper: IgnoredAddressesKeeper = keepers[place.id]
    address_to_ignore = Address(params['street'][0], params['housenumber'][0])
    if method == 'PUT':
        keeper.add_ignored(address_to_ignore, IgnoredAddressInformation(
                                                    params['exists'][0].lower() == 'true',
                                                    params['reason'][0],
                                                    datetime.now().date()))
        return "OK"
    if method == 'DELETE':
        keeper.remove_ignored(address_to_ignore)
        return "OK"


def trigger_recompute_diff(place: Place, params: Dict):
    recompute_diff(place, params['fetch'][0] == 'true' if 'fetch' in params else False)
    return "OK"


def recompute_diff(place: Place, fetch: bool):
    if not fetch:
        place.area_id = None
    compute_complete_address_diff(place)
