import pandas as pd
from database import Database


class DataLoader:
    """Извлечение данных из CSV и БД"""

    def load_csv(self, path: str) -> pd.DataFrame:
        return pd.read_csv(path)

    def load_from_db(self) -> pd.DataFrame:
        db = Database()
        return db.fetch_dataframe("price_data")
