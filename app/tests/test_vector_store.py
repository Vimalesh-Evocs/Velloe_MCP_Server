from app.scraper.parser import website_parser
from app.scraper.cleaner import website_cleaner
from app.rag.chunker import chunk_generator
from app.rag.embedder import embedding_generator
from app.rag.vector_store import vector_store


print("\nDownloading page...")

page = website_parser.parse(
    "https://velloe.tech/services"
)

page = website_cleaner.clean(page)

print("Creating chunks...")

chunks = chunk_generator.create_chunks(page)

print(f"Chunks : {len(chunks)}")

print("Generating embeddings...")

embedded = embedding_generator.embed_chunks(chunks)

print("Uploading to Qdrant...")

vector_store.upload(embedded)

print()

print("=" * 60)

print("Total vectors :", vector_store.count())