class PageClassifier:

    def classify(self, page):

        url = page["url"].lower()

        if "service" in url:
            return "services"

        if "product" in url:
            return "products"

        if "leadership" in url:
            return "leadership"

        if "about" in url:
            return "companies"

        if "location" in url:
            return "locations"

        if "contact" in url:
            return "contacts"

        if "case" in url:
            return "case_studies"

        return "knowledge_pages"


page_classifier = PageClassifier()