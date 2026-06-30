import requests


class LLMClient:

    def generate(self, messages, timeout=20):

        try:
            response = requests.post(
                "http://localhost:11434/api/chat",
                json={
                    "model": "llama3",
                    "messages": messages,
                    "stream": False
                },
                timeout=timeout
            )
            response.raise_for_status()

            return response.json()

        except Exception as e:
            return {
                "error": str(e),
                "message": {
                    "content": f"LLM Error: {str(e)}"
                }
            }


llm_client = LLMClient()
