import re


class EntityExtractor:

    """
    Enterprise Entity Extractor

    Extracts business entities from
    natural language questions.

    Later this can be replaced by
    an LLM or SpaCy NER model.
    """

    STOP_WORDS = {

        "tell",
        "me",
        "about",
        "show",
        "list",
        "give",
        "what",
        "which",
        "who",
        "where",
        "when",
        "why",
        "how",
        "is",
        "are",
        "the",
        "a",
        "an",
        "of",
        "all",
        "our",
        "their",
        "does",
        "do",
        "have",
        "has",
        "provide",
        "provides",
        "please"

    }

    def extract(self, question: str):

        # Remove punctuation

        cleaned = re.sub(
            r"[^A-Za-z0-9 ]",
            "",
            question
        )

        words = cleaned.split()

        entities = []

        for word in words:

            if word.lower() not in self.STOP_WORDS:

                entities.append(word)

        return entities


entity_extractor = EntityExtractor()