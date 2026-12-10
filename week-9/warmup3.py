#warmup3
import os
import sys
import requests

API_KEY = os.environ.get("RESTCOUNTRIES_API_KEY")
if not API_KEY:
    print("Error: RESTCOUNTRIES_API_KEY environment variable is not set.")
    sys.exit(1)

url = "https://api.restcountries.com/countries/v5/region/Europe?response_fields=names.common,population"
headers = {"Authorization": f"Bearer {API_KEY}"}  #

response = requests.get(url, headers=headers)

if response.status_code != 200:
    print("Request failed:", response.status_code, response.text)
else:
    countries = response.json()["data"]["objects"]
    for item in countries[:10]:
        print(item["names"]["common"])