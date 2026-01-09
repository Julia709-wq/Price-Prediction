import pandas as pd
from sklearn.preprocessing import OneHotEncoder


class DataPreprocessor:
    """Подготовка данных"""

    def preprocess(self, df: pd.DataFrame):
        """Очистка данных, кодирование категориальных признаков"""
        df = df.dropna().copy()

        y = df['price']
        X = df.drop(columns=['price', 'id'], errors='ignore')

        numeric_features = ['count', 'add_cost']
        categorical_features = ['company', 'product']

        X_num = X[numeric_features]
        X_cat = X[categorical_features]

        encoder = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
        X_cat_encoded = encoder.fit_transform(X_cat)

        X_cat_encoded_df = pd.DataFrame(
            X_cat_encoded,
            columns=encoder.get_feature_names_out(categorical_features),
            index=X.index
        )

        X_final = pd.concat([X_num, X_cat_encoded_df], axis=1)

        return X_final, y
