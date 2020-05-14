Setup
~~~~~

How do I get the addresses of my town complete?
===============================================

#. Install XYZ on your webspace.
#. Import the reference data.
#. Find the missing addresses and map them.


Hosting Prerequisites
=====================

* You need a webspace that is accessible by you and your fellow mappers, which
  * can execute Python code, either as CGI (less performant), or in some other way defined by the WSGI standard (e.g. the Apache mod_wsgi module).

  * can execute a script on an HTTP request for about a minute before being interrupted

  * can write regular files into the webspace

  * can access an Overpass server with up-to-date OSM data; for localities up to a few 10,000 addresses, the default server http://overpass-api.de/ will usually just work

  * can be configured to suppress index listing and download of scripts (optional, for increased privacy and security)

* The following things are *not* needed

  * an SQL database or the like

  * a webserver under your full control (like configuration, permissions, etc.)


Data Prerequisites
==================

* A list of all addresses of the locality (called the *reference address set* in the following).

  * Usually, you can get such a list from the authorities.
    Make sure you are permitted to import addresses from that list to OSM.
    In case you are just permitted to use the list for finding missing addresses, set the following flag (see below)

  * Often, such a list is provided as an Excel or CSV (comma-separated value) format to you.
    This list needs to be imported into XYZ (once in the beginning, and ideally every time you can get hold of an updated list).
    As there ist hardly any standardized format, you probably will have to adapt one of the included importers to your format.

  * The supported formats include so far

    * Basel-Stadt list of addresses (as obtained from the "Geodaten-Shop")

    * Address sets from the GWR dataset for Switzerland
