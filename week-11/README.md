# Countries Explorer CLI

A command-line tool that fetches live country data from a public API and lets you look up a country, browse a region, rank countries, compare two countries, and save a bar chart of the most populous countries.

## API Used

**[REST Countries](https://restcountries.com/docs/countries)**, Countries API **v5** (`https://api.restcountries.com/countries/v5`).

This API requires a free API key. The free plan allows 1,000 requests per month. The program fetches all countries once at startup (3 paged requests), then does all lookups, filtering, ranking, comparing, and charting locally, so a normal session uses very few requests.

## Getting an API Key

1. Create a free account at [restcountries.com/sign-up](https://restcountries.com/sign-up).
2. Copy your key from the [API Keys](https://restcountries.com/api-keys) page.
3. Store it in an environment variable named `COUNTRIES_API_KEY`. **Never put the key in your code or commit it to the repository.**

```bash
# macOS / Linux
export COUNTRIES_API_KEY="your-key-here"

# Windows PowerShell
$env:COUNTRIES_API_KEY = "your-key-here"

# Windows Command Prompt
set COUNTRIES_API_KEY=your-key-here
```

The program reads the key with `os.environ.get("COUNTRIES_API_KEY")`. If it is missing, you'll see a clear message telling you how to set it.

## Installation

Requires Python 3.8 or newer.

```bash
git clone <your-repo-url>
cd <your-repo-folder>

# optional but recommended: create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

python -m pip install -r requirements.txt
```

## Running the Program

Set your API key (see above), then:

```bash
python main.py
```

The program loads the country data, then shows a menu. Type a number and press Enter. Leave a prompt blank to go back to the menu.

## CLI Interactions

**1. Look up a country.** Enter a name (or part of one) such as `japan`, `united`, or a 3-letter code such as `CAN`. The program shows the flag, official name, capital, region, population, area, and population density. If your text matches several countries, it lists them and asks you to be more specific.

**2. Browse a region.** Pick a region such as `Europe` or `Asia` (or a subregion such as `Northern Europe`). The program prints every country in it, most populous first, with capital, population, and area, plus the region's combined population.

**3. Top countries by population or area.** Choose a metric and how many countries to show (1-50) to see a ranked table.

**4. Compare two countries.** Enter two countries to see a side-by-side table of capital, region, population, area, and density, with `*` marking the higher value in each numeric row.

**5. Chart: most populous countries.** Choose how many countries to chart (2-20, default 10). The program saves a bar chart to the `charts/` folder, for example `charts/top_10_countries_population.png`. See [Visualization](#visualization).

**Error handling:** a missing or invalid API key, lost connection, timeout, rate limit, bad status code, or malformed response produces a short message instead of a traceback. Misspelled names, unknown regions, and invalid numbers re-prompt or return to the menu. If matplotlib or `visuals.py` is unavailable, the chart option explains what is wrong instead of crashing. Ctrl+C exits cleanly.

## Extension Track

**Option A: Visual Analysis**, using `matplotlib`. The data is cleaned, ranked, and reshaped by `process_data()` in `countries.py`, and `plot_top_population()` in `visuals.py` only draws what it is given, so the two concerns stay separate. The chart code also uses the standard library `os` module to build file paths and create the output folder.

## Visualization

![Top 10 countries by population, colored by region](charts/top_10_countries_population.png)

This chart answers the question: which countries have the largest populations, and which regions do they come from? India and China each have roughly 1.4 billion people, more than four times as many as the third-largest country, the United States, so the top two dwarf everyone else. Coloring the bars by region shows that Asia supplies half of the top ten (India, China, Indonesia, Pakistan, and Bangladesh), while the Americas and Africa contribute two countries each and Europe one. I chose a bar chart because it is the clearest way to compare one quantity across separate named countries, and sorting the bars from largest to smallest makes both the ranking and the size gaps easy to read. The value labels and region colors let a reader answer both parts of the question at a glance.

To recreate it, run `python main.py` and choose option 5.

## Project Structure

| File | Purpose |
|------|---------|
| `main.py` | CLI entry point: menu loop, input handling, and text output formatting |
| `countries.py` | API fetching, parsing, local filtering/ranking helpers, and `process_data()` (no printing) |
| `visuals.py` | The matplotlib bar chart (Option A extension) |
| `charts/` | Saved chart PNGs |
| `requirements.txt` | Third-party dependencies (`requests`, `matplotlib`) |
| `.gitignore` | Keeps `.env` files and other clutter out of the repository |
