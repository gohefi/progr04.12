Вот **полный боевой конспект-инструкция**, который можно распечатать и взять на экзамен. Он написан как пошаговый алгоритм: просто идёшь с Шага 0 до конца и подставляешь названия из своего варианта.

---

# ШПАРГАЛКА НА ЭКЗАМЕН: DRF API (универсальный шаблон)

---

## ШАГ 0. Карта замен (заполни за 2 минуты на черновике)

Открой **текст задания** и файл **`models.py`** в выданном проекте. Выпиши свои названия напротив шаблонных:

| Роль в коде | Как в Yatube (пример) | Что в твоём варианте на экзамене |
| :--- | :--- | :--- |
| **Папка с `manage.py`** | `yatube_api` | `________________` |
| **Главный пакет проекта** (где `settings.py` и главный `urls.py`) | `yatube_api` | `________________` |
| **Готовое приложение с моделями** | `posts` | `________________` |
| **Модель-справочник** (только чтение) | `Group` | `________________` |
| **Основная модель** (полный CRUD) | `Post` | `________________` |
| **Вложенная модель** (полный CRUD внутри основной) | `Comment` | `________________` |
| **Имя поля «автор»** в моделях | `author` | `________________` *(может быть `owner`, `user`, `creator`)* |
| **Имя поля связи с родителем** во вложенной модели | `post` | `________________` *(ForeignKey на основную модель)* |
| **`related_name`** у этой связи в `models.py` | `comments` | `________________` *(если нет — пиши `<модель>_set`)* |
| **URL-сегменты** (множественное число) | `groups`, `posts`, `comments` | `________`, `________`, `________` |
| **Имя параметра ID родителя в URL** | `post_id` | `________________` *(смотри в тексте ТЗ!)* |
| **Версия API и путь токена** | `v1/`, `api-token-auth/` | `________`, `________________` |

> **Как сразу отличить модели в ТЗ:**
> - У **Справочника** (`Group`) только **GET** (список и один объект).
> - У **Основной** (`Post`) **GET, POST, PUT, PATCH, DELETE**, у неё есть `ForeignKey` на Справочник и на `User`.
> - У **Вложенной** (`Comment`) **двойной URL** вида `/<основная>/{id}/<вложенная>/`, у неё есть `ForeignKey` на Основную и на `User`.

---

## ШАГ 1. Запуск проекта и подготовка

Выполняй команды по очереди (выбери свою ОС):

**Linux / macOS:**
```bash
git clone <ссылка_на_репозиторий>
cd <папка_проекта>
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
git clone <ссылка_на_репозиторий>
cd <папка_проекта>
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

*(Если PowerShell ругается на права запуска скриптов — используй `venv\Scripts\activate.bat` в `cmd`.)*
### Вставка в ШАГ 1: Если проект нужно создавать с нуля (нет готового репозитория)

Если на экзамене дали только ТЗ без исходного кода, выполни эти шаги после активации `venv` и установки пакетов (`pip install django djangorestframework`):

**1. Создай проект и приложение с моделями:**
*(Используй названия из первых трёх строк таблицы в Шаге 0)*
```bash
django-admin startproject yatube_api
cd yatube_api
python manage.py startapp posts
```

**2. Зарегистрируй приложение с моделями в `<главный_пакет>/settings.py`:**
```python
INSTALLED_APPS = [
    # ... стандартные приложения Django ...
    'posts',  # <-- обязательно добавь до создания моделей!
]
```
**Мини-шпаргалка по типам полей из JSON в ТЗ:**
* Короткая строка (`"title": "..."`) → `models.CharField(max_length=200)`
* Длинный текст (`"text": "..."`) → `models.TextField()`
* Слаг (`"slug": "math-1"`) → `models.SlugField(unique=True)`
* Целое число (`"year": 2024`) → `models.IntegerField()`
* Дата/время (`"pub_date": "..."`) → `models.DateTimeField(auto_now_add=True)`

**3. Опиши модели в `<приложение_с_моделями>/models.py` по схеме из Шага 0:**
*(Строка `from django.db import models` в файле уже есть)*
```python
from django.db import models

class Group(models.Model):  # Модель-справочник
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()

    def __str__(self):
        return self.title

class Post(models.Model):  # Основная модель
    text = models.TextField()
    pub_date = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(
        'auth.User', on_delete=models.CASCADE, related_name='posts'
    )
    group = models.ForeignKey(
        Group, on_delete=models.SET_NULL,
        related_name='posts', blank=True, null=True
    )

    def __str__(self):
        return self.text[:15]

class Comment(models.Model):  # Вложенная модель
    author = models.ForeignKey(
        'auth.User', on_delete=models.CASCADE, related_name='comments'
    )
    post = models.ForeignKey(
        Post, on_delete=models.CASCADE, related_name='comments'
    )
    text = models.TextField()
    created = models.DateTimeField(auto_now_add=True, db_index=True)
```

> **На что смотреть в ТЗ при написании моделей с нуля:**
> - **Поля и типы:** Сверь точные названия полей (`text`, `title`, `pub_date`, `created` и т.д.) с примерами JSON-ответов из ТЗ.
> - **Обязательность полей:** Если поле в примере ответа может отсутствовать или быть `null` (как `group` у поста), обязательно добавь ему `blank=True, null=True`.
> - **`related_name`:** Сразу пропиши его у `ForeignKey` на родительскую модель (например, `related_name='comments'`), чтобы в **Шаге 6** использовать `self.get_post().comments.all()`.

**4. Создай и примени миграции для новых моделей:**
```bash
python manage.py makemigrations
python manage.py migrate
```
*(После этого переходи к созданию приложения `api`, регистрации моделей в `admin.py` в **Шаге 2** и подключению DRF в **Шаге 3**.)*


Теперь **обязательно перейди в папку, где лежит `manage.py`**, и создай приложение **`api`** (если его ещё нет):
```bash
cd <папка_с_manage.py>
python manage.py startapp api
```

---

## ШАГ 2. Проверь админку (`<приложение_с_моделями>/admin.py`)

**Частая ловушка!** В чек-листе есть обязательный пункт: **«Все модели представлены в админке»**. Открой `admin.py` в приложении с моделями (например, `posts/admin.py`). Если там пусто — зарегистрируй все модели:

```python
from django.contrib import admin
from .models import Group, Post, Comment  # замени на свои модели

admin.site.register(Group)
admin.site.register(Post)
admin.site.register(Comment)
```

---

## ШАГ 3. Настрой `settings.py`

Открой `<главный_пакет>/settings.py`.

1. В `INSTALLED_APPS` добавь в конец три строки (проверь, не добавлены ли они уже):
```python
INSTALLED_APPS = [
    # ... всё что уже было ...
    'rest_framework',
    'rest_framework.authtoken',
    'api',
]
```

2. В самый низ файла добавь словарь `REST_FRAMEWORK`:
```python
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ],
}
```
> **Внимательно перечитай ТЗ!**
> - Если написано *«API доступен **только аутентифицированным** пользователям»* → оставляй `'rest_framework.permissions.IsAuthenticated'`.
> - Если вдруг нейронка напишет *«анонимным пользователям разрешено чтение»* → замени на `'rest_framework.permissions.IsAuthenticatedOrReadOnly'`.

---

## ШАГ 4. Создай файл прав `api/permissions.py`

```python
from rest_framework import permissions


class IsAuthorOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return (
            request.method in permissions.SAFE_METHODS
            or obj.author == request.user  # замени .author, если в модели .owner/.user
        )
```

> **Почему это важно:** этот класс проверяет права **до** валидации JSON. Если чужой пользователь попытается изменить объект (PUT/PATCH/DELETE), он гарантированно получит **`403 Forbidden`**, даже если пришлёт пустое или кривое тело запроса.

*(Если нужно проверить право через `perform_update` / `perform_destroy`, как в подсказке из ТЗ, смотри раздел «Альтернативы» в конце.)*

---

## ШАГ 5. Создай сериализаторы `api/serializers.py`

```python
from rest_framework import serializers

from posts.models import Comment, Group, Post  # замени приложение и модели


class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = '__all__'


class PostSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True,
    )

    class Meta:
        model = Post
        fields = '__all__'


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True,
    )

    class Meta:
        model = Comment
        fields = '__all__'
        read_only_fields = ('post',)  # НЕ ЗАБУДЬ ЗАПЯТУЮ после 'post'!
```

> **Проверь по примерам ответов из ТЗ!**
> 1. Если в примере JSON-ответа **все** поля модели → оставляй `fields = '__all__'`.
> 2. Если в примере JSON-ответа **не хватает** каких-то полей модели → вместо `'__all__'` перечисли только нужные поля кортежем: `fields = ('id', 'title', 'slug')`.
> 3. **Запятая в `read_only_fields = ('post',)` ОБЯЗАТЕЛЬНА!** Без неё Python считает это строкой и DRF падает с ошибкой при попытке перебрать буквы `'p', 'o', 's', 't'`.
> 4. Если поле автора в модели называется не `author`, а `owner` — меняй имя переменной с `author` на `owner`. То же для `'post'` в `read_only_fields`.
> 5. **НЕ переобъявляй** в сериализаторах обычные поля (`text`, `title`, `group`, `post` и т.д.) — в чек-листе это **запрещено**!

---

## ШАГ 6. Напиши вьюсеты `api/views.py`

```python
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from posts.models import Group, Post  # замени приложение и модели
from .permissions import IsAuthorOrReadOnly
from .serializers import CommentSerializer, GroupSerializer, PostSerializer


class GroupViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = (IsAuthenticated, IsAuthorOrReadOnly)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = (IsAuthenticated, IsAuthorOrReadOnly)

    def get_post(self):
        return get_object_or_404(Post, pk=self.kwargs.get('post_id'))

    def get_queryset(self):
        # Использует related_name='comments' из модели Comment!
        return self.get_post().comments.all()

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, post=self.get_post())
```

> **Четыре важные проверки по этому файлу:**
> 1. **Справочник** обязан наследоваться именно от **`ReadOnlyModelViewSet`**, а не от `ModelViewSet`.
> 2. **В `permission_classes` обязательно пиши `IsAuthenticated` вместе с `IsAuthorOrReadOnly`!** Если написать только `(IsAuthorOrReadOnly,)`, ты перезапишешь глобальную настройку из `settings.py`, и анонимы смогут читать данные без токена (получат `200` вместо `401`). *(Если по ТЗ чтение анонимам разрешено — пиши `(IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly)`.)*
> 3. **В `CommentViewSet` метод получения родителя (`get_post`)** вынесен отдельно (требование чек-листа — не дублировать `get_object_or_404` в двух методах!) и использует `get_object_or_404` (чтобы для несуществующего ID возвращался **404**, а не 500).
> 4. **Проверь `related_name` в `models.py`!**
>    - Если написано `post = models.ForeignKey(Post, ..., related_name='reviews')` → пиши `self.get_post().reviews.all()`.
>    - Если параметра `related_name` вообще нет → пиши `self.get_post().comment_set.all()` (имя вложенной модели строчными буквами + `_set`).
> 5. **Проверь `self.kwargs.get('post_id')`** — строка `'post_id'` должна один-в-один совпадать с именем группы `(?P<post_id>\d+)` в `api/urls.py`.

---

## ШАГ 7. Настрой маршруты (ровно в 3 местах!)

### Файл 1: `api/urls.py` (создай этот файл)
```python
from django.urls import include, path
from rest_framework.authtoken import views
from rest_framework.routers import DefaultRouter

from .views import CommentViewSet, GroupViewSet, PostViewSet

router_v1 = DefaultRouter()
router_v1.register(r'posts', PostViewSet, basename='posts')
router_v1.register(r'groups', GroupViewSet, basename='groups')
router_v1.register(
    r'posts/(?P<post_id>\d+)/comments',
    CommentViewSet,
    basename='comments',
)

urlpatterns = [
    path('v1/', include(router_v1.urls)),
    path('v1/api-token-auth/', views.obtain_auth_token),
]
```

> **Чек-лист по `api/urls.py`:**
> - Префикс `v1/` стоит в **`urlpatterns`**, а НЕ внутри `router_v1.register(...)`!
> - У вложенного маршрута стоит **префикс `r`** перед строкой и регулярка **`\d+`** (только цифры)!
> - У **каждого** вызова `register()` указан **`basename='...'`** (без него `CommentViewSet` без атрибута `queryset` вообще упадёт при старте сервера!).
> - Эндпоинт токена в точности повторяет URL из ТЗ (проверь слэш на конце: `api-token-auth/`).

### Файл 2: `<главный_пакет>/urls.py` (отредактируй существующий)
```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
]
```
> **Ловушка!** В главном `urls.py` должен остаться **только `'api/'`**, без `v1/`!

---

## ШАГ 8. Миграции и запуск проверки

Находясь в папке с `manage.py`:
```bash
python manage.py migrate
python manage.py check
python manage.py runserver
```

- `migrate` **обязателен**: он создаёт таблицу `authtoken_token` для токенов!
- Если в проекте есть папка `postman_collection/` и скрипт `set_up_data.sh`, **осторожно**: этот скрипт сначала **стирает** базу данных, а потом заполняет тестовыми пользователями. Запускается так:
  ```bash
  cd postman_collection
  bash set_up_data.sh
  ```
- Если в проекте есть папка `tests/`, запускай автотесты из корня репозитория:
  ```bash
  pytest
  ```
- Если нужно быстро создать своего тестового юзера для ручной проверки:
  ```bash
  python manage.py createsuperuser
  ```

---

## ШАГ 9. Проверка вручную (Postman или `curl`)

### Правильный формат заголовка токена:
- Ключ: `Authorization`
- Значение: `Token <твой_токен>` *(именно слово **`Token`**, а не `Bearer`!)*

### Проверка через `curl` (если нет Postman или хочешь проверить за 10 секунд):
```bash
# 1. Получить токен
curl -X POST http://127.0.0.1:8000/api/v1/api-token-auth/ \
  -H "Content-Type: application/json" \
  -d '{"username": "anton", "password": "secret"}'

# 2. Проверить без токена (ДОЛЖЕН ВЕРНУТЬ 401!)
curl -i http://127.0.0.1:8000/api/v1/posts/

# 3. Получить список с токеном (200)
curl -H "Authorization: Token ВСТАВЬ_ТОКЕН" http://127.0.0.1:8000/api/v1/posts/

# 4. Создать объект (201)
curl -X POST http://127.0.0.1:8000/api/v1/posts/ \
  -H "Authorization: Token ВСТАВЬ_ТОКЕН" \
  -H "Content-Type: application/json" \
  -d '{"text": "Привет", "group": 1}'

# 5. Создать комментарий (201)
curl -X POST http://127.0.0.1:8000/api/v1/posts/1/comments/ \
  -H "Authorization: Token ВСТАВЬ_ТОКЕН" \
  -H "Content-Type: application/json" \
  -d '{"text": "Коммент"}'

# 6. Изменить (PATCH -> 200)
curl -X PATCH http://127.0.0.1:8000/api/v1/posts/1/ \
  -H "Authorization: Token ВСТАВЬ_ТОКЕН" \
  -H "Content-Type: application/json" \
  -d '{"text": "Изменено"}'

# 7. Удалить (DELETE -> 204)
curl -i -X DELETE http://127.0.0.1:8000/api/v1/posts/1/ \
  -H "Authorization: Token ВСТАВЬ_ТОКЕН"
```

### Ожидаемые коды ответов:

| Ситуация | Код ответа |
| :--- | :---: |
| `GET` списка / одного объекта (с токеном) | **200 OK** |
| `POST` создания объекта / комментария | **201 Created** |
| `PUT` / `PATCH` своего объекта | **200 OK** |
| `DELETE` своего объекта | **204 No Content** |
| Невалидный JSON или не хватает обязательного поля | **400 Bad Request** |
| Запрос **без токена** (или неверный токен) | **401 Unauthorized** |
| `PUT` / `PATCH` / `DELETE` **чужого** объекта | **403 Forbidden** |
| `POST` / `PUT` / `PATCH` / `DELETE` на **справочник** (`Group`) | **405 Method Not Allowed** |
| Несуществующий ID объекта или родителя | **404 Not Found** |

---

## БЛОК «ЗАПРЕТЫ» (за это срежут баллы на ревью / автотестах!)

Проверь перед сдачей каждый пункт:

- [ ] **НЕ** использовать `CharField`, `SerializerMethodField` или `StringRelatedField` для поля автора — **ТОЛЬКО `SlugRelatedField(slug_field='username', read_only=True)`**.
- [ ] **НЕ** описывать в сериализаторах лишние поля, которые DRF сам берёт из модели (у `Group` — 0 лишних полей, у `Post` и `Comment` — только `author`).
- [ ] **НЕ** переопределять поле связи (`post`) в `CommentSerializer` ради `read_only=True` — **ТОЛЬКО `read_only_fields = ('post',)` в `class Meta`**.
- [ ] **НЕ** ограничивать методы справочника (`Group`) через маршруты/роутер — **ТОЛЬКО `ReadOnlyModelViewSet`**.
- [ ] **НЕ** писать APIViews/функции (`@api_view`) — **все контроллеры (кроме токена) обязаны быть вьюсетами** и регистрироваться через роутер.
- [ ] **НЕ** пихать `v1/` в главный `urls.py` или внутрь `router.register(...)` — `api/` в проекте, `v1/` в `api/urls.py`, остальное в роутере.
- [ ] **НЕ** забывать префикс **`r`** перед строкой с `\d+` в роутере.
- [ ] **НЕ** дублировать `get_object_or_404` в `get_queryset` и `perform_create` — вынеси в отдельный метод `get_<родитель>()`.
- [ ] **НЕ** забывать зарегистрировать **все модели в `admin.py`**.
- [ ] **НЕ** оставлять логику API в старом приложении (`posts/views.py`) — всё только в **`api/`**.
- [ ] **Соблюдай PEP 8 (`flake8`):** длина строки ≤ 79 символов, 2 пустые строки между классами, нет неиспользуемых импортов, пустая строка в конце каждого файла.

---

## БЛОК «ЕСЛИ ЧТО-ТО ПОШЛО НЕ ТАК» (быстрая диагностика)

| Ошибка | Причина | Как чинить |
| :--- | :--- | :--- |
| `OperationalError: no such table: authtoken_token` | Не сделаны миграции для токенов | `python manage.py migrate` |
| `AssertionError: 'basename' argument not specified` | В `CommentViewSet` нет `queryset`, и забыт `basename` | Добавь `basename='comments'` в `router_v1.register(...)` |
| `AttributeError: 'Post' object has no attribute 'comments'` | Неверное `related_name` | Открой `models.py`, посмотри точный `related_name` (или пиши `comment_set.all()`) |
| `POST` возвращает `author` как число `1` вместо `"anton"` | Забыл `SlugRelatedField` | Пропиши `author = serializers.SlugRelatedField(slug_field='username', read_only=True)` |
| `POST` требует передать `"author"` или `"post"` (400 Bad Request) | Не стоит `read_only=True` или забыл `read_only_fields = ('post',)` | Проверь сериализатор и наличие запятой в `('post',)` |
| `TypeError: Field 'p' is not a valid field name` | Забыл запятую в `read_only_fields = ('post',)` | Поставь запятую: `('post',)` |
| `IntegrityError: NOT NULL constraint failed: ..._author_id` | Забыл передать `author=self.request.user` | Добавь в `perform_create`: `serializer.save(author=self.request.user)` |
| Аноним без токена получает `200` вместо `401` | Указал `permission_classes = (IsAuthorOrReadOnly,)` без `IsAuthenticated` | Поменяй на `permission_classes = (IsAuthenticated, IsAuthorOrReadOnly)` |
| При `PATCH` чужого объекта возвращается `200` (объект меняется!) | Забыл `IsAuthorOrReadOnly` во вьюсете | Добавь `permission_classes = (IsAuthenticated, IsAuthorOrReadOnly)` |
| При запросе `.../posts/999/comments/` возвращается `500` или `200 []` | Использовал `Post.objects.get(...)` или `.filter(post_id=...)` | Используй `get_object_or_404(Post, pk=...)` |
| `404` на `/api/v1/api-token-auth/` | Не добавил путь или поставил `v1/` два раза | Проверь главный `urls.py` (`api/`) и `api/urls.py` (`v1/api-token-auth/`) |
| `401` даже с правильным токеном | Написал `Bearer <token>` вместо `Token <token>` | Пиши строго `Authorization: Token <токен>` |

---

## БЛОК «АЛЬТЕРНАТИВЫ» (если в задании мелкие отличия)

### 1. Если нужно делать проверку автора через `perform_update` / `perform_destroy` (без `permissions.py`):
```python
from rest_framework.exceptions import PermissionDenied

# Внутри PostViewSet / CommentViewSet:
def perform_update(self, serializer):
    if serializer.instance.author != self.request.user:
        raise PermissionDenied('Изменение чужого контента запрещено!')
    super().perform_update(serializer)

def perform_destroy(self, instance):
    if instance.author != self.request.user:
        raise PermissionDenied('Удаление чужого контента запрещено!')
    super().perform_destroy(instance)
```
*(По умолчанию лучше используй `IsAuthorOrReadOnly` из Шага 4 — он надёжнее!)*

### 2. Если в `CommentViewSet` в `GET` / `PATCH` / `DELETE` нужно строго запретить нечисловые `comment_id` (например, `/comments/abc/`):
```python
class CommentViewSet(viewsets.ModelViewSet):
    lookup_value_regex = r'\d+'
    # ... остальной код ...
```

### 3. Если в задании есть фильтрация или поиск (маловероятно, но вдруг):
- По query-параметрам (`?group=1`): `pip install django-filter`, в `PostViewSet` добавить `filter_backends = (DjangoFilterBackend,)` и `filterset_fields = ('group',)`.
- Поиск (`?search=текст`): `filter_backends = (filters.SearchFilter,)` и `search_fields = ('text',)`.

### 4. Если в модели `Post` есть необязательная связь, а в примере ответа `group` равен названию, а не числу:
Если вдруг нейронка в примере ответа напишет `"group": "math"` вместо `"group": 1` — тогда для `group` тоже нужен `SlugRelatedField(slug_field='slug', queryset=Group.objects.all(), required=False)`. **Но в оригинале `group` и `post` возвращаются числами (`id`)** — как в Шаге 5!

### 5. Команда проверки стиля кода (если есть `flake8` в `requirements.txt`):
```bash
flake8
```
Если `flake8` ничего не вывел — код оформлен идеально!
