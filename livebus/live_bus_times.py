import requests
from bs4 import BeautifulSoup
import time
import os
from datetime import datetime

def clear_screen():
    """Clears the console screen."""
    # For Windows
    if os.name == 'nt':
        _ = os.system('cls')
    # For macOS and Linux
    else:
        _ = os.system('clear')

def get_station_id(stop_page_url: str, headers: dict) -> str | None:
    """
    Scrapes the bus stop page to find the unique station ID needed for the API call.
    """
    try:
        # --- Logging for debugging ---
        # print(f"  [get_station_id] Fetching page: {stop_page_url}")
        response = requests.get(stop_page_url, headers=headers, timeout=10)
        response.raise_for_status()
        # --- Logging for debugging ---
        # print(f"  [get_station_id] Page fetched successfully (Status: {response.status_code}).")
        soup = BeautifulSoup(response.text, 'html.parser')

        # Find the div with the 'data-component="Realtime"' attribute, as you correctly identified.
        # --- Logging for debugging ---
        # print("  [get_station_id] Searching for: <div data-component=\"Realtime\">...")
        realtime_div = soup.find('div', attrs={"data-component": "Realtime"})
        
        if realtime_div:
            # --- Logging for debugging ---
            # print(f"  [get_station_id] Found realtime div.")
            station_id = realtime_div.get('data-station')
            if station_id:
                # --- Logging for debugging ---
                # print(f"  [get_station_id] Extracted station ID: {station_id}")
                return station_id
            else:
                # --- Logging for debugging ---
                # print("  [get_station_id] ❌ Found the div, but 'data-station' attribute is missing.")
                return None
        else:
            # --- Logging for debugging ---
            # print("  [get_station_id] ❌ Could not find the realtime div.")
            return None
    except (requests.exceptions.RequestException, AttributeError) as e:
        # --- Logging for debugging ---
        # print(f"  [get_station_id] ❌ Exception occurred: {e}")
        return None

def get_live_departures(stop_url):
    """
    Fetches the live departure board for a given VDL bus stop URL by first finding
    the station ID and then calling the real-time JSON API.
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        # 1. Find the station ID from the HTML page
        # --- Logging for debugging ---
        # print("[get_live_departures] Step 1: Getting Station ID...")
        station_id = get_station_id(stop_url, headers)
        if not station_id:
            return None, "Could not find station ID on the page."

        # 2. Call the real-time API endpoint you discovered
        # --- Logging for debugging ---
        # print("\n[get_live_departures] Step 2: Calling Real-time API...")
        api_url = f"https://www.vdl.lu/fr/bus/realtime?station={station_id}"
        # --- Logging for debugging ---
        # print(f"  [get_live_departures] API URL: {api_url}")
        response = requests.get(api_url, headers=headers, timeout=10)
        response.raise_for_status()
        # --- Logging for debugging ---
        # print(f"  [get_live_departures] API call successful (Status: {response.status_code}).")
        data = response.json()
        # --- Logging for debugging: Shows the full JSON object from the API ---
        # print(f"  [get_live_departures] Raw JSON response:\n{data}\n")

        # The API returns JSON containing an HTML string. We need to parse this HTML.
        # --- Logging for debugging ---
        # print("[get_live_departures] Step 3: Parsing HTML from JSON response...")
        html_content = data.get('html')
        if not html_content:
            # --- Logging for debugging ---
            # print("  [get_live_departures] ❌ No 'html' key found in JSON response.")
            return [], None # No HTML content in the response, so no departures.

        # --- Logging for debugging ---
        # print("  [get_live_departures] Found HTML content. Parsing it now...")
        soup = BeautifulSoup(html_content, 'html.parser')

        departures = []
        # Corrected selector based on your log file.
        departure_articles = soup.find_all('article', class_='block-node')
        # --- Logging for debugging: Confirms how many departure items were found ---
        # print(f"  [get_live_departures] Found {len(departure_articles)} departure articles.")

        for i, item in enumerate(departure_articles):
            # --- Logging for debugging: Indicates which article is being processed ---
            # print(f"    - Processing article {i+1}...")
            # Corrected selectors for line, destination, and time.
            line_div = item.find('div', class_='badge')
            dest_span = item.select_one('.block-node-content > span:last-of-type')
            time_span = item.select_one('.block-node-footer span > span')

            if not (line_div and dest_span and time_span):
                # --- Logging for debugging: Warns if an article has an unexpected structure ---
                # print(f"      -> ⚠️ Skipping article {i+1} due to missing elements.")
                continue

            line = line_div.text.strip()
            destination = dest_span.text.strip()
            time_str = time_span.text.strip()

            # The time might contain extra whitespace, let's clean it up.
            clean_time = ' '.join(time_str.split())
            departures.append({
                "line": line,
                "destination": destination,
                "time": clean_time
            })
            # --- Logging for debugging: Shows the data extracted from each article ---
            # print(f"      -> Line: {line}, Dest: {destination}, Time: {clean_time}")
        
        return departures, None

    except requests.exceptions.RequestException as e:
        return None, f"An error occurred during the request: {e}"
    except (json.JSONDecodeError, KeyError) as e:
        return None, f"Error processing API response: {e}"

if __name__ == "__main__":
    # Example URL to work with
    EXAMPLE_URL = "https://www.vdl.lu/fr/se-deplacer/en-bus/horaires-et-depart-en-temps-reel/arrets/arret-steinsel-um-gruef-quai-1"
    
    try:
        while True:
            clear_screen() # Re-enabled for clean monitoring output
            print(f"Fetching live departures for: {EXAMPLE_URL}")
            print(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            departures, error = get_live_departures(EXAMPLE_URL)
            
            if error:
                print(f"❌ Error: {error}")
            elif departures:
                for dep in departures:
                    print(f"  🚌 Line {dep['line']:<5} -> {dep['destination']:<50} | {dep['time']}")
            else:
                print("No departures found at this time.")

            # Wait before the next refresh
            print("\n\nNext update in 30 seconds... (Press Ctrl+C to exit)")
            time.sleep(30)
    except KeyboardInterrupt:
        print("\n👋 Exiting live departure monitor.")