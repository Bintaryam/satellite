"""Fetch orbital elements from CelesTrak for the satellite selected in main.py."""

import urllib.error  # Lets us handle HTTP and connection failures.
import urllib.request  # Sends the HTTP request to CelesTrak, as this is where we get the TLE data from.

# This endpoint serves orbital data for the catalog number (NORAD ID) in the query.
BASE_URL = "https://celestrak.org/NORAD/elements/gp.php"


def get_tle(norad_id: str | int) -> tuple[str, str] | None:
    """Takes in a NORAD ID (string or integer) and returns two TLE lines as a tuple of strings, or None if the fetch fails."""
    
    # Accept IDs like 43676 from main.py and text IDs from the satellite CSV.
    clean_id = str(norad_id).strip() # Remove whitespace and convert to string for URL construction.
    if not clean_id.isascii() or not clean_id.isdecimal(): # Ensure the ID is a valid ASCII decimal string (only english digits).
        return None

    # CATNR selects the satellite. 2LE gives the element lines.
    url = f"{BASE_URL}?CATNR={clean_id}&FORMAT=2LE" # Construct the URL to fetch the TLE data for the given NORAD ID.
    request = urllib.request.Request(url, headers={"User-Agent": "python-tle-fetcher"}) # Create a request object with a custom User-Agent header to avoid being blocked by the server.

    # Use a try-except block to handle potential network errors when fetching the TLE data.
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            # TLE fields use fixed columns, so keep the spacing within each line.
            lines = response.read().decode("utf-8").splitlines() # You can only read the response once, so we decode it and split it into lines immediately which puts each line into a list.

    except urllib.error.URLError as error:
        print(f"Network error fetching NORAD ID {clean_id}: {error}") # Print the error message to the console for debugging purposes.
        return None

    # Response validation: Both TLE lines must be 69 characters each and carry the requested ID in columns 3–7 (line[2:7]).
    catalog_number = clean_id.lstrip("0") # Remove leading zeros from the catalog number for comparison with the TLE lines.
    if len(lines) != 2 or not all(
        len(line) == 69
        and line.startswith(f"{line_number} ") # Check that each line starts with the correct line number (1 or 2) followed by a space.
        and line[2:7].strip().lstrip("0") == catalog_number # Check that the catalog number in the TLE line matches the requested NORAD ID, ignoring leading zeros and whitespace.
        for line_number, line in enumerate(lines, start=1) # Enumerate the lines starting from 1 to check each line's format and content.
    ):
        return None

    line1, line2 = lines
    return line1, line2
