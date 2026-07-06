from app.rag.local_knowledge import local_knowledge


def scrape_velloe_website():
    return local_knowledge.refresh()


if __name__ == "__main__":
    result = scrape_velloe_website()
    print(result["message"])
