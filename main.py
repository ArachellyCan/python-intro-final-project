
import os
import requests

# read the key saved in the terminal
API_KEY = os.environ.get("RESTCOUNTRIES_API_KEY")


# stop if no key was found
if not API_KEY:
    print("No API key found. Set RESTCOUNTRIES_API_KEY and try again.")
    exit()

# my "ID card" sent with the request
HEADERS = {"Authorization": f"Bearer {API_KEY}"}

# the web address (all countries, only the fields I need)
API_URL = ("https://api.restcountries.com/countries/v5"
           "?response_fields=names.common,capitals,region,population")

def fetch_data():
    """Fetch data from the API. Returns the raw JSON response, or an empty list on failure."""
    try:
        response = requests.get(API_URL, headers=HEADERS)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error: could not fetch data. {e}")
        return []


def process_data(data):
   # The list of raw country records lives here (we found this path earlier)
    countries = data["data"]["objects"]

    # This will hold the clean version of each country
    results = []

    # Loop over the raw records, one country at a time
    for country in countries:

        # .get() returns a default value if the key is missing,
        # so the program does not crash on a country with missing data
        name = country.get("names", {}).get("common", "Unknown")

        # capitals is a LIST, and it can be empty, so check before using [0]
        capitals = country.get("capitals", [])
        if capitals:
            capital = capitals[0].get("name", "N/A")
        else:
            capital = "N/A"

        region = country.get("region", "N/A")
        population = country.get("population", 0)

        # Build one clean dictionary for this country and add it to the list
        results.append({
            "name": name,
            "capital": capital,
            "region": region,
            "population": population,
        })

    # Return the full clean list (return it, do not print it here)
    return results 

def display_results(results):
    """Print results to the terminal in a readable format."""
    
    # If the list is empty, tell the user instead of printing nothing
    if not results:
        print("No countries to show.")
        return

    # Loop over the list, one country dictionary at a time
    for country in results:
        # :, adds commas to big numbers (244236 -> 244,236)
        print(f"Country:    {country['name']}")
        print(f"Capital:    {country['capital']}")
        print(f"Region:     {country['region']}")
        print(f"Population: {country['population']:,}")
        print("-" * 30)

def main():
    data = fetch_data()
    if not data:
        return

    # TEMPORARY test: what else is in the response?
    # 1. First create records by cleaning the raw data
    records = process_data(data)

    # 2. Then print the first 3 (TEMPORARY test)
    display_results(records[ :3])

if __name__ == "__main__":
    main()
