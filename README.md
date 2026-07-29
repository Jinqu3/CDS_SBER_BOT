# Собрать и запустить в фоне
docker compose up --build -d

# Посмотреть логи
docker compose logs -f app

# Остановить
docker compose down

# Пересобрать (после изменения зависимостей)
docker compose up --build -d

# Зайти внутрь контейнера (для отладки)
docker exec -it cds_sber_bot_app bash

# Посмотреть использование ресурсов
docker stats cds_sber_bot_app

# Полная очистка (образы + кэш)
docker compose down --rmi all --volumes
docker system prune -f