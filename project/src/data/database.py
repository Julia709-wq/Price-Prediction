import os
import pandas as pd
from dotenv import load_dotenv
import psycopg2
import psycopg2.extras


load_dotenv()

class Database:
    """Класс для работы с БД"""

    def __init__(self):
        self.conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        )
        self.conn.autocommit = True
        self.create_tables()

    def create_tables(self):
        """Создание таблиц c входными данными и метриками"""

        with self.conn.cursor() as cursor:
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS price_data (
                id SERIAL PRIMARY KEY,
                price FLOAT,
                count INT,
                add_cost FLOAT,
                company TEXT,
                product TEXT
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS models (
                id SERIAL PRIMARY KEY,
                name TEXT,
                mse FLOAT,
                rmse FLOAT,
                mae FLOAT,
                r2 FLOAT,
                created_at TIMESTAMP DEFAULT NOW()
            );
            """)


    def insert_dataframe(self, df: pd.DataFrame, table_name: str):
        """Вставка DataFrame в таблицу"""

        if df.empty:
            return

        columns = list(df.columns)
        columns_str = ", ".join(columns)
        values_template = ", ".join([f"%({col})s" for col in columns])

        query = f"INSERT INTO {table_name} ({columns_str}) VALUES ({values_template})"

        data = df.to_dict("records")

        with self.conn.cursor() as cursor:
            psycopg2.extras.execute_batch(cursor, query, data, page_size=1000)


    def fetch_dataframe(self, table_name: str) -> pd.DataFrame:
        """Загрузка таблицы в DataFrame"""

        with self.conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()

        if not rows:
            return pd.DataFrame()

        return pd.DataFrame(rows, columns=rows[0].keys())


    def save_model_info(self, name: str, metrics: dict):
        """Сохранение метрик моделей в БД"""

        with self.conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO models(name, mse, rmse, mae, r2)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    name,
                    metrics["mse"],
                    metrics["rmse"],
                    metrics["mae"],
                    metrics["r2"]
                )
            )


    def close(self):
        self.conn.close()
