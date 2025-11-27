import logging
from datetime import datetime, timedelta

import pandas as pd
import requests

logger = logging.getLogger(__name__)


def get_urls_for_bulletins(days_back: int) -> tuple[list[str], list[str]]:
    """Получение списка URL бюллетеней и дат торгов за заданное количество дней"""

    base_url = "https://spimex.com/files/trades/result/upload/reports/oil_xls/oil_xls_"
    urls = []
    dates = []
    for i in range(days_back):
        date = datetime.now() - timedelta(days=i)
        date_str = date.strftime("%Y%m%d")
        end_url = f"{date_str}162000.xls"
        url = base_url + end_url
        response = requests.head(url)  # Используем head, чтобы сократить время ожидания
        if response.status_code == 200:
            urls.append(url)
            dates.append(date_str)
    logger.info(f"Получено {len(urls)} URL за {days_back} дней")
    return urls, dates


def download_bulletin(url: str, file_path: str):
    """Скачиваем бюллетень и сохраняем в файл"""

    try:
        response = requests.get(url)
        response.raise_for_status()  # Проверка на ошибки HTTP (ошибка, если != 2..)
        with open(file_path, "wb") as file:
            file.write(response.content)
        logger.info(f"Бюллетень скачана и сохранена в файл {file_path}")
    except Exception as e:
        logger.error(f"Ошибка при загрузке файла: {e}")


def parse_exel(file_path: str) -> pd.DataFrame:
    """Парсим данные из таблицы Единица измерения: Метрическая тонна»,
    где по столбцу «Количество Договоров, шт.» значения больше 0"""

    try:
        data_init = pd.read_excel(file_path)

        # Ищем номер строки с заголовком нужной таблицы
        start_index = None
        table_header = "Единица измерения: Метрическая тонна"
        for index, row in data_init.iterrows():  # Пробегаем по dataframe
            if table_header in str(row.values):
                start_index = index

        # Отсекаем ненужную таблицу в начеле
        data = data_init.iloc[start_index + 2 :]
        data.columns = data_init.iloc[start_index + 1]

        # Преобразуем данные в числа, фильтруем и устраняем некорректные значения
        column_name = "Количество\nДоговоров,\nшт."
        data = data[pd.to_numeric(data[column_name], errors="coerce") > 0]

        # Устраняем значения Null в указанных столбцах
        data = data.dropna(
            subset=["Объем\nДоговоров\nв единицах\nизмерения", "Обьем\nДоговоров,\nруб."]
        )

        return data
    except Exception as e:
        logger.error(f"Ошибка парсинга {file_path}: {e}")
