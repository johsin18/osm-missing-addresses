#!/usr/bin/python3

from wsgiref.handlers import CGIHandler
from interactive_diff import application

# Serve using CGI; start the application from scratch for every request, which is quite slow.
# This option is discouraged.  Use it only if you have no control over your webserver
# (but just some CGI-enabled webspace).

CGIHandler().run(application)
