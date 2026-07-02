from bs4 import BeautifulSoup


def clean_html(html: str):

    soup = BeautifulSoup(html, "lxml")

    # Remove unwanted tags
    for tag in soup([
        "script",
        "style",
        "noscript",
        "svg",
        "iframe",
        "header",
        "footer",
        "nav"
    ]):
        tag.decompose()

    text = soup.get_text(separator="\n")

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    return "\n".join(lines)