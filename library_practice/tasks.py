"""Выполнение четырёх заданий варианта и сохранение результатов в SQLite."""
import json
import os
import sqlite3

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.db.models import F
from django.db.models.functions import Coalesce

from library.models import Book, BookCopy


def main():
    # Код варианта 24343: Толстой, пять книг от Я до А, рассказы,
    # книги без доступных экземпляров, рекомендованные книги.
    result_1 = list(
        Book.objects.filter(author="Толстой")
        .order_by("id")
        .values("id", "title")
    )
    result_2 = list(
        Book.objects.order_by(F("title").desc(), "id")
        .values("id", "title", "author", "genre", "publication_year")[:5]
    )
    result_3 = list(
        Book.objects.filter(genre="рассказ")
        .annotate(available_copies=Coalesce("bookcopy__available_copies", 0))
        .order_by("id")
        .values("id", "title", "available_copies")
    )
    result_4 = BookCopy.objects.filter(available_copies=0).count()
    # Пункт 5: три выбранные книги из каталога (их ID также указаны в task5.txt).
    result_5 = [1, 2, 3]
    results = [result_1, result_2, result_3, result_4, result_5]

    db_path = os.path.join(os.path.dirname(__file__), "results.sqlite3")
    with sqlite3.connect(db_path) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS results "
            "(task_no INTEGER PRIMARY KEY, result_json TEXT NOT NULL)"
        )
        connection.executemany(
            "INSERT INTO results(task_no, result_json) VALUES (?, ?) "
            "ON CONFLICT(task_no) DO UPDATE SET result_json=excluded.result_json",
            [(number, json.dumps(value, ensure_ascii=False)) for number, value in enumerate(results, 1)],
        )

    # Проверяем данные повторным чтением из созданной локальной базы.
    with sqlite3.connect(db_path) as connection:
        for number, result_json in connection.execute(
            "SELECT task_no, result_json FROM results ORDER BY task_no"
        ):
            print(f"Задание {number}:", json.loads(result_json))


if __name__ == "__main__":
    main()
