from app.scraper.parser import website_parser

from app.scraper.cleaner import website_cleaner

from app.rag.chunker import chunk_generator

from app.rag.embedder import embedding_generator

from app.rag.vector_store import vector_store


page = website_parser.parse(

    "https://velloe.tech/services"

)

page = website_cleaner.clean(page)

chunks = chunk_generator.create_chunks(page)

embedded = embedding_generator.embed_chunks(chunks)

vector_store.upload(embedded)