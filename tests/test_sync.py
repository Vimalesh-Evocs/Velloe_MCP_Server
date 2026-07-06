from app.scraper.parser import website_parser

from app.scraper.cleaner import website_cleaner

from app.sync.database_sync import database_sync


page = website_parser.parse(

    "https://velloe.tech/services"

)

page = website_cleaner.clean(page)

result = database_sync.sync_page(page)

print(result)