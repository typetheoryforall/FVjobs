"""Coarse regions for the board's Region filter, read from each role's free-text
`location`.

`regions(entry)` returns the regions a role is open in. A role listed in several
places ("London, UK / New York, NY") gets every region it names. A role open to
remote workers anywhere gets WORLDWIDE, which the filter shows under every
region. A location the table cannot place (such as "Not stated") gets no
region, so the role shows only under "Anywhere"; `scripts/validate.py` warns
about those, so add the missing place here when it does.
"""
import re

# In the order the filter offers them: a fixed order, roughly the size of each
# region on the board in December 2026, so the buttons don't move as counts
# change. Only regions with roles are shown.
REGION_LABEL = {
    "north-america": "North America",
    "europe": "Europe",
    "asia": "Asia",
    "middle-east": "Middle East",
    "latin-america": "Latin America",
    "oceania": "Oceania",
    "africa": "Africa",
}
WORLDWIDE = "*"

US_STATES = (
    "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT "
    "NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC"
).split()
CA_PROVINCES = "AB BC MB NB NL NS ON PE QC SK".split()

# Places matched as whole words, case-insensitively, anywhere in the location.
# Countries first; cities only where postings name a city without its country.
PLACES = {
    "north-america": [
        "United States", "USA", "U.S.", "US", "Canada", "Mexico",
        "D.C.", "Washington DC", "Silicon Valley", "SF Bay Area", "Bay Area", "New York", "San Francisco",
        "Seattle", "Boston", "Austin", "Central Texas", "Toronto", "Ottawa", "Vancouver", "Montreal",
        "Waterloo",
    ],
    "latin-america": [
        "Latin America", "LATAM", "Brazil", "Argentina", "Uruguay", "Chile", "Colombia", "Peru",
        "Costa Rica",
    ],
    "europe": [
        "Europe", "EU", "EMEA", "UK", "United Kingdom", "England", "Scotland", "Wales", "Northern Ireland",
        "Ireland", "France", "Germany", "Spain", "Portugal", "Italy", "Netherlands", "Belgium",
        "Luxembourg", "Switzerland", "Austria", "Denmark", "Sweden", "Norway", "Finland", "Iceland",
        "Estonia", "Latvia", "Lithuania", "Poland", "Czech Republic", "Czechia", "Slovakia", "Hungary",
        "Slovenia", "Croatia", "Serbia", "Romania", "Bulgaria", "Greece", "Cyprus", "Malta", "Ukraine",
        "London", "Cambridge, UK", "Oxford", "Edinburgh", "Bristol", "Paris", "Saclay", "Grenoble",
        "Aix-en-Provence", "Munich", "Berlin", "Zurich", "Zürich", "Lausanne", "Amsterdam", "Delft",
        "Kraków", "Krakow", "Copenhagen", "Stockholm", "Vienna", "Budapest", "Barcelona", "Madrid",
        "Lisbon", "Milan", "Rome",
    ],
    "middle-east": [
        "Israel", "Tel Aviv", "Haifa", "Herzliya", "Yokneam", "Jerusalem", "Ra'anana", "Petah Tikva",
        "United Arab Emirates", "UAE", "Abu Dhabi", "Dubai", "Saudi Arabia", "Qatar", "Turkey", "Türkiye",
    ],
    "asia": [
        "Asia", "APAC", "India", "Pakistan", "Bangladesh", "Sri Lanka", "China", "Hong Kong", "Taiwan",
        "Japan", "South Korea", "Korea", "Singapore", "Malaysia", "Vietnam", "Thailand", "Indonesia",
        "Philippines", "Bangalore", "Bengaluru", "Hyderabad", "Pune", "Noida", "Chennai", "Delhi",
        "Gurgaon", "Gurugram", "Mumbai", "Ahmedabad", "Hsinchu", "Taipei", "Shanghai", "Beijing",
        "Shenzhen", "Hangzhou", "Tokyo", "Seoul", "Penang",
    ],
    "oceania": ["Australia", "New Zealand", "Sydney", "Melbourne", "Canberra", "Brisbane"],
    "africa": ["Africa", "South Africa", "Nigeria", "Kenya", "Egypt", "Morocco", "Ghana", "Rwanda"],
}
_WORLDWIDE = re.compile(r"\b(anywhere|worldwide|world-wide|global(ly)?|any location|international)\b", re.I)
# "CA" after a comma is California, not Canada: postings write the province names.
_STATE = re.compile(r",\s*(?:%s)\b(?!\.)" % "|".join(US_STATES))
_PROVINCE = re.compile(r",\s*(?:%s)\b" % "|".join(CA_PROVINCES))
_PLACE = [
    (region, re.compile(r"(?<![\w.])%s(?![\w])" % re.escape(p), re.I if len(p) > 3 or "." in p else 0))
    for region, places in PLACES.items()
    for p in places
]


def regions(entry):
    """The set of region keys a role is open in, WORLDWIDE, or an empty set."""
    loc = entry.get("location", "")
    if entry.get("remote") == "remote-worldwide" or _WORLDWIDE.search(loc):
        return {WORLDWIDE}
    found = {region for region, pattern in _PLACE if pattern.search(loc)}
    if _STATE.search(loc):
        found.add("north-america")
    if _PROVINCE.search(loc):
        found.add("north-america")
    return found
