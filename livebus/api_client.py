import requests
import json
import argparse

# Your personal API key provided by the transport authority.
API_KEY = "e8c876f7-73f5-417e-9b0c-cd01210a18f9"
BASE_URL = "https://cdt.hafas.de/opendata/apiserver/"

def get_all_luxembourg_stops():
    """
    Fetches all public transport stops in Luxembourg using the location.nearbystops endpoint.
    It uses a large radius to ensure all stops are captured.
    """
    endpoint = "location.nearbystops"
    params = {
        "accessId": API_KEY,
        "originCoordLong": 6.09528,  # Use exact coordinates from the API documentation example
        "originCoordLat": 49.77723,
        "maxNo": 5000,               # Use exact maxNo from the example
        "r": 100000,                 # Use exact radius from the example (100km)
        "format": "json"
    }

    try:
        response = requests.get(BASE_URL + endpoint, params=params)
        response.raise_for_status()  # Raises an HTTPError for bad responses (4xx or 5xx)
        
        stops = response.json().get("stopLocationOrCoordLocation", [])
        print(f"Successfully fetched {len(stops)} stops.")
        
        # Save the stops to a file for future use
        with open("all_stops.json", "w", encoding="utf-8") as f:
            json.dump(stops, f, ensure_ascii=False, indent=4)
        print("Saved all stops to all_stops.json")
        
        return stops

    except requests.exceptions.RequestException as e:
        print(f"An error occurred while fetching stops: {e}")
        return None

def get_realtime_departures(stop_id: str):
    """
    Fetches real-time departure information for a specific stop ID.
    """
    endpoint = "departureBoard"
    params = {
        "accessId": API_KEY,
        "id": stop_id,
        "format": "json",
        "lang": "en" # Or 'fr', 'de', 'lb'
    }

    try:
        response = requests.get(BASE_URL + endpoint, params=params)
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        print(f"An error occurred while fetching departures for stop ID {stop_id}: {e}")
        return None

def search_stops_by_name(search_term: str):
    """
    Searches for stops by name in the all_stops.json file.
    """
    try:
        with open("all_stops.json", "r", encoding="utf-8") as f:
            stops = json.load(f)
    except FileNotFoundError:
        print("❌ Error: all_stops.json not found.")
        print("Please run the script with the --fetch-stops flag first to download the stop list.")
        return

    print(f"\nSearching for stops containing '{search_term}'...")

    matches = []
    # The 'stops' variable is the list of stop objects from the JSON file.
    for stop_object in stops:
        stop_location = stop_object.get("StopLocation", {})  # CORRECTED: Use "StopLocation" with a capital 'S'
        stop_name = stop_location.get("name", "")
        if search_term.lower() in stop_name.lower():
            matches.append(stop_location)

    if not matches:
        print("No matching stops found.")
    else:
        print(f"Found {len(matches)} matching stops:")
        print(f"{'ID':<12} | {'Name'}")
        print("-" * 60)
        for match in matches:
            print(f"{match.get('id', 'N/A'):<12} | {match.get('name', 'N/A')}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Client for the Luxembourg Public Transport API.")
    parser.add_argument('--fetch-stops', action='store_true', help="Fetch all stops and save to all_stops.json.")
    parser.add_argument('--search', type=str, help="Search for a stop by name in all_stops.json.")
    parser.add_argument('--departures', type=str, help="Get real-time departures for a given stop ID.")

    args = parser.parse_args()

    if args.fetch_stops:
        get_all_luxembourg_stops()
    elif args.search:
        search_stops_by_name(args.search)
    elif args.departures:
        departures_data = get_realtime_departures(args.departures)
        if departures_data:
            print(f"\nDepartures for stop ID: {args.departures}")
            departure_list = departures_data.get("Departure", [])
            if not departure_list:
                print("No departures found at this time.")
            else:
                print(f"{'Line':<10} | {'Destination':<40} | {'Scheduled':<10} | {'Real-Time':<10} | {'Platform'}")
                print("-" * 90)
                for dep in departure_list:
                    line = dep.get('name', 'N/A')
                    destination = dep.get('direction', 'N/A')
                    scheduled_time = dep.get('time', 'N/A')
                    real_time = dep.get('rtTime', scheduled_time)
                    platform = dep.get('rtPlatform', {}).get('text', '-')
                    print(f"{line:<10} | {destination:<40} | {scheduled_time:<10} | {real_time:<10} | {platform}")
    else:
        parser.print_help()