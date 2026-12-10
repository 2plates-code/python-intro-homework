#warmup3
import requests

url = "https://api.restcountries.com/countries/v5/region/Europe?response_fields=names.common,population"
headers = {"Authorization": "rc_live_dbe2077814e2491aa59067e6a0de286b"}  #

response = requests.get(url, headers=headers)

if response.status_code != 200:
    print("Request failed:", response.status_code, response.text)
else:
    countries = response.json()["data"]["objects"]
    for item in countries[:10]:
        print(item["names"]["common"])