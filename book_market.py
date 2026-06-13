"""
Rebeca Llontop
IS 303 - A07

Book Market Analysis Pipeline 

Input: https://books.toscrape.com/ (multiple pages)
data scraped- title, price, book rating (star rating)

Processes:
fetch_page()fetch data using requests and BeautifulSoup. 
scrape_book()loops through multiple pages, extracts book data.  
store_books()saves book data in SQLite using peewe
analyze_books()queries database, loads into DataFrame, groupby analysis
visualize_books() creates bar chart, saves as png 

Outputs:
- SQLite database file books.db
- Count of all books scraped
- Average price by rating 
- Most and least expensive books
- Bar chart saved as books_analysis.png

"""
import requests
from bs4 import BeautifulSoup
import time 
import pandas as pd
import matplotlib.pyplot as plt
from peewee import *

db = SqliteDatabase("books.db")

class Book(Model):
    title = CharField()
    price = CharField()
    rating = CharField()

    class Meta:
        database = db
    

# Fetch data from the website
def fetch_page(url):
    """Fetch a URL, return BeautifulSoup """
    response = requests.get(url, timeout=10)
    if response.status_code == 200: 
        return BeautifulSoup(response.text, "html.parser")
    return None 

#Extract book data from multiple pages
def scrape_books():
    """Scrape book data from multiple pages, return list of dicts""" 
    books =[]

    for i in range(1,51): 
        url = f"https://books.toscrape.com/catalogue/page-{i}.html"
        page = fetch_page(url)

        if page is None: 
            continue 

        time.sleep(1)
        
        books_description = page.find_all("article", class_="product_pod")

        for book in books_description: 
            title = book.h3.a["title"]
            price = book.find("p", class_="price_color").text.replace("£", "")
            rating = book.p["class"][1]
            
            books.append({
            "title" : title, "price": price, "rating": rating 
            })
            
    return books

# Store book data in SQLite database
def store_books(books): 
    """Store book data in SQLite database"""
    for book in books: 
        Book.get_or_create(
            title=book["title"], 
            defaults={'price': book["price"], 'rating': book["rating"]}
            )

# Analyze book data using pandas
def analyze_books():
    """Queries database, loads into DataFrame, groupby analysis"""
    query = Book.select()
    df = pd.DataFrame(list(query.dicts()))
    df["price"] = (df["price"].str.replace("£", "", regex=False)
    .str.replace("Â", "", regex=False).astype(float))
    avg_price_by_rating = df.groupby("rating")["price"].mean().sort_values(ascending=False)
    most_expensive = df.loc[df["price"].idxmax()]
    least_expensive = df.loc[df["price"].idxmin()]
    return avg_price_by_rating, most_expensive, least_expensive

# Create line chart of average price by rating
def visualize_books():
    """Creates bar chart of average price by rating, saves as png"""
    avg_price_by_rating, _, _ = analyze_books()
    avg_price_by_rating.plot(kind="line", color="skyblue", marker="o")
    plt.title("Average Price by Book Rating")
    plt.xlabel("Rating")
    plt.ylabel("Average Price (£)")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig("books_analysis.png")
    plt.show()

#---Main Flow---
def main():
    """Main function to run the book market analysis pipeline"""
    db.connect()
    db.create_tables([Book], safe=True)

    print("Starting Book Market Analysis Pipeline...")  

    books = scrape_books()
    store_books(books)

    print(f"Books scraped: {len(books)}")

    avg_price_by_rating, most_expensive, least_expensive = analyze_books()

    print("\nAverage Price by Rating:")
    print(avg_price_by_rating.to_string())
    print("\nMost Expensive Book:")
    print(f"Title: {most_expensive['title']}")
    print(f"Price: £{most_expensive['price']}")
    print(f"Rating: {most_expensive['rating']}")
    print("\nLeast Expensive Book:")
    print(f"Title: {least_expensive['title']}")
    print(f"Price: £{least_expensive['price']}")
    print(f"Rating: {least_expensive['rating']}")

    visualize_books()

    db.close()

if __name__ == "__main__":
    main()