import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta

URL = "https://bonjourlafuite.eu.org/"
WEBHOOK_URL = "https://discord.com/api/webhooks/1472293720702451877/oxt0FZtWxHCAleoPCrSM0Lu3CWaARBMyeNcCkiKt5riBG-rzTYtWAVHa_LR3UfoRgeyT"

response = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"})
response.encoding = "utf-8"
soup = BeautifulSoup(response.content, "html.parser")

today = (datetime.now() - timedelta(days=1)).date()

entries = soup.find_all("div", class_="timeline-entry")


for entry in entries:
    time_tag = entry.find("time")
    if not time_tag:
        continue

    datetime_attr = time_tag.get("datetime")
    if not datetime_attr:
        continue

    entry_date = datetime.strptime(datetime_attr[:15], "%a %b %d %Y").date()

    if entry_date == today:

        title = entry.find("h2").get_text(strip=True)
        category = entry.get("data-category", "")
        title_clean = title.replace("🟢", "").replace("🟠", "").replace("🔴", "").strip()

        exposed_data = []
        for li in entry.find_all("li"):
            if li.find("a"):
                continue
            exposed_data.append(f"• {li.text.strip()}")

        sources = []
        images = []

        for link in entry.find_all("a", string="Source"):
            href = link.get("href")

            if not href.startswith("http"):
                href = URL + href

            sources.append(href)

            if href.endswith((".png", ".jpg", ".jpeg", ".webp")):
                images.append(href)

        color = 0xE74C3C if "sensitive" in category else 0x3498DB

        embeds = []

        main_embed = {
            "title": f"🚨 {title_clean}",
            "description": "Nouvelle fuite détectée",
            "color": color,
            "fields": [
                {
                    "name": "📅 Date",
                    "value": str(entry_date),
                    "inline": True
                },
                {
                    "name": "🗂 Type",
                    "value": category,
                    "inline": True
                },
                {
                    "name": "📄 Données exposées",
                    "value": "\n".join(exposed_data) if exposed_data else "Non précisé",
                    "inline": False
                },
                {
                    "name": "🔗 Sources",
                    "value": "\n".join(sources) if sources else "Aucune",
                    "inline": False
                }
            ],
            "footer": {
                "text": "bonjourlafuite.eu.org"
            },
            "timestamp": datetime.utcnow().isoformat()
        }

        embeds.append(main_embed)

        # Un embed par image
        for img in images:
            embeds.append({
                "image": {
                    "url": img
                },
                "color": color
            })

        payload = {
            "embeds": embeds
        }

        r = requests.post(WEBHOOK_URL, json=payload)

        if r.status_code in [200, 204]:
            print(f"[OK] Envoyé : {title_clean}")
        else:
            print(f"[ERREUR] {r.status_code} pour {title_clean}")

print("Terminé.")