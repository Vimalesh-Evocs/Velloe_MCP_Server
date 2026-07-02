import requests

from bs4 import BeautifulSoup

from app.scraper.config import BASE_URL
from app.scraper.config import HEADERS
from app.scraper.config import TIMEOUT

from app.scraper.utils import normalize_url
from app.scraper.utils import is_internal


def discover_links(url):

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=TIMEOUT
    )

    soup = BeautifulSoup(response.text, "lxml")

    links = set()

    for a in soup.find_all("a", href=True):

        link = normalize_url(BASE_URL, a["href"])

        if is_internal(BASE_URL, link):

            if "#" not in link:

                links.add(link)

    return links