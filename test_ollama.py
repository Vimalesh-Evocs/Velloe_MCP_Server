import requests

res = requests.post(
    "http://localhost:11434/api/chat",
    json={
        "model": "llama3",
        "messages": [
            {"role": "user", "content": "Hello"}
        ]
    }
)

print(res.text)