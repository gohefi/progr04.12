import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from library.models import AvailableTable, Book, BookCopy, BookSelection


def main():
    print("Книг в общем каталоге:", Book.objects.count())

    # Задание 1. Напишите четыре ORM-запроса по своему варианту.
    # Добавьте в личную подборку книги из пятого пункта.

    # Задание 3. Сохраните пять полученных результатов в results.sqlite3.


if __name__ == "__main__":
    main()
