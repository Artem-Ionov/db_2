import logging
import os

from config import setup_logging
# Выполняем настройку до импортирования функций, чтобы в них работало логирование
setup_logging()
from db import save_to_database
from utils import download_bulletin, get_urls_for_bulletins, parse_exel

logger = logging.getLogger(__name__)

logger.info("Начало выполнения программы")

# Получаем URL и даты торгов за определённое количество дней
urls, dates = get_urls_for_bulletins(5)  

os.makedirs("bulletin", exist_ok=True)  # Папка для сохранения бюллетеней
for url, date_trade in zip(urls, dates):
    file_path = f"bulletin\\bulletin_{date_trade}.xls"
    download_bulletin(url, file_path)
    data = parse_exel(file_path)
    save_to_database(data, date_trade)

logger.info("Конец выполнения программы")
