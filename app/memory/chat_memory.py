class ChatMemory:

    def __init__(self):
        self.history = []

    def add(self, role: str, content: str):
        self.history.append({
            "role": role,
            "content": content
        })

    def get(self):
        return self.history[-10:]  # last 10 messages

    def clear(self):
        self.history = []


chat_memory = ChatMemory()