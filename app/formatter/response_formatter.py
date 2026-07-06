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


response_formatter = ResponseFormatter()