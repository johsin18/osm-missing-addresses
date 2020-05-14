from csv import writer
from typing import Dict, IO

from missing_addresses import Address
from .ignored_address_information import IgnoredAddressInformation


class CsvAddressListExport:
    @staticmethod
    def save_ignored(addresses: Dict[Address, IgnoredAddressInformation], csvfile: IO):
        w = writer(csvfile, lineterminator='\n')
        w.writerow(('addr:street', 'addr:housenumber', 'exists', 'reason', 'ignore_date'))
        for (a, i) in addresses.items():
            w.writerow([a.street, str(a.housenumber), i.exists, i.reason, i.ignore_date.strftime(IgnoredAddressInformation.get_date_format())])
