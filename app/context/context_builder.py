import json


class ContextBuilder:

    """
    Converts SQL rows and vector search
    into one clean prompt.
    """

    def build(self, retrieval_result):

        structured = retrieval_result["structured"]

        semantic = retrieval_result["semantic"]

        text = []

        text.append("========== DATABASE ==========\n")

        for table, rows in structured.items():

            text.append(f"\nTABLE : {table}\n")

            if not rows:

                text.append("No matching records.\n")

                continue

            for row in rows:

                text.append(str(row.__dict__))

        text.append("\n========== KNOWLEDGE ==========\n")

        for chunk in semantic:

            if isinstance(chunk, dict):

                text.append(chunk.get("text", ""))

            else:

                text.append(str(chunk))

        return "\n".join(text)


context_builder = ContextBuilder()