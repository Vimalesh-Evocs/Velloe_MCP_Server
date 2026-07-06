from app.scraper.parser import website_parser

page = website_parser.parse(
    "https://velloe.tech/services"
)

print()

print("="*80)

print("TITLE")

print(page["title"])

print()

print("="*80)

print("META")

print(page["meta_description"])

print()

print("="*80)

print("HEADINGS")

for h in page["headings"]:

    print(h)

print()

print("="*80)

print("PARAGRAPHS")

for p in page["paragraphs"][:5]:

    print(p)

print()

print("="*80)

print("TABLES")

print(page["tables"])

print()

print("="*80)

print("TEXT")

print(page["text"][:1000])