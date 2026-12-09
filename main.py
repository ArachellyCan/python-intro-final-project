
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


def fetch_data(limit=100, offset=0):
    """Fetch ONE page of countries. Returns the raw JSON, or [] on failure."""
    try:
        # params adds ?limit=...&offset=... to the web address for me
        # limit  -> how many countries I want in this page (100 is the max)
        # offset -> how many countries to skip (0 = start at the beginning)
        response = requests.get(
            API_URL,
            headers=HEADERS,
            params={"limit": limit, "offset": offset},
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error: could not fetch data. {e}")
        return []

    
def fetch_all_countries():
    """Fetch EVERY page of countries. Returns one combined answer, or [] on failure."""

    # This list collects the countries from all the pages
    all_countries = []

    # offset starts at 0 (the first page), page_size is how many per page
    offset = 0
    page_size = 100

    while True:
        # Ask fetch_data for ONE page, starting at this offset
        page = fetch_data(limit=page_size, offset=offset)

        # If that page failed, fetch_data returned [], so stop here
        if not page:
            return []

        # Add this page's countries to the big list
        all_countries.extend(page["data"]["objects"])

        # meta "more" says whether another page is waiting
        # If it is not True, we have everything, so leave the loop
        if not page["data"]["meta"].get("more", False):
            break

        # Otherwise, skip ahead to the next page (0 -> 100 -> 200)
        offset += page_size

    # Hand back all countries in the SAME shape as one page,
    # so process_data() keeps working without any change
    return {"data": {"objects": all_countries}}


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

def find_country(records, name):
    """Look for one country by name. Returns its dictionary, or None."""

    # Loop over the clean list, one country at a time
    for country in records:

        # .lower() makes both names lowercase,
        # so "canada", "Canada" and "CANADA" all match
        if country["name"].lower() == name.lower():
            return country
            # Found it. Hand back this country and stop looking.

    # The loop ended without a match, so return None ("nothing found")
    return None        

def main():
    data = fetch_all_countries()
    if not data:
        return

      
    # Clean the raw data into a list of dictionaries
    records = process_data(data)

    # input() shows the question and waits for the user to type an answer
    # .strip() removes extra spaces before or after what they typed
    name = input("Enter a country name: ").strip()

    # If the user just pressed Enter without typing anything
    if not name:
        print("You did not type anything. Please try again.")
        return

    # Ask the lookup worker to search for the name they typed
    country = find_country(records, name)

    # find_country returns None when there is no match
    if country is None:
        print(f"No country found with the name '{name}'.")
    else:
        # display_results expects a LIST, so we wrap the one country in [ ]
        display_results([country])
if __name__ == "__main__":
    main()
