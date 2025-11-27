import logging
from datetime import datetime

import pandas as pd
from sqlalchemy import Column, DateTime, Float, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy_utils import create_database, database_exists

from config import DB_HOST, DB_NAME, DB_PASS, DB_PORT, DB_USER


logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Базовый класс для всех моделей, в который можно занести общий функционал"""
    pass


class SpimexTradingResults(Base):
        """Класс-модель для взаимодействия с БД"""

        __tablename__ = "spimex_trading_results"

        id = Column(Integer, primary_key=True)
        exchange_product_id = Column(String(20))
        exchange_product_name = Column(String(200))
        oil_id = Column(String(10))
        delivery_basis_id = Column(String(10))
        delivery_basis_name = Column(String(100))
        delivery_type_id = Column(String(5))
        volume = Column(Integer)
        total = Column(Float)
        count = Column(Integer)
        date = Column(String(10))
        created_on = Column(DateTime, default=datetime.now)
        # onupdate обновляет автоматически при любом изменении
        updated_on = Column(DateTime, default=datetime.now, onupdate=datetime.now)


def save_to_database(data: pd.DataFrame, date_trade: str):

    database_url = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(database_url)  # Создаём подключение к БД

    if not database_exists(engine.url):  # Создаём БД, если ещё не существует
        create_database(engine.url)

    # Создаём таблицу для одной бюллетени
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)

    # Создаём сессию через менеджер контекста для автоматического закрытия
    with Session() as session:
        for _, row in data.iterrows():
            record = SpimexTradingResults(
                exchange_product_id=row["Код\nИнструмента"],
                exchange_product_name=str(row["Наименование\nИнструмента"]),
                oil_id=str(row["Код\nИнструмента"])[:4],
                delivery_basis_id=str(row["Код\nИнструмента"])[4:7],
                delivery_basis_name=str(row["Базис\nпоставки"]),
                delivery_type_id=str(row["Код\nИнструмента"])[-1],
                volume=int(row["Объем\nДоговоров\nв единицах\nизмерения"]),
                total=float(row["Обьем\nДоговоров,\nруб."]),
                count=int(row["Количество\nДоговоров,\nшт."]),
                date=date_trade,
            )
            session.add(record)  # Добавляем в БД
        session.commit()  # Сохраняем изменения
        logger.info(f"Бюллетень за {date_trade} сохранена в БД")