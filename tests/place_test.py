import os
from pathlib import Path

from interactive_diff import *
from interactive_diff.place import Place

script_path = Path(__file__).parent.absolute()


def test_read_place():
    os.chdir(f'{script_path}/..')
    place: Place = read_place('PaperTown')
    assert place.id == 'PaperTown'
    assert place.name == 'Paper Town (demo data for development)'
    assert place.area_id == -1


def test_read_place_illegally():
    os.chdir(f'{script_path}/..')
    assert read_place('..') is None
    assert read_place('../') is None
    assert read_place('../SpyCity') is None
    assert read_place('../SpyCity/') is None
    assert read_place('/../SpyCity') is None
    assert read_place('/../SpyCity/') is None
    assert read_place('..') is None
    assert read_place('../') is None
    assert read_place('/..') is None
    assert read_place('/../') is None

    assert read_place('..') is None
    assert read_place('..\\') is None
    assert read_place('..\\SpyCity') is None
    assert read_place('..\\SpyCity\\') is None
    assert read_place('\\..\\SpyCity') is None
    assert read_place('\\..\\SpyCity\\') is None
    assert read_place('..') is None
    assert read_place('..\\') is None
    assert read_place('\\..') is None
    assert read_place('\\..\\') is None
