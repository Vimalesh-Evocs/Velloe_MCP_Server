from urllib.parse import urljoin, urlparse


def normalize_url(base, link):
    return urljoin(base, link)


def is_internal(base_url, url):
    return urlparse(base_url).netloc == urlparse(url).netloc