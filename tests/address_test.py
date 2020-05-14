from missing_addresses import *


def test_constructor():
    a = Address('street', '3')
    assert a.street == 'street'
    assert a.housenumber == Housenumber('3')

    housenumber42 = Housenumber('42')
    a = Address('street', housenumber42)
    assert a.street == 'street'
    assert a.housenumber == housenumber42


def test_eq():
    assert Address('street', '3') != Housenumber('42')


def test_str():
    a = Address('street', '42')
    assert str(a) == 'street 42'
