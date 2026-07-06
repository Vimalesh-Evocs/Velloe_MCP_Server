from app.scraper.parser import website_parser
from app.scraper.cleaner import website_cleaner

page = website_parser.parse(

    "https://velloe.tech/services"

)

clean = website_cleaner.clean(page)

print()

print("="*80)

print("TITLE")

print(clean["title"])

print()

print("="*80)

print("URL")

print(clean["url"])

print()

print("="*80)

print("HASH")

print(clean["hash"])

print()

print("="*80)

print("CONTENT")

print(clean["content"][:3000])

print()

print("="*80)

print("MARKDOWN")

print(clean["markdown"][:2000])