import re
from typing import List

from missing_addresses import Housenumber, InvalidHousenumber

housenumber_range_regexp = re.compile('^ *([0-9]+) *-([0-9]+) *$')


class HousenumberRangeExpander:
    """Expands house number ranges assigned to certain buildings, e.g. 7-9, to a list of housenumbers"""
    @staticmethod
    def expand(input_string: str) -> List[Housenumber]:
        normalized = input_string.replace(' ', '').lower()

        range_match: re.Match = housenumber_range_regexp.match(normalized)
        if range_match:
            first_number = int(range_match.group(1))  # must be an integer, as the regexp matches
            second_number = int(range_match.group(2))  # must be an integer, as the regexp matches
            if first_number > second_number:
                raise InvalidHousenumber(input_string, 'In housenumber range, first number larger than second number')

            if first_number % 2 == second_number % 2:
                return [Housenumber(str(n)) for n in range(first_number, second_number + 2, 2)]
            else:
                return [Housenumber(str(n)) for n in range(first_number, second_number + 1, 1)]

        list_match = normalized.split(";")
        if len(list_match) > 1:
            return [Housenumber(n) for n in list_match]

        return []
