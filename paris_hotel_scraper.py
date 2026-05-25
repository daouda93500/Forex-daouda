import requests
from bs4 import BeautifulSoup
import pandas as pd
from rich.console import Console
from rich.table import Table
import random
import time

console = Console()

HOTELS = [
    "Ritz Paris",
    "Shangri-La Paris",
    "Maison Souquet",
    "Hyatt Regency Paris Etoile",
    "Hotel Madame Reve",
    "Le Roch Hotel & Spa",
    "Prince de Galles Paris",
    "SO Paris Hotel",
    "Kimpton St Honore Paris"
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0 Safari/537.36"
    )
}

def search_google_hotels(hotel):
    query = hotel.replace(" ", "+") + "+Paris+hotel+price"

    url = f"https://www.google.com/search?q={query}"

    try:
        r = requests.get(url, headers=HEADERS, timeout=15)

        soup = BeautifulSoup(r.text, "html.parser")

        text = soup.get_text()

        prices = []

        for word in text.split():
            clean = word.replace("€", "").replace(",", "")

            if clean.isdigit():
                value = int(clean)

                if 80 <= value <= 5000:
                    prices.append(value)

        if prices:
            current_price = min(prices)

            estimated_market = int(sum(prices[:5]) / min(len(prices), 5))

            score = round(
                ((estimated_market - current_price) / estimated_market) * 100,
                2
            )

            return {
                "hotel": hotel,
                "current_price": current_price,
                "market_price": estimated_market,
                "discount": score
            }

    except Exception as e:
        print(f"Erreur {hotel}: {e}")

    return None

results = []

console.print("\n[bold cyan]SCAN DES HOTELS DE LUXE PARIS...[/bold cyan]\n")

for hotel in HOTELS:
    console.print(f"Analyse : {hotel}")

    data = search_google_hotels(hotel)

    if data:
        results.append(data)

    time.sleep(random.uniform(1.5, 3.5))

df = pd.DataFrame(results)

if not df.empty:

    df = df.sort_values(by="discount", ascending=False)

    table = Table(title="TOP DEALS LUXE PARIS")

    table.add_column("Hotel")
    table.add_column("Prix")
    table.add_column("Marché")
    table.add_column("Réduction")

    for _, row in df.iterrows():
        table.add_row(
            row["hotel"],
            f"{row['current_price']}€",
            f"{row['market_price']}€",
            f"{row['discount']}%"
        )

    console.print(table)

    best = df.iloc[0]

    console.print(
        f"\n🔥 MEILLEUR DEAL : "
        f"{best['hotel']} à {best['current_price']}€ "
        f"({best['discount']}% sous le marché)"
    )

else:
    console.print("[red]Aucun résultat trouvé[/red]")
