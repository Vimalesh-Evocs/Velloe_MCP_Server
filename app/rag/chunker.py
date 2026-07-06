class ChunkGenerator:
    def __init__(self, chunk_size=500, chunk_overlap=100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_text(self, text):
        words = text.split()
        chunks = []
        start = 0

        while start < len(words):
            current = []
            size = 0
            index = start

            while index < len(words) and size + len(words[index]) + 1 <= self.chunk_size:
                current.append(words[index])
                size += len(words[index]) + 1
                index += 1

            if not current:
                current = [words[start]]
                index = start + 1

            chunks.append(" ".join(current))
            overlap_words = max(1, self.chunk_overlap // 8)
            start = max(index - overlap_words, start + 1)

        return chunks

    def create_chunks(self, page):
        texts = self.split_text(page["content"])
        chunks = []

        for index, text in enumerate(texts):
            chunks.append({
                "chunk_id": f"{page['hash']}_{index}",
                "chunk_index": index,
                "title": page["title"],
                "url": page["url"],
                "text": text,
                "hash": page["hash"],
            })

        return chunks


chunk_generator = ChunkGenerator()
