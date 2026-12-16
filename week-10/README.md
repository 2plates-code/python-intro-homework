#Countries Data

This CLI lets you fetch country data from the public API (rest countries) and lets you look up a country, browse a region, rank countries by population or area, and compare two countries side by side.

The API used is REST Countries 
(https://restcountries.com/docs/countries)

This API requires a free API key. The free plan allows 1,000 requests per month. The program fetches all countries once at startup (3 paged requests), then does all lookups, filtering, ranking, and comparing locally, so a normal session uses very few requests.

You can get an API key for free after making an account on rest countries. It is stored in the environment variable named `COUNTRIES_API_KEY`.

I use a MacOS which can install the key using the following:
export COUNTRIES_API_KEY="your-key-here"

The program reads the key with `os.environ.get("COUNTRIES_API_KEY")`. 

To install: 
pip install -r requirements.txt

To run the program:
python main.py


The program loads the country data, then shows a menu. Type a number and press Enter. Leave a prompt blank to go back to the menu.

CLI Interactions
1. Look up a country. 
2. Browse a region. 
3. Top countries by population or area. 
4. Compare two countries. 