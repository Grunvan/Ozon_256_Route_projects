import os

import psycopg2


def insert_order():
    connection = psycopg2.connect(
        dbname="workshop",
        user="postgres",
        password=os.getenv("POSTGRES_PASSWORD", "1234567"),
        host=os.getenv("POSTGRES_HOST", "localhost")
    )
    cursor = connection.cursor()

    # Ваш код для вставки заказа в базу данных


if __name__ == "__main__":
    insert_order()
