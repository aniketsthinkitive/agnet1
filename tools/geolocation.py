"""Geolocation search using OpenStreetMap Nominatim."""

from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut


def geolocation_search(query: str) -> str:
    try:
        geolocator = Nominatim(user_agent="research_travel_agent")
        results = geolocator.geocode(query, exactly_one=False, limit=10)
        if not results:
            return f"No results found for: {query}"
        output = []
        for loc in results:
            output.append(f"- {loc.address} (lat: {loc.latitude}, lon: {loc.longitude})")
        return f"Found {len(results)} results for '{query}':\n" + "\n".join(output)
    except GeocoderTimedOut:
        return f"Geolocation search timed out for: {query}. Try again."
    except Exception as e:
        return f"Geolocation error: {str(e)}"
