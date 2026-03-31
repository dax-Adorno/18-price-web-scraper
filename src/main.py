import csv
import requests
from bs4 import BeautifulSoup
from pathlib import Path


URL = "https://books.toscrape.com/"
DATA_DIR = Path("data")
CSV_FILE = DATA_DIR / "products.csv"

MONEDA_DESTINO = "ARS"
TASA_GBP_A_DESTINO = 1350.00


def obtener_html(url: str) -> str | None:
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print("Error al obtener la página.")
        print(f"Detalle técnico: {e}")
        return None


def convertir_precio(precio_texto: str) -> tuple[float, float]:
    precio_limpio = "".join(
        caracter for caracter in precio_texto if caracter.isdigit() or caracter == "."
    )
    precio_gbp = float(precio_limpio)
    precio_convertido = precio_gbp * TASA_GBP_A_DESTINO
    return precio_gbp, precio_convertido
    precio_limpio = (
        precio_texto
        .replace("Â£", "")
        .replace("£", "")
        .strip()
    )
    precio_gbp = float(precio_limpio)
    precio_convertido = precio_gbp * TASA_GBP_A_DESTINO
    return precio_gbp, precio_convertido
    precio_limpio = precio_texto.replace("£", "").strip()
    precio_gbp = float(precio_limpio)
    precio_convertido = precio_gbp * TASA_GBP_A_DESTINO
    return precio_gbp, precio_convertido


def parsear_productos(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    productos = []

    articulos = soup.select("article.product_pod")

    for articulo in articulos:
        titulo_tag = articulo.select_one("h3 a")
        precio_tag = articulo.select_one("p.price_color")

        if not titulo_tag or not precio_tag:
            continue

        titulo = titulo_tag.get("title", "").strip()
        precio_original = precio_tag.get_text(strip=True)

        precio_gbp, precio_convertido = convertir_precio(precio_original)

        productos.append({
            "title": titulo,
            "price_gbp": f"£{precio_gbp:.2f}",
            "price_converted": f"{MONEDA_DESTINO} {precio_convertido:.2f}"
        })

    return productos


def mostrar_productos(productos: list[dict]) -> None:
    print("\n--- PRODUCTOS ENCONTRADOS ---")
    for i, producto in enumerate(productos, start=1):
        print(
            f"{i}. {producto['title']} - "
            f"{producto['price_gbp']} -> {producto['price_converted']}"
        )


def guardar_csv(productos: list[dict]) -> None:
    DATA_DIR.mkdir(exist_ok=True)

    with CSV_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["title", "price_gbp", "price_converted"])
        writer.writeheader()
        writer.writerows(productos)

    print(f"\nArchivo CSV generado en: {CSV_FILE}")


def main() -> None:
    print("=" * 45)
    print("          PRICE WEB SCRAPER")
    print("=" * 45)
    print(f"Fuente: {URL}")
    print(f"Conversión: GBP -> {MONEDA_DESTINO}")

    html = obtener_html(URL)
    if not html:
        print("Portfolio: https://dax-adorno.github.io/")
        return

    productos = parsear_productos(html)

    if not productos:
        print("No se encontraron productos.")
        print("Portfolio: https://dax-adorno.github.io/")
        return

    mostrar_productos(productos)
    guardar_csv(productos)

    print("\nScraping completado con éxito.")
    print("Portfolio: https://dax-adorno.github.io/")


if __name__ == "__main__":
    main()