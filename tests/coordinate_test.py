from missing_addresses.coordinate import export


def test_export():
    assert export(7.0123456789) == '7.0123457'
    assert export(1.1) == '1.1'
