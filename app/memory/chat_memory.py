class ChatMemory:

    def __init__(self):
        self.history = []
        self.preferences = {}
        self.entities = []

    def add(self, role: str, content: str):
        self.history.append({
            "role": role,
            "content": content
        })

    def add_preference(self, key: str, value: str):
        self.preferences[key] = value

    def get_preference(self, key: str, default=None):
        return self.preferences.get(key, default)

    def add_entity(self, entity_type: str, entity_name: str):
        self.entities.append({"type": entity_type, "name": entity_name})

    def get_frequent_entities(self, limit: int = 5):
        seen = set()
        ordered = []
        for item in self.entities:
            name = item.get("name")
            if not name or name in seen:
                continue
            seen.add(name)
            ordered.append(name)
            if len(ordered) >= limit:
                break
        return ordered

    def get(self):
        return self.history[-10:]  # last 10 messages

    def clear(self):
        self.history = []
        self.preferences = {}
        self.entities = []


chat_memory = ChatMemory()