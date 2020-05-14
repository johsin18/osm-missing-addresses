from interactive_diff import *

ignore_date = IgnoredAddressInformation.parse_ignore_date('2020-05-13')


def create_diff() -> AddressDiff:
    address_diff = AddressDiffComputation()
    reference = {Address('Identical Street', '1'): Coordinate(1.1, 1.2),
                 Address('Identical Street', '7'): Coordinate(7.1, 7.2),
                 Address('Identical Street', '13'): Coordinate(13.1, 13.2),
                 Address('Missing Street', '2'): Coordinate(2.1, 2.2),
                 Address('Missing Street', '2'): Coordinate(2.1, 2.2),  # duplicate in reference set
                 Address('Missing Street', '3'): Coordinate(3.1, 3.2)}
    mapped = [(Address('Identical Street', '1'), OsmPrimitive('way', 1, 1.1, 1.2)),
              (Address('Identical Street', '7'), OsmPrimitive('way', 7, 7.1, 7.2)),
              (Address('Identical Street', '13'), OsmPrimitive('way', 13, 13.1, 13.2)),
              (Address('Surplus Street', '4'), OsmPrimitive('node', 31, 31.1, 31.2)),
              (Address('Surplus Street', '3'), OsmPrimitive('way', 32, 32.1, 32.2))]  # way and node with same address, to be reported twice
    ignored = {Address('Missing Street', '3'): IgnoredAddressInformation(False, 'building does not exist', ignore_date),
               Address('Surplus Street', '4'): IgnoredAddressInformation(True, 'building does exist', ignore_date)}

    diff = address_diff.compute(reference, mapped, ignored)
    return diff


def test_diff() -> None:
    diff = create_diff()

    assert len(diff.matches) == 3
    assert len(diff.missing) == 2
    assert len(diff.surplus) == 2
    assert diff.num_matches == 3
    assert diff.num_missing_not_ignored == 1
    assert diff.num_missing_ignored == 1
    assert diff.num_surplus_not_ignored == 1
    assert diff.num_surplus_ignored == 1
    assert diff.coverage_in_percent == ' 75.0%'

    assert diff.matches[Address('Identical Street', '1')] == MatchInformation(OsmPrimitive('way', 1, 1.1, 1.2), Coordinate(1.1, 1.2))
    assert diff.matches[Address('Identical Street', '7')] == MatchInformation(OsmPrimitive('way', 7, 7.1, 7.2), Coordinate(7.1, 7.2))
    assert diff.matches[Address('Identical Street', '13')] == MatchInformation(OsmPrimitive('way', 13, 13.1, 13.2), Coordinate(13.1, 13.2))
    assert diff.missing[Address('Missing Street', '2')] == MissingAddressInformation(Coordinate(2.1, 2.2), None)
    assert diff.missing[Address('Missing Street', '3')] == \
           MissingAddressInformation(Coordinate(3.1, 3.2), IgnoredAddressInformation(False, 'building does not exist', ignore_date))
    assert diff.surplus[0] == (Address('Surplus Street', '4'), SurplusInformation(OsmPrimitive('node', 31, 31.1, 31.2), IgnoredAddressInformation(True, 'building does exist', ignore_date)))
    assert diff.surplus[1] == (Address('Surplus Street', '3'), SurplusInformation(OsmPrimitive('way', 32, 32.1, 32.2), None))


def test_never_show_100_percent_coverage_unless_complete() -> None:
    address_diff = AddressDiffComputation()

    NUM_ADDRESSES = 2000
    reference = {}
    for i in range(1, NUM_ADDRESSES + 1):
        reference[Address('Identical Street', str(i))] = Coordinate(i, i)
    mapped = []
    for i in range(1, NUM_ADDRESSES):
        mapped.append((Address('Identical Street', str(i)), OsmPrimitive('way', i, i + 0.1,i + 0.2)))

    diff = address_diff.compute(reference, mapped, {})
    assert len(diff.matches) == NUM_ADDRESSES - 1
    assert diff.coverage_in_percent != '100.0%'

    mapped.append((Address('Identical Street', str(NUM_ADDRESSES)), OsmPrimitive('way', NUM_ADDRESSES, NUM_ADDRESSES + 0.1, NUM_ADDRESSES + 0.2)))
    diff = address_diff.compute(reference, mapped, {})
    assert len(diff.matches) == NUM_ADDRESSES
    assert diff.coverage_in_percent == '100.0%'
