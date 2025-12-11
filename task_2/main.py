import requests
from bs4 import BeautifulSoup
from pymongo import MongoClient
from pymongo.server_api import ServerApi
import json

# --- НАЛАШТУВАННЯ БАЗИ ДАНИХ ---
client = MongoClient(
    "mongodb+srv://goitlearn:NWvbU56INp6a2ZvE@cluster0.s8u8jp9.mongodb.net/?appName=Cluster0",
    server_api=ServerApi('1')
)

db = client.authors_and_quotes
authors_collection = db.authors
quotes_collection = db.quotes


# --- ФУНКЦІЇ ПАРСИНГУ ---

def parse_author_details(url):
    # Збирає детальні дані про автора зі сторінки біографії.
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'lxml')

    # Знаходимо основний блок
    author_body = soup.find('div', class_='author-details')

    # Витягуємо текстові поля
    fullname = author_body.find('h3', attrs={'class': 'author-title'}).text.strip()
    born_date = author_body.select('p span.author-born-date')[0].text.strip()
    born_location = author_body.select('p span.author-born-location')[0].text.strip()
    description = author_body.select('div.author-description')[0].text.strip()

    return {
        'fullname': fullname,
        'born_date': born_date,
        'born_location': born_location,
        'description': description,
    }


def parse_quote_details(url):
    # Збирає список цитат (словників) з однієї сторінки.
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'lxml')
    quote_list = soup.find_all('div', class_='quote')

    all_quotes = []

    for quote in quote_list:
        tags_body = quote.find('div', class_='tags')
        # List comprehension для збору всіх тегів у список
        tags = [tag.text.strip() for tag in tags_body.find_all('a', class_='tag')]

        author = quote.select('span small.author')[0].text.strip()
        quote_text = quote.select('span.text')[0].text.strip()

        all_quotes.append({
            'tags': tags,
            'author': author,
            'quote': quote_text,
        })

    return all_quotes


# --- ГОЛОВНИЙ БЛОК ВИКОНАННЯ ---

if __name__ == '__main__':
    all_quotes = []
    all_author_urls = set()  # set використовуємо, щоб уникнути дублікатів посилань
    all_authors_details = []

    base_url = 'https://quotes.toscrape.com'
    current_url = base_url

    while True:

        # 1. Збираємо цитати з поточної сторінки
        quotes_on_page = parse_quote_details(current_url)
        all_quotes.extend(quotes_on_page)  # extend розпаковує список і додає елементи

        # 2. Шукаємо посилання на авторів на цій сторінці
        response = requests.get(current_url)
        soup = BeautifulSoup(response.text, 'lxml')

        for link in soup.find_all('a', href=True):
            if '/author/' in link['href']:
                all_author_urls.add(base_url + link['href'])

        # 3. Перевіряємо наявність кнопки "Next"
        next_btn = soup.find('li', class_='next')

        if next_btn:
            # Якщо кнопка є — формуємо нову URL і йдемо на наступне коло
            link_part = next_btn.find('a')['href']
            current_url = base_url + link_part
        else:
            # Якщо кнопки немає — це остання сторінка, виходимо
            print("Сторінки закінчились! Переходимо до збору авторів...")
            break


    """Цей цикл виконується один раз після збору всіх посилань та збирає всі дані з посилань що накопичилися 
    в списку посилань на сторінки авторів"""
    for author_url in all_author_urls:
        details = parse_author_details(author_url)
        all_authors_details.append(details)


    # --- Робота з цитатами ---
    with open("quotes.json", "w", encoding="utf-8") as f:
        json.dump(all_quotes, f, indent=4)

    with open("quotes.json", "r", encoding="utf-8") as f:
        quotes = json.load(f)

    quotes_collection.insert_many(quotes)
    print("Цитати успішно завантажені в MongoDB!")

    # --- Робота з авторами ---
    with open("authors.json", "w", encoding="utf-8") as f:
        json.dump(all_authors_details, f, indent=4)

    with open("authors.json", "r", encoding="utf-8") as f:
        authors = json.load(f)


    authors_collection.insert_many(authors)
    print("Автори успішно завантажені в MongoDB!")