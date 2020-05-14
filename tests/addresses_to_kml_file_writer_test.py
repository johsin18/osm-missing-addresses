from pathlib import Path
from xml.dom.minidom import parse, Document, Element

from interactive_diff import *
from .address_diff_computation_test import create_diff

script_path = Path(__file__).parent.absolute()


def test_write_missing_and_surplus_kml():
    diff = create_diff()
    target_file_pathname = 'tests/missing_and_surplus.kml'
    with Storage.open(target_file_pathname, "w") as kml_file:
        AddressesToKmlFileWriter().write(diff.missing, diff.surplus, "Test Place", kml_file)
    assert Storage.exists(target_file_pathname)

    kml: Document = parse(target_file_pathname)
    folders = kml.getElementsByTagName('Folder')
    assert len(folders) == 2

    # ignored addresses are excluded from the export
    missing_folder: Element = folders[0]
    assert folder_name(missing_folder) == 'Missing (1)'
    missing_placemarks = missing_folder.getElementsByTagName('Placemark')
    assert len(missing_placemarks) == 1
    assert placemark_name(missing_placemarks[0]) == 'Missing Street 2'
    # KML coordinates are longitude,latitude
    assert placemark_coordinates(missing_placemarks[0]) == '2.2,2.1'
    assert placemark_style(missing_placemarks[0]) == '#missing'

    surplus_folder: Element = folders[1]
    assert folder_name(surplus_folder) == 'Surplus (1)'
    surplus_placemarks = surplus_folder.getElementsByTagName('Placemark')
    assert len(surplus_placemarks) == 1
    assert placemark_name(surplus_placemarks[0]) == 'Surplus Street 3'
    assert placemark_coordinates(surplus_placemarks[0]) == '32.2,32.1'
    assert placemark_style(surplus_placemarks[0]) == '#surplus'


def folder_name(folder: Element) -> str:
    for child in folder.childNodes:
        if child.nodeType == child.ELEMENT_NODE and child.tagName == 'name':
            return child.firstChild.nodeValue
    return None


def placemark_name(placemark: Element) -> str:
    return text_of(placemark, 'name')


def placemark_style(placemark: Element) -> str:
    return text_of(placemark, 'styleUrl')


def placemark_coordinates(placemark: Element) -> str:
    return placemark.getElementsByTagName('coordinates')[0].firstChild.nodeValue


def text_of(placemark: Element, tag_name: str) -> str:
    elements = [child for child in placemark.childNodes
                if child.nodeType == child.ELEMENT_NODE and child.tagName == tag_name]
    return elements[0].firstChild.nodeValue if elements else None
