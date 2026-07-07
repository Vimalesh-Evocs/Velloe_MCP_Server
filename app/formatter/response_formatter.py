class ResponseFormatter:

    """
    Decides output format.
    """

    def detect_format(self, question):

        q = question.lower()

        if "table" in q:
            return "table"

        if "json" in q:
            return "json"

        if "markdown" in q:
            return "markdown"

        if "bullet" in q:
            return "bullet"

        return "text"

    def format(self, content: str, fmt: str | None = None):
        if fmt in {"markdown", "table", "json", "bullet"}:
            return content
        return content


response_formatter = ResponseFormatter()