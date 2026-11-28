from bs4 import BeautifulSoup
import requests


def get_gbp_rate_bs4():
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            " (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    }

    urls = [
        "https://cbr.ru",
        "https://cbr-xml-daily.ru",
    ]

    for url in urls:
        try:
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code != 200:
                print(
                    f"[Инфо] {url} вернул статус {response.status_code}"
                    " (возможно, блок по IP)"
                )
                continue

            soup = BeautifulSoup(response.content, "html.parser")

            for valute in soup.find_all("valute"):
                char_code = valute.find("charcode")
                if char_code and char_code.get_text(strip=True) == "GBP":
                    value_tag = valute.find("value")
                    nominal_tag = valute.find("nominal")

                    value = float(
                        value_tag.get_text(strip=True).replace(",", ".")
                    )
                    nominal = (
                        float(nominal_tag.get_text(strip=True))
                        if nominal_tag
                        else 1.0
                    )

                    return round(value / nominal, 4), False
        except Exception as e:
            print(f"[Инфо] Ошибка подключения к {url}: {e}")

    # Резервный курс, если сеть заблокирована учебным прокси или антиботом
    fallback_rate = 125.0
    return fallback_rate, True


# База книг (цены в фунтах)
books = [
    {"title": "Гарри Поттер и философский камень", "price_gbp": 8.99},
    {"title": "1984", "price_gbp": 6.50},
    {"title": "Властелин колец", "price_gbp": 15.00},
    {"title": "Автостопом по галактике", "price_gbp": 7.20},
]


def recommend_books(budget_rub):
    rate, is_fallback = get_gbp_rate_bs4()

    if is_fallback:
        print(
            f"Серверы ЦБ недоступны из вашей сети. Используем резервный курс:"
            f" {rate} руб.\n"
        )
    else:
        print(f"Актуальный курс фунта по ЦБ РФ: {rate} руб.\n")

    available_books = []
    for book in books:
        price_rub = round(book["price_gbp"] * rate, 2)
        if price_rub <= budget_rub:
            available_books.append((book["title"], price_rub))

    if available_books:
        print(f"На ваш бюджет ({budget_rub} руб.) подходят:")
        for title, price in available_books:
            print(f"— «{title}» ({price} руб.)")
    else:
        print("К сожалению, на эту сумму книг нет.")


if __name__ == "__main__":
    user_budget = float(input("Введите ваш бюджет в рублях: "))
    recommend_books(user_budget)
