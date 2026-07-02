from bs4 import BeautifulSoup

from app.scraper.cleaner import clean_html


def parse_page(html: str, url: str):

    soup = BeautifulSoup(html, "lxml")

    title = ""

    if soup.title:
        title = soup.title.text.strip()

    content = clean_html(html)

    return {
        "url": url,
        "title": title,
        "content": content
    }