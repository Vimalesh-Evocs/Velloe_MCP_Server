from app.scraper.parser import website_parser

from app.scraper.cleaner import website_cleaner

from app.rag.chunker import chunk_generator


page = website_parser.parse(

    "https://velloe.tech/services"

)

page = website_cleaner.clean(page)

chunks = chunk_generator.create_chunks(page)

print()

print("Chunks:", len(chunks))

for c in chunks:

    print("="*70)

    print(c["chunk_id"])

    print(c["text"][:400])