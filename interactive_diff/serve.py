import waitress  # in case waitress is not available, consider the CGI option, using index.py

from interactive_diff import application
from interactive_diff.place import list_place_ids

# Serve using a resident WSGI-enabled webserver, namely Waitress; keeps some state cached for better performance.
# This option, namely using a WSGI-enabled webserver, is recommended.

port: int = 81

print('Open one of the following URLs:')
for place_id in list_place_ids():
    print(f"http://localhost:{port}/?place={place_id}")
waitress.serve(application, port=port, url_scheme='http')
