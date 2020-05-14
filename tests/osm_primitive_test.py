from interactive_diff import *


def test_eq():
    assert OsmPrimitive('node', 3, 0, 0) == OsmPrimitive('node', 3, 0, 0)
    assert OsmPrimitive('node', 3, 0, 0) != OsmPrimitive('way', 3, 0, 0)
    assert OsmPrimitive('node', 3, 0, 0) != OsmPrimitive('node', 4, 0, 0)
    assert OsmPrimitive('node', 3, 0, 0) != Housenumber('42')
