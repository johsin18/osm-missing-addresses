from missing_addresses import Storage
from reference_list_importers import ExcelAddressListImport, BadenWuerttembergProjection, write_reference_addresses

if __name__ == '__main__':
    reference = ExcelAddressListImport().read(
        '200205_Adressen_Leonberg_ohne_Garagen.xls.xlsx', BadenWuerttembergProjection(), 'STR', 'HAUSNUMMER')
    with Storage.open('reference_addresses.csv', 'w') as reference_address_file:
        write_reference_addresses(reference, reference_address_file)
