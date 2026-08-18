from playwright.sync_api import sync_playwright


class TelegramScraper:

    def search(self, keyword):

        results = []

        with sync_playwright() as p:

            browser = p.chromium.launch(
                headless=True
            )

            page = browser.new_page()

            page.goto(
                f"https://teleteg.com/search?q={keyword}",
                wait_until="networkidle"
            )

            cards = page.locator("a").all()

            for card in cards:

                try:

                    href = card.get_attribute("href")

                    text = card.inner_text().strip()

                    if href and "/channel/" in href:

                        results.append({
                            "title": text,
                            "link": "https://teleteg.com" + href
                        })

                except:
                    pass

            browser.close()

        return results


scraper = TelegramScraper()
