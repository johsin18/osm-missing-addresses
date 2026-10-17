Software Design Decisions
~~~~~~~~~~~~~~~~~~~~~~~~~

* Use a modern programming language with optional typing that is available on most web spaces.  PHP is too noisy (let alon the $ sign in front of every variable name), Perl is outdated.  Python is supported by most providers, popular and compact, and thus the language of choice.
  Python's slow speed is acceptable given the listed advantages.

* Use as few as possible external Python modules.  Avoid Python modules that bring binary code.
  Both rules provide maximum compatibility with a user's web space.

* As the size of data is limited, regular file system files suffice, no database is used.  This simplifies permission management, backup, and the like.

* Do use JavaScript for the UI, transferring only the minimally needed information per address, and avoid costly reloads of the document (as would be a HTTP request providing a new document each time).

* Use Web Components to keep the generated HTML code extremely compact (less than 75 bytes per address including coordinates).

* Use plain EMCAScript instead of TypeScript, as the compilation infrastructure overhead is not worth the effort for the very little script code.

* Do not use UI frameworks to keep the application very light-weight.



Code Structure
==============

The software is divided into three Python modules

* missing-addresses: basic code shared by the following two modules

* reference_list_importers: code for importing the reference addresses; runs on maintainer's (private) machine;

  * This part of the code can have more dependencies, as it can be assumed that the user can install packages (e.g. via pip).

* interactive_diff: the interactive web application for the mappers, served by the webspace,
  showing missing/surplus addresses, and allowing to ignore addresses wrongly present in the reference data or the OSM data)

  * This part of the code must use the Python Standard Library only, no external packages, assuming that the user cannot install packages on the webspace.


Serving Static Elements
=======================

so far direct embedding into HTML code

* loading the script from a file would be beneficial, as it allows caching and precompilation


Code Quality
============

* The code is trying to follow the Clean Code principles.

* Unit tests provide full line coverage of the code.

Contributed code has to match the above principle to get accepted.


Application Data
================

All data and all configuration for a certain town is contained by a respective subdirectory.
reference_addresses.csv stores the reference address set.
The addresses to be ignored (as edited by the mappers) are stored in addresses_to_ignore.csv.
config.json contains the configuration in JSON format.


Configuration
=============




Persistence
===========

The data that is produced by the users, is ultimately the list of ignored addresses (and the respective reason).
All data is stored as full lists, in the CSV format.
Usually, the file is read as a whole, with one exception.
New ignores are just appended.
The encoding it UTF-8.


External Dependencies
=====================

We assume that the maintainer is not enabled to run pip or the like on the webspace.
Thus, we use almost only libraries that are included with Python.
For example, support by the Python Standard Library favors JSON over YAML for the configuration files.
The only exception to date is yattag, which enabled elegant creation of the result HTML file.
For simplicity, we include that library in the distribution zip for the interactive web app.