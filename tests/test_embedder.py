from app.scraper.parser import website_parser

from app.scraper.cleaner import website_cleaner

from app.rag.chunker import chunk_generator

from app.rag.embedder import embedding_generator


page = website_parser.parse(

    "https://velloe.tech/services"

)

page = website_cleaner.clean(page)

chunks = chunk_generator.create_chunks(page)

vectors = embedding_generator.embed_chunks(chunks)

print()

print("="*70)

print("Chunks :", len(vectors))

print()

print("Vector Length :")

print(len(vectors[0]["vector"]))

print()

print(vectors[0]["vector"][:15])