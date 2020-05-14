from typing import Dict

from missing_addresses import Address, Storage
from .csv_address_list_export import CsvAddressListExport
from .csv_address_list_import import CsvAddressListImport
from .ignored_address_information import IgnoredAddressInformation


class IgnoredAddressesKeeper:
    """Keeper of the ignored addresses, with reasons for ignoring.  After each change, the ignored addresses are written to a file."""
    __addresses_to_be_ignored: Dict[Address, IgnoredAddressInformation]
    __export: CsvAddressListExport

    def __init__(self, file_path: str):
        self.__file_path = file_path
        try:
            with Storage.open(file_path, 'r') as file:
                self.__addresses_to_be_ignored = CsvAddressListImport.read_to_be_ignored(file)
        except FileNotFoundError:
            print("No ignored addresses found so far, starting with an empty set")
            self.__addresses_to_be_ignored = {}
        self.__export = CsvAddressListExport()

    def add_ignored(self, a: Address, i: IgnoredAddressInformation):
        self.__addresses_to_be_ignored[a] = i
        self.__save()

    def remove_ignored(self, a: Address):
        if self.__addresses_to_be_ignored.get(a) is not None:
            del self.__addresses_to_be_ignored[a]
        self.__save()

    def __save(self):
        with Storage.open(self.__file_path, 'w') as file:
            self.__export.save_ignored(self.__addresses_to_be_ignored, file)
