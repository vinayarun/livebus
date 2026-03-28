import os
import requests
from flask import Flask, request, jsonify

# To run this:
# 1. pip install Flask requests
# 2. Set the API key as an environment variable:
#    export TRANSPORT_API_KEY="e8c876f7-73f5-417e-9b0c-cd01210a18f9"
# 3. Run the server:
#    flask --app proxy_server run

app = Flask(__name__)

# Your secret API key is loaded from an environment variable, not hardcoded.
API_KEY = os.environ.get("TRANSPORT_API_KEY")
BASE_URL = "https://cdt.hafas.de/opendata/apiserver/"

@app.route("/departures")
def get_departures():
    """
    A proxy endpoint to fetch departure information.
    The client app calls this endpoint instead of the real API.
    Example: /departures?id=200401001
    """
    if not API_KEY:
        return jsonify({"error": "Server is not configured with an API key."}), 500

    # Get the stop ID from the client's request
    stop_id = request.args.get('id')
    if not stop_id:
        return jsonify({"error": "The 'id' parameter is required."}), 400

    # Prepare the request to the real transport API, adding the secret key
    params = {
        "accessId": API_KEY,
        "id": stop_id,
        "format": "json"
    }

    # Call the real API and return its response directly to the client
    response = requests.get(BASE_URL + "departureBoard", params=params)
    return jsonify(response.json())