# QA Automation Engineer API Start

Локальный REST API для курса [«Автоматизация тестирования API с Python. Первый шаг»](https://stepik.org/course/290017). На стенде можно получить список банковских операций и создать свою операцию через HTTPX, Swagger или автотест.

## Быстрый старт

Понадобится Python 3.12. Скачайте проект через **Code → Download ZIP** и распакуйте архив или клонируйте репозиторий с помощью Git.

```shell
git clone https://github.com/Nikita-Filonov/qa-automation-engineer-api-start.git
cd qa-automation-engineer-api-start
```

Откройте терминал в папке с файлом `main.py`. Создайте и активируйте виртуальное окружение.

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

В командной строке Windows (cmd) для активации выполните `.venv\Scripts\activate.bat`.

**macOS и Linux**

```shell
python3.12 -m venv .venv
source .venv/bin/activate
```

Установите зависимости и запустите сервер.

```shell
python -m pip install -r requirements.txt
python -m uvicorn main:app
```

Оставьте терминал открытым и перейдите к [списку операций](http://localhost:8000/api/v1/operations). При первом запуске вы увидите JSON-массив из 187 вымышленных операций керамической мастерской. Чтобы создать операцию из браузера, откройте [Swagger UI](http://localhost:8000/docs), выберите `POST /api/v1/operations` и нажмите **Try it out**.

## Запросы

| Метод | Путь | Результат |
| --- | --- | --- |
| GET | `/api/v1/operations` | `200 OK` и список операций |
| POST | `/api/v1/operations` | `201 Created` и созданная операция с числовым `id` |
| GET | `/health` | `200 OK` и `{"status":"ok"}` |

Пример тела запроса для создания операции в Swagger UI:

```json
{
  "transactionDate": "2024-01-15",
  "description": "Обед в кафе",
  "category": "food",
  "debit": 100.0,
  "credit": null
}
```

Для примеров из курса укажите базовый адрес `http://localhost:8000`. Учебный путь `/fakebank/accounts` поддерживает те же GET и POST и обращается к тому же списку. [Открыть адрес из уроков](http://localhost:8000/fakebank/accounts).

## Как сбросить данные

Новые операции хранятся в памяти процесса. Нажмите `Ctrl+C` в терминале сервера и снова выполните `python -m uvicorn main:app`. Сервер загрузит исходный список из [data/operations.json](data/operations.json). После установки зависимостей и API, и Swagger UI работают без интернета.

## Тесты стенда

В активированном окружении выполните команды из корня проекта. Pytest сам запускает приложение для каждого теста.

```shell
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Лицензия

Код и учебные данные распространяются по [Apache License 2.0](LICENSE).
