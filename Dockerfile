FROM python:3.12-slim-bookworm

WORKDIR /app

# Установка необходимых системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Установка Poetry
ENV POETRY_VERSION=1.8.2
RUN pip install --no-cache-dir poetry==${POETRY_VERSION}

# Копируем файлы зависимостей
COPY crs/pyproject.toml poetry.lock ./

# Устанавливаем зависимости через Poetry
RUN poetry config virtualenvs.create false && \
    poetry install --no-interaction --no-ansi --only main

# Копируем исходный код
COPY crs .

# Указываем переменные окружения
# ENV BOT_TOKEN=your_token_here

# Команда запуска (замените main.py на ваш основной файл)
CMD ["python", "main.py"]