OSM Missing Addresses Finder
============================

The XYZ compares a reference list of addresses (e.g. provided by authorities) to the addresses currently mapped OpenStreetMap.
It allows to add missing addresses (via JOSM), ignore false findings with a reasons, and the like.
It runs on the most basic infrastructure, including shared webspace that can execute only a single Python script using CGI.

Comparison to regio-osm.de
~~~~~~~~~~~~~~~~~~~~~~~~~~

XYZ owes a lot of its design to the address lists on the regio-osm.de website.  The most important differences are:

* The hosting is decentralized.  Mappers interested in a certain locality set up their instance and maintain it.
  There is no central admin, who might be overwhelmed by maintenance.

* No translations are offered, the only available language is English.  Use Google Translate or similar to translate the content on the fly (overall, it's just about 20 words).

* The transferred data for the address comparison page is extremely compact, which is particularly beneficial for running it on mobile devices.


Place Configuration (``config.json``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

For each place (area, town, city or the like), there is a directory contains a ``config.json`` with the following fields:

* ``version`` (integer, required): Schema version. Must be ``0``.
* ``name`` (string, required): Human-readable name shown in the UI.
* ``osm_entity_id`` (integer, required): OSM relation ID of the area. Use ``-1`` to skip Overpass fetching.
* ``default_location`` (object, optional): Map center ``{"latitude": …, "longitude": …}`` used as fallback.
* ``allow_import`` (boolean, optional, default ``false``): Set this to true only if you have official permission to import the reference data.  Otherwise, the "add" and "Add note" buttons are disabled.

TODOs
~~~~~

* Better user interface for smartphones.

  * A button to go to the "here" address.

Original Author
~~~~~

Johannes Singler, johannes@singler.name
