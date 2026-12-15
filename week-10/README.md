#Countries Data

This CLI lets you fetch country data from the public API (rest countries) and lets you look up a country, browse a region, rank countries by population or area, and compare two countries side by side.

The API used is REST Countries 
(https://restcountries.com/docs/countries)

This API requires a free API key. The free plan allows 1,000 requests per month. The program fetches all countries once at startup (3 paged requests), then does all lookups, filtering, ranking, and comparing locally, so a normal session uses very few requests.

You can get an API key for free after making an account on rest countries. It is stored in the environment variable named `COUNTRIES_API_KEY`.

I use a MacOS which can install the key using the following:
export COUNTRIES_API_KEY="rc_live_dbe2077814e2491aa59067e6a0de286b"

The program reads the key with `os.environ.get("COUNTRIES_API_KEY")`. 

To install: 

pip install -r requirements.txt


The program loads the country data, then shows a menu. Type a number and press Enter. Leave a prompt blank to go back to the menu.
