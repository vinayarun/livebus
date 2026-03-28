# pip install requests beautifulsoup4

import string
import requests
import json
from bs4 import BeautifulSoup

def scrape_vdl_bus_stop_urls(page_url):
    """
    Fetches a single webpage and extracts all absolute URLs that point to a VDL bus stop page.
    """
    # The prefix for individual bus stop pages, e.g., /arrets/arret-badanstalt-quai-1
    target_prefix = "https://www.vdl.lu/fr/se-deplacer/en-bus/horaires-et-depart-en-temps-reel/arrets/arret-"

    try:
        # 1. Fetch the HTML Content
        response = requests.get(page_url, timeout=10)
        response.raise_for_status() # Raise an exception for bad status codes (4xx or 5xx)

        # 2. Parse the HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        found_urls = set() # Use a set to automatically handle duplicates

        # 3. Find and Filter Links
        # We look for all anchor (a) tags that have an 'href' attribute
        for link in soup.find_all('a', href=True):
            url = link['href']
            absolute_url = None
            
            # Construct the absolute URL from a relative one
            if url.startswith('/'):
                absolute_url = f"https://www.vdl.lu{url}"
            # It could already be an absolute URL
            elif url.startswith("https://www.vdl.lu/"):
                 absolute_url = url
            
            # 4. Filter by the specific bus stop page prefix
            if absolute_url and absolute_url.startswith(target_prefix):
                found_urls.add(absolute_url)

        return list(found_urls)

    except requests.exceptions.RequestException as e:
        print(f"An error occurred while scraping {page_url}: {e}")
        return []

# --- Test the Code ---
base_index_url = "https://www.vdl.lu/fr/se-deplacer/en-bus/horaires-et-depart-en-temps-reel/arrets"
all_found_urls = set()

print(f"Scraping all bus stop URLs from VDL, starting with base: {base_index_url}\n")

for letter in string.ascii_uppercase:
    index_url = f"{base_index_url}/{letter}"
    print(f"-> Scraping index page for letter '{letter}': {index_url}")
    urls_from_page = scrape_vdl_bus_stop_urls(index_url)
    all_found_urls.update(urls_from_page)

found_urls = sorted(list(all_found_urls))

if found_urls:
    print(f"✅ Found {len(found_urls)} unique bus stop URLs.")
    print("\n--- Example URLs ---")
    # Print the first 5 found URLs for verification
    for url in found_urls[:5]:
        print(f"* {url}")

    # --- Save the URLs to a file ---
    output_filename = "vdl_bus_stop_urls.json"
    print(f"\n💾 Saving URLs to {output_filename}...")
    with open(output_filename, 'w') as f:
        json.dump(found_urls, f, indent=4)
    print(f"✅ Successfully saved URLs to {output_filename}.")
else:
    print("❌ No URLs found or an error occurred.")