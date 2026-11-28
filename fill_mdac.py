"""
MDAC Auto-Fill — Malaysia Digital Arrival Card
Reads travelers.csv, fills the MDAC form for each traveler marked 'Yes'.
You verify and submit each form manually.
"""

import csv
import os
import sys
from datetime import datetime

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config", "travelers.csv")
URL = "https://imigresen-online.imi.gov.my/mdac/main?registerMain"

# Form field mappings
SEX_MAP = {"male": "1", "female": "2"}

ACCOMMODATION_MAP = {
    "hotel": "01",
    "hotel/motel/rest house": "01",
    "friends": "02",
    "relatives": "02",
    "residence of friends/relatives": "02",
    "others": "99",
}

STATE_MAP = {
    "johor": "01", "kedah": "02", "kelantan": "03", "melaka": "04",
    "negeri sembilan": "05", "pahang": "06", "pulau pinang": "07",
    "penang": "07", "perak": "08", "perlis": "09", "selangor": "10",
    "terengganu": "11", "sabah": "12", "sarawak": "13",
    "kuala lumpur": "14", "wp kuala lumpur": "14",
    "labuan": "15", "wp labuan": "15",
    "putrajaya": "16", "wp putrajaya": "16",
}

TRAVEL_MODE_MAP = {"air": "1", "land": "2", "sea": "3", "car": "2", "bus": "2"}


def load_travelers():
    if not os.path.exists(CONFIG_PATH):
        print(f"\nERROR: travelers.csv not found at {CONFIG_PATH}")
        print("Copy config/travelers.csv.example to config/travelers.csv and fill in your details.\n")
        sys.exit(1)
    travelers = []
    with open(CONFIG_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            travelers.append(row)
    return travelers


def get_trip_dates():
    print()
    while True:
        arrival = input("  Arrival date   (DD/MM/YYYY): ").strip()
        try:
            datetime.strptime(arrival, "%d/%m/%Y")
            break
        except ValueError:
            print("  Invalid format — use DD/MM/YYYY")
    while True:
        departure = input("  Departure date (DD/MM/YYYY): ").strip()
        try:
            datetime.strptime(departure, "%d/%m/%Y")
            break
        except ValueError:
            print("  Invalid format — use DD/MM/YYYY")
    return arrival, departure


def set_date(page, field_id, value):
    """Set a readonly jQuery datepicker field via JavaScript."""
    page.evaluate(f"""
        (function() {{
            var el = document.getElementById('{field_id}');
            if (!el) return;
            el.removeAttribute('readonly');
            el.value = '{value}';
            el.dispatchEvent(new Event('input', {{bubbles: true}}));
            el.dispatchEvent(new Event('change', {{bubbles: true}}));
            if (typeof $ !== 'undefined') {{
                try {{
                    $('#{field_id}').datepicker('setDate',
                        $.datepicker.parseDate('dd/mm/yy', '{value}'));
                }} catch(e) {{}}
            }}
        }})();
    """)


def fill_form(page, traveler, arrival_date, departure_date):
    page.goto(URL, wait_until="networkidle", timeout=30000)

    # --- Personal Information ---
    page.fill("#name", traveler["name"])
    page.fill("#passNo", traveler["passport_number"])

    # Date of birth — readonly jQuery datepicker, must use JS
    set_date(page, "dob", traveler["dob"])

    # Nationality dropdown (3-letter ISO code e.g. SGP)
    page.select_option("#nationality", traveler["nationality"].upper())

    # Place of birth dropdown
    page.select_option("#pob", traveler["place_of_birth"].upper())

    # Sex
    sex_val = SEX_MAP.get(traveler["sex"].lower(), "1")
    page.select_option("#sex", sex_val)

    # Passport expiry — also readonly jQuery datepicker
    set_date(page, "passExpDte", traveler["passport_expiry"])

    # Email (filled twice)
    page.fill("#email", traveler["email"])
    page.fill("#confirmEmail", traveler["email"])

    # Phone country code (numeric, e.g. 65 for Singapore)
    page.select_option("#region", str(traveler["country_code"]))

    # Mobile number
    page.fill("#mobile", str(traveler["mobile"]))

    # --- Travelling Information ---
    # Arrival/departure also use the datepicker
    set_date(page, "arrDt", arrival_date)
    set_date(page, "depDt", departure_date)

    # Mode of travel (always LAND=2 for car)
    mode_val = TRAVEL_MODE_MAP.get(traveler.get("mode_of_travel", "car").lower(), "2")
    page.select_option("#trvlMode", mode_val)

    # Transport number (car plate / flight number)
    if traveler.get("transport_number"):
        page.fill("#vesselNm", traveler["transport_number"])

    # Last port of embarkation (country code, SGP for Singapore)
    page.select_option("#embark", "SGP")

    # Accommodation type
    acc_key = traveler["accommodation_type"].lower()
    acc_val = ACCOMMODATION_MAP.get(acc_key, "01")
    page.select_option("#accommodationStay", acc_val)

    # Accommodation address
    page.fill("#accommodationAddress1", traveler["accommodation_address1"])
    if traveler.get("accommodation_address2"):
        page.fill("#accommodationAddress2", traveler["accommodation_address2"])

    # State — select by value code
    state_val = STATE_MAP.get(traveler["accommodation_state"].lower(),
                              traveler["accommodation_state"])
    page.select_option("#accommodationState", state_val)

    # City — dynamically loaded after state; wait then select by text
    try:
        page.wait_for_function(
            "document.getElementById('accommodationCity').options.length > 1",
            timeout=5000,
        )
        page.select_option("#accommodationCity", label=traveler["accommodation_city"].upper())
    except Exception:
        print(f"    ⚠  Could not auto-select city '{traveler['accommodation_city']}' — please select it manually.")

    # Postcode
    page.fill("#accommodationPostcode", str(traveler["accommodation_postcode"]))


def main():
    print("\n╔══════════════════════════════════════╗")
    print("║      MDAC Auto-Fill  v1.0            ║")
    print("╚══════════════════════════════════════╝")

    travelers = load_travelers()
    active = [t for t in travelers if t.get("traveling", "").strip().lower() == "yes"]

    if not active:
        print("\nNo travelers marked as 'Yes' in travelers.csv — nothing to do.\n")
        sys.exit(0)

    print(f"\nTravelers for this trip ({len(active)}):")
    for i, t in enumerate(active, 1):
        print(f"  {i}. {t['name']}  ({t['passport_number']})")

    print("\nEnter trip dates (same for all travelers):")
    arrival, departure = get_trip_dates()

    print(f"\nFilling {len(active)} form(s) — browser will open for each person.")
    print("Review each form, complete the CAPTCHA, then submit.")
    print("Press Enter here after submitting each one.\n")

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright not installed. Run:  pip3 install playwright && playwright install chromium")
        sys.exit(1)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=100)
        for i, traveler in enumerate(active, 1):
            print(f"[{i}/{len(active)}] Opening form for: {traveler['name']} ...", end=" ", flush=True)
            context = browser.new_context()
            page = context.new_page()
            try:
                fill_form(page, traveler, arrival, departure)
                print("done ✓")
            except Exception as e:
                print(f"\n    ✗ Error filling form: {e}")
                print("    The browser is still open — fill remaining fields manually.")

            input(f"    → Review, complete CAPTCHA and submit the form for {traveler['name'].split()[0]},"
                  f" then press Enter to continue...")
            context.close()

    print("\n✓ All done! Safe travels.\n")


if __name__ == "__main__":
    main()
