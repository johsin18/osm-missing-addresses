import pytest

from interactive_diff import *


def test_expand():
    assert HousenumberRangeExpander.expand('26-28') == [Housenumber('26'), Housenumber('28')]
    assert HousenumberRangeExpander.expand('3-5') == [Housenumber('3'), Housenumber('5')]
    assert HousenumberRangeExpander.expand('98- 102') == [Housenumber('98'), Housenumber('100'), Housenumber('102')]
    assert HousenumberRangeExpander.expand('3a-5b') == []
    assert HousenumberRangeExpander.expand('123') == []
    assert HousenumberRangeExpander.expand('5;7') == [Housenumber('5'), Housenumber('7')]
    assert HousenumberRangeExpander.expand('3-6') == [Housenumber('3'), Housenumber('4'), Housenumber('5'), Housenumber('6')]
    assert HousenumberRangeExpander.expand('') == []
    with pytest.raises(InvalidHousenumber):
        HousenumberRangeExpander.expand('5-3')
