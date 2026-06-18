#!/usr/bin/env python3
"""
MagicBricks Bangalore new-project scraper.

Fetches the same paginated project-card API used by
https://www.magicbricks.com/new-projects-Bangalore, normalizes it to the
CSV model consumed by index.html, and stores raw/normalized JSON snapshots
for debugging API changes.
"""

import argparse
import csv
import html
import json
import math
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path


BASE_URL = "https://www.magicbricks.com"
CITY_ID = "3327"
CITY_NAME = "Bangalore"
PROJECTS_URL = f"{BASE_URL}/new-projects-Bangalore"
PROJECT_CARDS_URL = f"{BASE_URL}/mbproject/newProjectCards"
PROJECT_COUNT_URL = f"{BASE_URL}/mbproject/getProjectCount"

CSV_FIELDS = [
    "name",
    "location",
    "price",
    "area",
    "bhk",
    "developer",
    "magicbricks_url",
    "latitude",
    "longitude",
    "project_id",
]

BANGALORE_CENTER = (12.9716, 77.5946)

# Common Bangalore locality coordinates. Missing localities are resolved once
# through Nominatim and cached in geocode_cache.json.
BANGALORE_AREAS = {
    "Aavalahalli": (13.0328, 77.7519),
    "Anekal": (12.7111, 77.6956),
    "Attibele": (12.7789, 77.7726),
    "Bagaluru": (13.1328, 77.6681),
    "Banashankari": (12.9255, 77.5468),
    "Banashankari Stage 6": (12.8851, 77.5236),
    "Bannerghatta Main Road": (12.8877, 77.5976),
    "Bannerghatta Road": (12.8877, 77.5976),
    "Basavanagudi": (12.9417, 77.5750),
    "Begur": (12.8788, 77.6377),
    "Begur Road": (12.8667, 77.6000),
    "Bellandur": (12.9304, 77.6784),
    "Bidadi": (12.7986, 77.3847),
    "Bidarahalli": (13.0600, 77.7870),
    "Bommanahalli": (12.9081, 77.6239),
    "Bommasandra": (12.8162, 77.6911),
    "Budigere Cross": (13.0664, 77.7500),
    "Budigere Road": (13.0831, 77.7470),
    "Chandapura": (12.8009, 77.7040),
    "Chikkaballapur": (13.4355, 77.7315),
    "Chikkajala": (13.1719, 77.6322),
    "Chikkanagamangala": (12.8165, 77.7022),
    "Chokkanahalli": (13.0874, 77.6375),
    "Choodasandra": (12.8846, 77.6778),
    "Cooke Town": (13.0033, 77.6227),
    "Dasanapura": (13.0504, 77.4328),
    "Devanahalli": (13.2437, 77.7137),
    "Devanhalli": (13.2437, 77.7137),
    "Doddaballapur Main Road": (13.1577, 77.5810),
    "Doddaballapura": (13.2927, 77.5381),
    "Doddaballapur": (13.2927, 77.5381),
    "Doddakannelli": (12.9087, 77.7064),
    "Doddagubbi": (13.0653, 77.6810),
    "Doddanekundi": (12.9792, 77.6964),
    "Electronic City": (12.8398, 77.6770),
    "Electronic City Phase 1": (12.8452, 77.6602),
    "Electronic City Phase 2": (12.8458, 77.6821),
    "Phase 1 Electronics City": (12.8452, 77.6602),
    "Gottigere": (12.8564, 77.5888),
    "Gunjur": (12.9207, 77.7365),
    "Halanayakanahalli": (12.8990, 77.7175),
    "Hebbal": (13.0358, 77.5970),
    "Hennur": (13.0355, 77.6439),
    "Hennur Main Road": (13.0414, 77.6470),
    "Hoodi": (12.9919, 77.7159),
    "Horamavu": (13.0273, 77.6602),
    "Hosa Road": (12.8706, 77.6564),
    "Hoskote": (13.0707, 77.7980),
    "Hosur Road": (12.8954, 77.6384),
    "HSR Extension": (12.9116, 77.6389),
    "Hsr Layout": (12.9116, 77.6389),
    "Hulimavu": (12.8788, 77.6027),
    "Huskur": (12.8415, 77.7114),
    "Indiranagar": (12.9784, 77.6408),
    "Ittangur": (12.8599, 77.7868),
    "Jakkur": (13.0786, 77.6066),
    "Jalahalli": (13.0528, 77.5419),
    "Jayanagar": (12.9250, 77.5938),
    "Jigani": (12.7845, 77.6419),
    "J P Nagar": (12.9063, 77.5857),
    "JP Nagar": (12.9063, 77.5857),
    "Kadugodi": (12.9955, 77.7609),
    "Kaggalipura": (12.8002, 77.5086),
    "Kanakapura Road": (12.8879, 77.5483),
    "Kannamangala": (13.0088, 77.7714),
    "Kasaba Hobli": (13.0861, 77.5859),
    "Kasavanahalli": (12.9012, 77.6751),
    "Kempegowda International Airport Road": (13.1986, 77.7066),
    "Kengeri": (12.9177, 77.4838),
    "Kodathi": (12.8942, 77.7210),
    "Kodigehalli": (13.0580, 77.5739),
    "Kogilu Main Road": (13.0978, 77.6091),
    "Kogilu": (13.0978, 77.6091),
    "Koramangala": (12.9352, 77.6245),
    "Kothanur": (13.0614, 77.6486),
    "KR Puram": (13.0075, 77.6959),
    "Krishnarajapura": (13.0075, 77.6959),
    "Kudlu": (12.8892, 77.6504),
    "Mahadevapura": (12.9916, 77.6926),
    "Malleshwaram": (13.0031, 77.5643),
    "Marathahalli": (12.9591, 77.6974),
    "Mathikere": (13.0324, 77.5576),
    "Medahalli": (13.0189, 77.7201),
    "Mysore Road": (12.9467, 77.5301),
    "Naagarabhaavi": (12.9719, 77.5128),
    "Nagasandra": (13.0466, 77.5007),
    "Nagavara": (13.0422, 77.6209),
    "Nandi Hills": (13.3702, 77.6835),
    "Navarathna Agrahara": (13.1770, 77.6510),
    "Nelamangala": (13.1020, 77.3900),
    "Old Madras Road": (13.0151, 77.7048),
    "Panathur": (12.9355, 77.7011),
    "Padmanabhanagar": (12.9181, 77.5577),
    "Rajanukunte": (13.1717, 77.5659),
    "Rajajinagar": (12.9915, 77.5545),
    "Rajarajeshwari Nagar": (12.9149, 77.5206),
    "Ramohalli": (12.9154, 77.4160),
    "RR Nagar": (12.9149, 77.5206),
    "Sahakar Nagar": (13.0624, 77.5878),
    "Sarjapur": (12.8608, 77.7860),
    "Sarjapur Attibele Road": (12.8073, 77.7315),
    "Sarjapur Road": (12.9068, 77.7068),
    "Singasandra": (12.8808, 77.6429),
    "Soukya Road": (12.9915, 77.8042),
    "Tavarekere": (12.9229, 77.4012),
    "Thanisandra": (13.0559, 77.6325),
    "Thanisandra Main Road": (13.0628, 77.6335),
    "Tumkur Road": (13.0358, 77.4933),
    "Uttarahalli": (12.9056, 77.5459),
    "Varthur": (12.9406, 77.7460),
    "Vidyaranyapura": (13.0760, 77.5577),
    "Whitefield": (12.9698, 77.7499),
    "Yelahanka": (13.1007, 77.5963),
    "Yelahanka New Town": (13.0968, 77.5829),
    "Yeswanthpur": (13.0238, 77.5529),
}


def clean_text(value):
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        value = ", ".join(clean_text(item) for item in value if clean_text(item))
    value = re.sub(r"<[^>]*>", " ", str(value))
    value = html.unescape(value)
    return re.sub(r"\s+", " ", value).strip()


def request_json(url, params=None, timeout=30, retries=3):
    if params:
        url = f"{url}?{urllib.parse.urlencode(params, doseq=True)}"
    headers = {
        "Accept": "application/json,text/plain,*/*",
        "Referer": PROJECTS_URL,
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/125.0 Safari/537.36"
        ),
    }
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8", errors="replace"))
        except Exception as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(1.5 * attempt)
    raise RuntimeError(f"Failed to fetch {url}: {last_error}") from last_error


def normalize_url(value):
    value = clean_text(value)
    if not value:
        return ""
    if value.startswith("http"):
        return value
    return f"{BASE_URL}/{value.lstrip('/')}"


def normalize_price(card):
    show_range = clean_text(card.get("showPriceRange"))
    if show_range.lower() in {"call for price", "price on request", "0"}:
        return "Call for price"

    if show_range and "," in show_range:
        low, high = [clean_text(part) for part in show_range.split(",", 1)]
        if low in {"0", ""} and high in {"0", ""}:
            return "Call for price"
        if low and high and low != high:
            return f"₹{low} - ₹{high}"
        if low:
            return f"₹{low}"

    low = clean_text(card.get("minPriceDesc"))
    high = clean_text(card.get("maxPriceDesc"))
    if low in {"0", ""} and high in {"0", ""}:
        return "Call for price"
    if low and high and low != high:
        return f"₹{low} - ₹{high}"
    if low or high:
        price = low or high
        return "Call for price" if price == "0" else f"₹{price}"
    return "Call for price"


def normalize_bhk(card):
    values = []
    for key in ("visBd", "bdCluster", "bd"):
        raw = card.get(key)
        if raw is None:
            continue
        if isinstance(raw, list):
            parts = raw
        else:
            parts = re.split(r"[,|]", str(raw))
        for part in parts:
            match = re.search(r"\d+", str(part))
            if match:
                values.append(int(match.group(0)))

    if not values:
        unit_info = clean_text(card.get("unitInfo"))
        for match in re.finditer(r"(?:^|\|)\s*(\d+)\s*,", unit_info):
            values.append(int(match.group(1)))

    values = sorted(set(value for value in values if 0 < value < 20))
    if not values:
        return "N/A"
    if len(values) == 1:
        return f"{values[0]} BHK"
    return f"{', '.join(str(value) for value in values)} BHK"


def normalize_area(card):
    project_area = clean_text(card.get("projArea"))
    project_unit = clean_text(card.get("projAreaUnitDesc"))
    if project_area and project_unit:
        return f"{project_area} {project_unit}"

    unit_info = clean_text(card.get("unitInfo"))
    sizes = []
    for match in re.finditer(r",\s*([\d.]+)\s*(Sq-ft|Sq\.? ?ft|sqft)", unit_info, re.I):
        sizes.append(float(match.group(1)))
    if sizes:
        low = int(min(sizes))
        high = int(max(sizes))
        return f"{low} Sq-ft" if low == high else f"{low} - {high} Sq-ft"
    return "N/A"


def normalize_location(card):
    locality = clean_text(card.get("lmtDName") or card.get("localityName"))
    city = clean_text(card.get("ctname") or CITY_NAME)
    if locality and city and city.lower() not in locality.lower():
        return f"{locality}, {city}"
    return locality or city or CITY_NAME


def locality_from_location(location):
    location = clean_text(location)
    for suffix in (", Bangalore", ", Bengaluru", " Bangalore", " Bengaluru"):
        location = location.replace(suffix, "")
    return location.strip(" ,")


def coords_from_card(card):
    lat_keys = ("latitude", "lat", "projectLatitude", "projLatitude")
    lon_keys = ("longitude", "lon", "lng", "projectLongitude", "projLongitude")
    lat = next((card.get(key) for key in lat_keys if card.get(key)), None)
    lon = next((card.get(key) for key in lon_keys if card.get(key)), None)
    try:
        if lat is not None and lon is not None:
            return float(lat), float(lon)
    except (TypeError, ValueError):
        pass
    return None


def load_geocode_cache(path):
    cache = {}
    if path.exists():
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            for key, value in raw.items():
                cache[key] = (float(value[0]), float(value[1]))
        except Exception:
            cache = {}
    for key, value in BANGALORE_AREAS.items():
        cache[key.lower()] = value
    return cache


def save_geocode_cache(cache, path):
    serializable = {key: [value[0], value[1]] for key, value in sorted(cache.items())}
    path.write_text(json.dumps(serializable, indent=2, ensure_ascii=False), encoding="utf-8")


def geocode_location(location, cache, online=True):
    locality = locality_from_location(location)
    if not locality:
        return BANGALORE_CENTER

    normalized = locality.lower()
    if normalized in cache and cache[normalized] != BANGALORE_CENTER:
        return cache[normalized]

    for area, coords in BANGALORE_AREAS.items():
        if area.lower() in normalized or normalized in area.lower():
            cache[normalized] = coords
            return coords

    if normalized in cache:
        return cache[normalized]

    if online:
        query = f"{locality}, Bangalore, Karnataka, India"
        url = "https://nominatim.openstreetmap.org/search"
        params = {"q": query, "format": "json", "limit": 1}
        try:
            data = request_json(url, params=params, timeout=12, retries=1)
            if data:
                coords = (float(data[0]["lat"]), float(data[0]["lon"]))
                cache[normalized] = coords
                time.sleep(1.0)
                return coords
        except Exception:
            pass

    cache[normalized] = BANGALORE_CENTER
    return BANGALORE_CENTER


def normalize_card(card, geocode_cache, online_geocode=True):
    location = normalize_location(card)
    coords = coords_from_card(card)
    if coords is None:
        coords = geocode_location(location, geocode_cache, online=online_geocode)

    return {
        "name": clean_text(card.get("psmName") or card.get("name") or card.get("title")) or "N/A",
        "location": location,
        "price": normalize_price(card),
        "area": normalize_area(card),
        "bhk": normalize_bhk(card),
        "developer": clean_text(card.get("devName") or card.get("developerName")) or "N/A",
        "magicbricks_url": normalize_url(card.get("pdpUrl") or card.get("oldPdpUrl")),
        "latitude": f"{coords[0]:.6f}",
        "longitude": f"{coords[1]:.6f}",
        "project_id": clean_text(card.get("psmid") or card.get("prjConId") or card.get("prjid")),
    }


def dedupe_projects(projects):
    unique = []
    seen = set()
    for project in projects:
        key = None
        if project.get("project_id"):
            key = ("id", project["project_id"])
        elif project.get("magicbricks_url"):
            key = ("url", project["magicbricks_url"])
        else:
            key = ("name_location", project["name"].lower(), project["location"].lower())
        if key in seen:
            continue
        seen.add(key)
        unique.append(project)
    return unique


def fetch_project_count():
    try:
        count = request_json(PROJECT_COUNT_URL, {"city": CITY_ID})
        if isinstance(count, int):
            return count
        if isinstance(count, str) and count.isdigit():
            return int(count)
    except Exception:
        return None
    return None


def fetch_all_cards(max_pages=None, delay=0.25):
    first = request_json(PROJECT_CARDS_URL, {"pageNo": 1, "city": CITY_ID})
    page_count = int(first.get("pageCount") or 1)
    total_count = int(first.get("totalCount") or 0)
    pages_to_fetch = min(page_count, max_pages) if max_pages else page_count

    raw_pages = [first]
    cards = list(first.get("projectsCards") or [])
    print(f"Page 1/{pages_to_fetch}: {len(cards)} cards")

    for page_no in range(2, pages_to_fetch + 1):
        page = request_json(PROJECT_CARDS_URL, {"pageNo": page_no, "city": CITY_ID})
        page_cards = list(page.get("projectsCards") or [])
        raw_pages.append(page)
        cards.extend(page_cards)
        print(f"Page {page_no}/{pages_to_fetch}: {len(page_cards)} cards")
        if delay:
            time.sleep(delay)

    return {
        "pageCount": page_count,
        "totalCount": total_count,
        "cardsCount": len(cards),
        "pages": raw_pages,
        "cards": cards,
    }


def write_csv(projects, path):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(projects)


def write_json(data, path):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def validate_projects(projects, min_count=2000):
    if len(projects) < min_count:
        raise AssertionError(f"Expected at least {min_count} projects, got {len(projects)}")

    duplicate_ids = len(projects) - len({p["project_id"] for p in projects if p["project_id"]})
    duplicate_urls = len(projects) - len({p["magicbricks_url"] for p in projects if p["magicbricks_url"]})
    if duplicate_ids > 0:
        raise AssertionError(f"Found duplicate project ids: {duplicate_ids}")
    if duplicate_urls > 0:
        raise AssertionError(f"Found duplicate project URLs: {duplicate_urls}")

    required = ("name", "location", "price", "magicbricks_url")
    for field in required:
        filled = sum(1 for project in projects if project.get(field) and project[field] != "N/A")
        ratio = filled / len(projects)
        if ratio < 0.90:
            raise AssertionError(f"Only {ratio:.1%} of rows have {field}")

    for project in projects:
        float(project["latitude"])
        float(project["longitude"])


def main():
    parser = argparse.ArgumentParser(description="Scrape MagicBricks Bangalore new projects.")
    parser.add_argument("--max-pages", type=int, default=None, help="Limit pages for debugging.")
    parser.add_argument("--min-count", type=int, default=2000, help="Minimum expected unique rows.")
    parser.add_argument("--no-online-geocode", action="store_true", help="Use only cached/locality fallback coordinates.")
    parser.add_argument("--delay", type=float, default=0.25, help="Delay between MagicBricks pages.")
    args = parser.parse_args()

    expected_count = fetch_project_count()
    if expected_count:
        print(f"MagicBricks count endpoint: {expected_count}")

    fetched = fetch_all_cards(max_pages=args.max_pages, delay=args.delay)
    print(
        f"Fetched {fetched['cardsCount']} raw cards from "
        f"{min(fetched['pageCount'], args.max_pages or fetched['pageCount'])} pages"
    )

    geocode_cache_path = Path("geocode_cache.json")
    geocode_cache = load_geocode_cache(geocode_cache_path)

    projects = [
        normalize_card(card, geocode_cache, online_geocode=not args.no_online_geocode)
        for card in fetched["cards"]
    ]
    projects = dedupe_projects(projects)

    write_json(fetched, Path("projects_raw.json"))
    write_json(projects, Path("projects.json"))
    write_csv(projects, Path("projects.csv"))
    save_geocode_cache(geocode_cache, geocode_cache_path)

    if args.max_pages is None:
        validate_projects(projects, min_count=args.min_count)

    print(f"Saved {len(projects)} unique projects to projects.csv")
    if expected_count:
        delta = expected_count - len(projects)
        print(f"Count delta vs MagicBricks count endpoint: {delta}")


if __name__ == "__main__":
    main()
