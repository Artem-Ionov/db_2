# Стандартный образ python
FROM python:3.11

# Задание рабочей директории в контейнере (можно выбрать любое имя)
WORKDIR /app

# Копируем и устанавливаем зависимости (их вперёд для кэширования слоёв)
COPY requirements.txt .
RUN pip install -r requirements.txt

# Копируем весь проект
COPY . .

# Запускаем главный файл
CMD ["python", "main.py"]

