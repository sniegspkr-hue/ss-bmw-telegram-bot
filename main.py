import requests
from bs4 import BeautifulSoup
import time
import os
from telegram import Bot

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

bot = Bot(token=BOT_TOKEN)

SS_URL = "https://www.ss.lv/lv/transport/cars/bmw/sell/"

seen_ids = set()

def get_ads():
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(SS_URL, headers=headers, timeout=15)
    soup = BeautifulSoup(r.text, "html.parser")

    ads = []
    rows = soup.select("tr[id^='tr_']")

    for row in rows:
        link = row.find("a")
        if not link:
            continue

        ad_id = row["id"]
        title = link.text.strip()
        url = "https://www.ss.lv" + link["href"]

        price_cell = row.select_one("td.msga2-o.pp6")
        price = price_cell.text.strip() if price_cell else "?"

        text = row.text.lower()

        if "dīzel" not in text:
            continue
        if "autom" not in text:
            continue

        ads.append({
            "id": ad_id,
            "title": title,
            "price": price,
            "url": url
        })

    return ads


def send_message(ad):
    message = (
        f"🚗 *JAUNS BMW SS.LV*\n\n"
        f"{ad['title']}\n"
        f"Cena: {ad['price']}\n\n"
        f"🔗 {ad['url']}"
    )
    bot.send_message(chat_id=CHAT_ID, text=message, parse_mode="Markdown")


def main():
    while True:
        try:
            ads = get_ads()
            for ad in ads:
                if ad["id"] not in seen_ids:
                    seen_ids.add(ad["id"])
                    send_message(ad)
            time.sleep(300)  # 5 min
        except Exception as e:
            print("Error:", e)
            time.sleep(60)


if __name__ == "__main__":
    main()