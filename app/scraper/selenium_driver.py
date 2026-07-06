# app/scraper/selenium_driver.py

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

from app.scraper.config import (
    HEADLESS,
    USER_AGENT
)


class SeleniumDriver:

    def __init__(self):

        options = Options()

        if HEADLESS:
            options.add_argument("--headless=new")

        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

        options.add_argument(
            f"user-agent={USER_AGENT}"
        )

        options.add_argument("--window-size=1920,1080")

        self.driver = webdriver.Chrome(
            service=Service(
                ChromeDriverManager().install()
            ),
            options=options
        )

    def get_driver(self):
        return self.driver

    def close(self):
        self.driver.quit()


selenium_driver = SeleniumDriver()