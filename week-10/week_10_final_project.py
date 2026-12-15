# week_10_final_project.py

import os
import sys
import requests

API_URL = "https://api.restcountries.com/countries/v5"
FIELDS = "names.common,capitals,region,population"
PAGE_SIZE = 100

API_KEY = os.environ.get("RESTCOUNTRIES_API_KEY")
if not API_KEY:
    print("Error: RESTCOUNTRIES_API_KEY environment variable is not set.")
    sys.exit(1)
