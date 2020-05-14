import base64
import locale
from datetime import datetime
from pathlib import Path
from typing import Dict, TextIO

import sys
path_root = Path(__file__).parents[0]
sys.path.append(f'{str(path_root)}')
from yattag import Doc, indent

from missing_addresses import Address, export
from .address_diff import AddressDiffMetaData
from .diff_ordered_by_street import StreetDiff, AddressDiff

script_path = Path(__file__).parent.absolute()


class StreetOrderedHtmlSummary:
    @staticmethod
    def __housenumbers_order(info: tuple) -> tuple:
        return info[0].housenumber.sort_key()

    @staticmethod
    def __format_date(dt: datetime):
        return dt.strftime("%Y-%m-%d %H:%M:%S")

    def write(self, streets: Dict[str, StreetDiff], diff: AddressDiff, metadata: AddressDiffMetaData, output_file: TextIO, allow_import: bool = True, kml_download_url: str = None, kml_download_filename: str = None):
        locale.setlocale(locale.LC_ALL, "")
        ordered_streets = sorted(streets.keys(), key=lambda street_name: streets[street_name].position)

        doc, tag, text = Doc().tagtext()
        doc.asis('<!DOCTYPE html>')
        with tag('html'):
            with tag('head'):
                doc.stag('meta', charset='utf-8')
                doc.stag('meta', name='viewport', content='width=device-width, initial-scale=1')
                with tag('title'):
                    text(f'Missing Addresses of {metadata.area_name}')
                favicon_svg = Path(script_path, "../interactive_diff/housenumber-13.svg").read_bytes()
                favicon_data_uri = f'data:image/svg+xml;base64,{base64.b64encode(favicon_svg).decode("ascii")}'
                doc.stag('link', rel='icon', type='image/svg+xml', href=favicon_data_uri)
                with tag('style'):
                    doc.asis(Path(script_path, "../interactive_diff/main.css").read_text())
            with tag('body'):
                with tag('h1'):
                    text(f'Missing Addresses of {metadata.area_name}')
                with tag('p'):
                    text(f'Generated ')
                    with tag('span', id="generationDatetime"):
                        text(f'{self.__format_date(metadata.generation_date)}')
                    text(f', ',
                         f'OpenStreetMap data {self.__format_date(metadata.mapped_date)}, '
                         f'reference data {self.__format_date(metadata.reference_date)}')

                doc.asis(Path(script_path, "../interactive_diff/toolbox.html").read_text())

                if kml_download_url is not None:
                    with tag('a', id='kmlDownloadLink', href=kml_download_url, download=kml_download_filename):
                        text('Download all missing and surplus addresses as KML')


                with tag('table', id='mainTable', klass='sticky'):
                    with tag('thead'):
                        self.show_totals(diff, tag, text)
                        with tag('tr'):
                            with tag('th'):
                                text('Street Name')
                            with tag('th', klass='matches'):
                                text('matches')
                            with tag('th', klass='missing'):
                                text('missing')
                            with tag('th', klass='surplus'):
                                text('surplus')
                    with tag('tbody'):
                        name: str
                        for name in ordered_streets:
                            with tag('tr', name=name):
                                a: Address
                                with tag('td'):
                                    doc.asis(name)
                                with tag('td', klass='matches'):
                                    for (a, m) in sorted(streets[name].matches.items(), key=self.__housenumbers_order):
                                        with tag('a-i', p=f'{m.osm_primitive.type[0:1]}{m.osm_primitive.id}',
                                                        c=f'{export(m.coordinate.lat)},{export(m.coordinate.lon)}',
                                                        f=f'{m.farFromReference}'):
                                            text(f"{str(a.housenumber)}")
                                with tag('td', klass='missing'):
                                    for (a, m) in sorted(streets[name].missing.items(), key=self.__housenumbers_order):
                                        if m.ignore_information is None:
                                            attributes = ()
                                        else:
                                            attributes = ('ignored', ('reason', m.ignore_information.reason))
                                        with tag('a-m', c=f'{export(m.coordinate.lat)},{export(m.coordinate.lon)}', *attributes):
                                            text(f"{str(a.housenumber)}")
                                with tag('td', klass='surplus'):
                                    for (a, s) in sorted(streets[name].surplus, key=self.__housenumbers_order):
                                        if s.ignore_information is None:
                                            attributes = ()
                                        else:
                                            attributes = ('ignored', ('reason', s.ignore_information.reason))
                                        with tag('a-s', p=f'{s.osm_primitive.type[0:1]}{s.osm_primitive.id}', *attributes):
                                            text(f"{str(a.housenumber)}")
                    with tag('tfoot'):
                        self.show_totals(diff, tag, text)

                with tag('script'):
                    doc.asis(f'const allowImport = {"true" if allow_import else "false"};')
                with tag('script'):
                    doc.asis(Path(script_path, "../interactive_diff/main.js").read_text())

        html: str = indent(doc.getvalue(), indentation=' ')  # do not indent, just add line breaks

        output_file.write(html)

    @staticmethod
    def show_totals(diff, tag, text):
        with tag('tr'):
            with tag('th'):
                text('Total')
            with tag('th', klass='matches'):
                text(str(diff.num_matches))
            with tag('th', klass='missing'):
                text(f'{diff.num_missing_not_ignored} (')
                with tag('span', klass="ignored"):
                    text(f'{diff.num_missing_ignored}')
                text(')')
            with tag('th', klass='surplus'):
                text(f'{diff.num_surplus_not_ignored} (')
                with tag('span', klass="ignored"):
                    text(f'{diff.num_surplus_ignored}')
                text(')')
        with tag('tr'):
            with tag('th'):
                text(str(diff.num_reference))
            with tag('th', klass='matches'):
                text(diff.coverage_in_percent)
            with tag('th', klass='missing'):
                text(f'{diff.num_missing_not_ignored / diff.num_reference * 100.0: 3.1f}%')
            with tag('th', klass='surplus'):
                text(f'{diff.num_surplus_not_ignored / diff.num_reference * 100.0: 3.1f}%')
