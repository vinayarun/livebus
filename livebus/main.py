import json
import requests
from datetime import datetime

# Simulated local storage (using a Python dictionary)
local_storage = {}

# --- API Configuration ---
API_BASE_URL = "https://cdt.hafas.de/opendata/apiserver/departureBoard"
API_ACCESS_ID = "YOUR_API_KEY_HERE"  # IMPORTANT: Replace with your actual access key


def save_stop(stop_name: str, url: str):
    """Saves a bus stop to local storage."""
    local_storage[url] = stop_name  # Using URL as the key, and stop name as the value.


def get_saved_stops():
    """Retrieves all saved bus stops from local storage."""
    return local_storage


def delete_stop(url: str):
    """Deletes a stop from local storage"""
    if url in local_storage:
        del local_storage[url]


def check_stop_name(stop_name):
    """
    Generates potential VDL bus stop URLs based on a given stop name.

    Args:
        stop_name: The name of the bus stop to check.

    Returns:
        A tuple containing:
        - A list of potential VDL bus stop URLs.
        - A string representing the "Did you mean?" suggested stop name
          (which is the original stop_name if Google Search integration is not possible).
    """

    # 1. Construct Google Search Query (for suggestion)
    google_query = f"site:vdl.lu VDL bus stop {stop_name}"

    # 2. Extract "Did you mean?" Suggestion (Placeholder)
    # For now, we'll just use the original stop name as the suggestion
    suggested_stop_name = stop_name

    # 3. Construct Potential URLs (based on suggested stop name)
    urls = []
    suggested_stop_name_lower = suggested_stop_name.lower().replace(" ", "-")
    for i in range(1, 8):  # Quay numbers from 1 to 7
        url = f"https://www.vdl.lu/fr/se-deplacer/en-bus/horaires-et-depart-en-temps-reel/arrets/arret-{suggested_stop_name_lower}-quai-{i}"
        urls.append(url)

    # 4. Return URLs (without checking existence)
    return urls, suggested_stop_name


class BusStop:
    def __init__(self, stop_id: str, name: str, latitude: float, longitude: float):
        self.stop_id = stop_id
        self.name = name
        self.latitude = latitude
        self.longitude = longitude


class Departure:
    def __init__(self, line: str, destination: str, expected_arrival: str, delay: int):
        self.line = line
        self.destination = destination
        self.expected_arrival = expected_arrival
        self.delay = delay  # in minutes


def get_stop_id_from_url(url: str) -> str | None:
    """Extracts the VDL stop ID from a URL."""
    try:
        # The ID is usually part of the page's HTML or a script tag, not the URL itself.
        # For now, we will need to find a way to map URL to ID.
        # Let's assume for the MVP we can find it by scraping the page once.
        # This is a placeholder for a more robust mapping strategy.
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        # A common pattern is to find the ID in a link to the API
        api_link = soup.find('a', href=lambda href: href and "departureBoard" in href)
        if api_link:
            # Example: /bin/rest.exe/departureBoard?fp=1&amp;date=...&amp;id=A=1@O=Steinsel,%20Um%20Gruef@X=...
            return api_link['href'].split('id=')[1].split('&')[0]
        return None
    except (requests.RequestException, IndexError, AttributeError):
        return None


def get_nearby_stops(latitude: float, longitude: float):
    """Retrieves a list of nearby BusStop objects from the API."""
    # This is dummy data, replace with actual API call when we have the key
    dummy_stops = [
        BusStop(stop_id="A=1@O=Steinsel, Kennedy@X=6120895@Y=49677395@U=82@L=200423018@", name="Steinsel, Kennedy", latitude=49.677, longitude=6.130),
        BusStop(stop_id="A=1@O=Heisdorf, Klouschter@X=6149523@Y=49670215@U=82@L=200425002@", name="Heisdorf, Klouschter", latitude=49.670, longitude=6.110),
    ]
    return dummy_stops


def get_departures_by_stop_id(stop_id: str):
    """Retrieves a list of Departure objects for a given stop ID from the HAFAS API."""
    params = {
        "accessId": API_ACCESS_ID,
        "id": stop_id,
        "format": "json",
        "duration": 120,  # Get departures for the next 120 minutes
    }
    try:
        response = requests.get(API_BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        departures = []
        for dep in data.get("Departure", []):
            # Parsing logic might need adjustment based on actual API response structure
            departure_time_str = dep.get('time')
            rt_departure_time_str = dep.get('rtTime', departure_time_str)
            
            # Basic delay calculation
            time_format = "%H:%M:%S"
            planned = datetime.strptime(departure_time_str, time_format)
            actual = datetime.strptime(rt_departure_time_str, time_format)
            delay_minutes = round((actual - planned).total_seconds() / 60)

            departures.append(
                Departure(
                    line=dep.get("Product", {}).get("line"),
                    destination=dep.get("direction"),
                    expected_arrival=rt_departure_time_str,
                    delay=delay_minutes
                )
            )
        return departures
    except requests.exceptions.RequestException as e:
        print(f"API Error: {e}")
        return []
    except (json.JSONDecodeError, KeyError) as e:
        print(f"API response parsing error: {e}")
        return []


test_cases = [
    "Steinsel Un gruef",
    "Steinsel Um Gruef",
    "Joeseph Hackin",
    "Joseph Hackin",
    "Kirchberg Hopital",
    "Kirchberg Hôpital",
    "Steinsel Kennedy",
    "Heisdorf Klouscter",
    "Heisdorf Klouschter",
    "Kirchberg",
]


results = {}
for test_case in test_cases:
    urls, suggested_stop_name = check_stop_name(test_case)
    results[test_case] = {
        "urls": urls,
        "suggested_stop_name": suggested_stop_name
    }

#print(json.dumps(results, indent=4))

# Test cases for adding stops
add_stop_test_cases = [
    {
        "stop_name": "Steinsel Um Gruef",
        "url": "https://www.vdl.lu/fr/se-deplacer/en-bus/horaires-et-depart-en-temps-reel/arrets/arret-steinsel-um-gruef-quai-1",
    },
    {
        "stop_name": "Joseph Hackin",
        "url": "https://www.vdl.lu/fr/se-deplacer/en-bus/horaires-et-depart-en-temps-reel/arrets/arret-joseph-hackin-quai-1",
    },
    {
        "stop_name": "Kirchberg Hôpital",
        "url": "https://www.vdl.lu/fr/se-deplacer/en-bus/horaires-et-depart-en-temps-reel/arrets/arret-kirchberg-h%C3%B4pital-quai-1",
    },
]

# Simulate adding stops
for test_case in add_stop_test_cases:
    save_stop(test_case["stop_name"], test_case["url"])

# Verify that the stops have been saved
saved_stops = get_saved_stops()
print("Saved stops:\n", json.dumps(saved_stops, indent=4))

# Simulate deleting a stop
delete_stop(
    "https://www.vdl.lu/fr/se-deplacer/en-bus/horaires-et-depart-en-temps-reel/arrets/arret-joseph-hackin-quai-1"
)

# Verify that the stop has been deleted
saved_stops = get_saved_stops()
print("Saved stops after deletion:\n", json.dumps(saved_stops, indent=4))

# Test the new API functions
nearby_stops = get_nearby_stops(latitude=49.611667, longitude=6.13)
print("Nearby stops:\n", json.dumps([stop.__dict__ for stop in nearby_stops], indent=4))

if API_ACCESS_ID == "YOUR_API_KEY_HERE":
    print("\n⚠️  Please replace 'YOUR_API_KEY_HERE' with your actual API access ID in main.py to test live departures.")
else:
    # Example using a known stop ID for "Steinsel, Kennedy"
    kennedy_stop_id = "A=1@O=Steinsel, Kennedy@X=6120895@Y=49677395@U=82@L=200423018@"
    departures = get_departures_by_stop_id(stop_id=kennedy_stop_id)
    print(f"Departures for {kennedy_stop_id}:\n", json.dumps([departure.__dict__ for departure in departures], indent=4))
