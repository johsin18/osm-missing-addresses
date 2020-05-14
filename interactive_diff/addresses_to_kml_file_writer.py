from typing import Dict, List, TextIO, Tuple
from xml.dom.minidom import getDOMImplementation, DOMImplementation, Document, Element, Node

from missing_addresses import Address, Coordinate, export
from .missing_address_information import MissingAddressInformation
from .surplus_information import SurplusInformation

# KML colors are given as aabbggrr (alpha, blue, green, red), matching the colors used in the HTML summary.
MISSING_COLOR = 'ff0000ff'  # red
SURPLUS_COLOR = 'ff00ff00'  # green


class AddressesToKmlFileWriter:
    """Writes all non-ignored missing and surplus addresses of a diff into a single KML file."""

    def write(self, missing: Dict[Address, MissingAddressInformation],
              surplus: List[Tuple[Address, SurplusInformation]], area_name: str, output_file: TextIO):
        """
        :param missing: missing addresses, as mapping from Address to MissingAddressInformation. Ignored addresses are excluded.
        :param surplus: surplus addresses, as list of (Address, SurplusInformation) tuples. Ignored addresses are excluded.
        :param area_name: name of the area, used as the document title.
        :param output_file: the file to be written.
        """
        missing = {a: m for a, m in missing.items() if m.ignore_information is None}
        surplus = [(a, s) for a, s in surplus if s.ignore_information is None]

        dom: DOMImplementation = getDOMImplementation()
        kml_file: Document = dom.createDocument("http://www.opengis.net/kml/2.2", "kml", None)
        root_node: Element = kml_file.documentElement
        root_node.setAttribute("xmlns", "http://www.opengis.net/kml/2.2")

        document: Element = kml_file.createElement("Document")
        root_node.appendChild(document)
        self.__append_text_element(kml_file, document, "name", f'Missing and surplus addresses of {area_name}')

        self.__append_style(kml_file, document, "missing", MISSING_COLOR)
        self.__append_style(kml_file, document, "surplus", SURPLUS_COLOR)

        missing_folder: Element = self.__append_folder(kml_file, document, f'Missing ({len(missing)})')
        for a, m in missing.items():
            self.__append_placemark(kml_file, missing_folder, a, m.coordinate, "missing")

        surplus_folder: Element = self.__append_folder(kml_file, document, f'Surplus ({len(surplus)})')
        for a, s in surplus:
            self.__append_placemark(kml_file, surplus_folder, a, s.osm_primitive.coordinate, "surplus")

        kml_file.writexml(output_file, "", "  ", "\n", "UTF-8")

    def __append_folder(self, kml_file: Document, parent: Node, name: str) -> Element:
        folder: Element = kml_file.createElement("Folder")
        self.__append_text_element(kml_file, folder, "name", name)
        parent.appendChild(folder)
        return folder

    def __append_placemark(self, kml_file: Document, parent: Node, address: Address, coordinate: Coordinate,
                           style_id: str):
        placemark: Element = kml_file.createElement("Placemark")
        self.__append_text_element(kml_file, placemark, "name", str(address))
        self.__append_text_element(kml_file, placemark, "styleUrl", f'#{style_id}')
        point: Element = kml_file.createElement("Point")
        # KML coordinates are given as longitude,latitude
        self.__append_text_element(kml_file, point, "coordinates",
                                   f'{export(coordinate.lon)},{export(coordinate.lat)}')
        placemark.appendChild(point)
        parent.appendChild(placemark)

    def __append_style(self, kml_file: Document, parent: Node, style_id: str, color: str):
        style: Element = kml_file.createElement("Style")
        style.setAttribute("id", style_id)
        icon_style: Element = kml_file.createElement("IconStyle")
        self.__append_text_element(kml_file, icon_style, "color", color)
        style.appendChild(icon_style)
        parent.appendChild(style)

    @staticmethod
    def __append_text_element(kml_file: Document, parent: Node, tag_name: str, text: str):
        element: Element = kml_file.createElement(tag_name)
        element.appendChild(kml_file.createTextNode(text))
        parent.appendChild(element)
