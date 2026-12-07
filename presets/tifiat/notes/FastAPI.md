# Что есть что и альтернативы
## FastAPI - зачем нужен 
```python
FastApi позволяет связать HTTP-запрос и python-функцию

GET /hello --> hello()

то-есть
Браузер отправляет GET \hello -> (Nginx / Apache / Traefik внутреннее соединение ->)-> Uvicorn запускает код приложения -> FastAPI -> Python функция
```
## Uvicorn -зачем нужен
```python
Uvicorn это ASGI 
WSGI — Web Server Gateway Interface
— интерфейс-шлюз между веб-сервером и Python-приложением.
ASGI — Asynchronous Server Gateway Interface
— асинхронный интерфейс-шлюз между сервером и Python-приложением.

То есть программа, которая слушает порт и принимает запрос, который затем передает во фреймворк (fastapi)

Uvicorn получает HTTP-байты
  ↓
создаёт ASGI-данные:
метод GET, путь /hello, заголовки
  ↓
передаёт их FastAPI
  ↓
FastAPI находит нужный handler
  ↓
FastAPI передаёт Uvicorn статус, заголовки и тело ответа
  ↓
Uvicorn превращает это обратно в HTTP
```
## Зачем нужен NGINX
```python
NGINX - внешний вход, если он нужен, который слушает внешний порт( 80, 443) и передает запрос в ASGI/WSGI
его задачи:
принимать внешний трафик на 80 и 443;
заниматься TLS;
фильтровать и маршрутизировать запросы;
раздавать статические файлы;
направлять запросы к нескольким экземплярам Uvicorn;
скрывать внутренний порт приложения.

Браузер
  ↓ HTTP
Nginx
  ↓ HTTP или Unix-сокет
Uvicorn
  ↓ ASGI
FastAPI-приложение
  ↓
Python-функция handler
```
## Альтернативные варианты
```python
ASGI-серверы
- Uvicorn;
- Hypercorn;
- Daphne;
- Granian.

WSGI-серверы
- Gunicorn;
- uWSGI;
- Waitress;
- mod_wsgi.
Gunicorn может также запускать Uvicorn-worker, поэтому его часто используют как менеджер процессов вокруг ASGI-приложения.

Внешние веб-серверы и reverse proxy
- Nginx;
- Apache HTTP Server;
- Caddy;
- Traefik;
- HAProxy;
- Envoy.
```
# 1. Окружение и запуск
## Установка FastAPI и UVICORN
```python
в окружении
(.venv) PS C:\путь_до_венв> pip install fastapi uvicorn

FastAPI - сам фреймворк, который связывает запрос и функции в пайтон
Uvicorn - сервер запуска веб приложения, который передает запрос из порта в fastapi
```
## Точка входа приложения
```python
from fastapi import FastAPI

app = FastAPI() #Создание объекта приложения

@app.get("/hello") #Зарегистрировано правило для GET + /hello
def hello():
    return {"message": "Привет"} #Данные, которые попадут в HTTP-ответ
# При прямом открытии, браузер покажет JSON, при fetch() JS фронтенд получит джсон и решит что с этим делать
```
## Запуск Uvicorn
В консоли
```python
uvicorn main:app --reload --host 0.0.0.0 --port:8000
main:app запускает main.py и включает объект приложения
--reload определяет что происходит при обновлении приложения
--host меняет интерфейс, который слушает ювикорн.
0.0.0.0 особое значение запуска сервера: принимай подключения на всех  ipv4 подключениях компьютера. 
То есть как к компьютеру можно будет обратиться - через провод,вайфай, vpn или блютуз-соединение
127.0.0.1 - всегда эта же машина, он же localhost
--port определяет какой порт из этого интерфейса будет слушать приложение (один номер порта у двух интерфейсов - разные порты. 8000 стандартный для десктоп приложений)

через ipconfig можно увидеть все адреса 

Uvicorn импортирует main.py
  ↓
создаётся объект app = FastAPI()
  ↓
FastAPI регистрирует маршрут GET /hello
  ↓
Uvicorn начинает слушать порт 8000
  ↓
клиент отправляет GET /hello
  ↓
Uvicorn передаёт запрос объекту app через ASGI
  ↓
FastAPI находит функцию hello()
  ↓
hello() возвращает данные
  ↓
Uvicorn отправляет HTTP-ответ клиенту

```

# 2. Как запрос вызывает функцию
**Приложение - объект класса FastAPI. С ним можно взаимодействовать через декораторы библиотеки**
```python
from fastapi import FastAPI

app = FastAPI()
```
<mark style="color:#81a1c1"> ОБЩАЯ СХЕМА: ДЕКОРАТОР(Метод + путь) → Python-функция(тело из запроса) + RETURN(новое тело)</mark>
**Декоратор метода получает как аргумент *путь* и связывает его с декорируемой функцией** 
```python
Если конкретный путь будет запрошен через конкретный метод - выполнится функция
@app.get("/hello") # .get - метод GEt /hello <- путь /hello в запросе
def hello():
    return {"message": "Привет"} #обычный словарь пайтон, который сериализуется в json декоратором

POST /hello -> ошибка 405, путь есть, но такого метода для него нет
```
Путь обратно
```python
hello()
    ↓
{"message": "Привет"}          # Python dict
    ↓
FastAPI
    ↓ сериализует в JSON
{"message":"Привет"}           # тело HTTP-ответа
    ↓ добавляет статус и заголовки
HTTP/1.1 200 OK
Content-Type: application/json
    ↓
Uvicorn отправляет этот HTTP-ответ по соединению клиенту
```
# 3. Параметры запроса - доступ к переменным из пути, query и тд
## Path-параметры - шаблоны маршрутов
{переменная} - воспринимает соответствующую часть пути как переменную до следующего /
то есть <mark style="color:#a3be8c">параметры в фигурных скобках нужны только для переменных частей пути</mark> - разные id и тд
```python
"/tasks/{task_id}/smth" - извлечет только task_id как переменную и свяжет ее с переменной функции
	@app.get("/tasks/{task_id}")
	def get_task(task_id: int):
	    return {"id": task_id}

{file_path: path} - специальный шаблон :path захватывает весь текст дальше вместе с / и передает его как путь для переменной.
/files/{file_path:path} --> /files/docs/report.pdf --> file_path = "docs/report.pdf"

@app.get("/files/{file_p: path}") #file_p = '/docs/report.pdf'
def get_file_path(file_p: str)
	#код, работающий над путем
	parts = file_p.split("/")
    result = {
        "folder": "/".join(parts[:-1]),
        "filename": parts[-1],
    }
	return result

```
## Request - доступ к полному пути запроса для эндпоинта
В ситуации, когда эндпоинт является роутером, а префикс для него дается уровнем выше - <mark style="color:#d08770">он не имеет доступа к префиксу</mark>
```python
from routes import route
...
app.include_router(route, prefix='/api1')
app.include_router(route, prefix='/api2') # префиксы здесь не видны функции
----------
# routes.py
route = APIRouter() # - префиксы здесь видны функции

@route.get('/foo') # не видит /api1 или /api2
def get_foo(): ...

# сигнатура '{name}/foo' не сработают, сигнатура /{name}/foo приведет к /api1/{name}/foo
```
Если нужно передать функции весь путь - можно сделать это <mark style="color:#e1d123ff">с помощью Request</mark>
```python
from fastapi import APIRouter, Request
...

@route.get('/foo')
def get_foo(request: Request):
	prefix = request.url.path.split('/')[1] #получаем запрос-юрл-путь, делим на список, разделитель / 
	# индекс 1 даст второй элемент, то есть префикс сразу после первого разделителя
	return {'name': prefix} # name: api1
```
## Query-параметры: пары имя=значение после  знака " ? "
```python
GET /tasks?status=open&limit=10
    путь:  /tasks
    query: status=open, limit=10
```
? - означает начало query строки, & - разделяет параметры.
<mark style="color:#d08770">В отличие от path-параметров, query-параметры не записываются в декораторе</mark>
1. fastapi видит гет-запрос и находит соответствующий обработчик
2. смотрит на аргументы функции <mark style="color:#f03d4fff">status и limit</mark> - <mark style="color:#81a1c1">поскольку их нет в шаблоне</mark> пути (их нет в path-параметрах - фигурных скобках в адресе запроса), <mark style="color:#81a1c1">fastapi рассматривает их как query-параметры</mark>
3. fastapi сопоставляет имена параметров и преобразует соответствующие jason-строки в  str и int согласно типизации в функции
При этом query-параметры обязаны присутствовать в аргументах функции и  иметь соответствующий тип, иначе функция не запустится

```python
# GET /tasks?status=open&limit=10
@app.get("/tasks")
def list_tasks(status: str | None = None, limit: int):
    tasks = [
        {"id": 1, "status": "open"},
        {"id": 2, "status": "done"},
        {"id": 3, "status": "open"},
    ]

    if status is None:
        return tasks

    result =  [task for task in tasks if task["status"] == status]
	return result[limit]
```
## Заголовки и cookies — по необходимости
# 4. Тело запроса и JSON
## <mark style="color:#a3be8c">Body()</mark> - передача тела запроса в функцию без проверок BaseModel
**Body - класс, позволяющий явно взять JSON из тела запроса** (task = Body())
```python
def foo(tasks: dict = Body()) сообщит передать тело запроса как dict в переменную tasks
```
`POST /tasks HTTP/1.1
`Host: 127.0.0.1:8000`
`Content-Type: application/json

`{"title": "Купить книгу", "priority": 2}`
Пример создания записи: [[#POST — создать запись|POST с Body()]].
# 5. <mark style="color:#e1d123ff">Pydantic</mark> - библиотека для валидации парсинга как инструмент для проверки формата запросов
<mark style="color:#f03d4fff">Без аннотации, функция не может сопоставить аргумент из пути запроса и аргумент функции.</mark> 
На самом деле она не может сделать это даже с аннотацией, этим занимается библиотека <mark style="color:#a3be8c">pydantic внутри FastAPI</mark>, а для более <mark style="color:#a3be8c">сложных валидаций используется BaseModel</mark>
##  pydantic.<mark style="color:#e1d123ff">BaseModel</mark> - Схемы входа не вызывает функцию, если формат запроса не совпадает
### Схема тела запроса
```python
from pydantic import BaseModel

class TaskIn(BaseModel):
    title: str                   # обязательное поле
    priority: int | None = None  # можно пропустить или передать null
```

- По аннотации <mark style="color:#a3be8c">task: TaskIn</mark> FastAPI проверяет тело запроса по схеме и передаёт в обработчик экземпляр <mark style="color:#a3be8c">TaskIn</mark>.
- Если обязательного поля нет или значение не проходит проверку, FastAPI по умолчанию возвращает <mark style="color:#f03d4fff">422</mark>. Обработчик не вызывается.
- С параметром body: dict = <mark style="color:#e1d123ff">Body</mark>() нужные ключи проверяешь в обработчике. Обращение к отсутствующему ключу даст <mark style="color:#f03d4fff">KeyError</mark>, к отсутствующему атрибуту модели — <mark style="color:#f03d4fff">AttributeError</mark>.

[[#**BaseModel** - передача тела запроса после проверки|Как передать тело запроса в обработчик]]

### Преобразование типов при создании модели
```python
# schemas.py — схемы данных. ORM-модели таблиц обычно лежат в models.py.
from datetime import datetime
from typing import Any

from pydantic import BaseModel

class EventCreate(BaseModel):
    # Здесь поля, которые присылает клиент. event_id можно назначить при обработке.
    source_event_id: str   # id на стороне отправителя
    source: str            # отправитель
    type: str              # тип события для выбора обработчика
    occurred_at: datetime  # "2026-12-04T10:30:00Z" → объект datetime
    schema_version: int    # версия схемы для совместимости при добавлении полей
    data: dict[str, Any]   # ключи payload — строки, значения могут быть разных типов
```

- Pydantic может преобразовать входное значение по типу поля. Например, <mark style="color:#e1d123ff">ISO-строка</mark> → <mark style="color:#a3be8c">datetime</mark>.
- Это работает и при прямом создании модели через <mark style="color:#e1d123ff">EventCreate</mark>(...), например в тесте.

### Методы модели
#### task.<mark style="color:#e1d123ff">model_dump</mark>() → <mark style="color:#81a1c1">dict</mark> преобразование полей модели(объекта схемы) в словарь
```python
task_storage = {}

@app.post("/tasks")
def create_task(task: TaskIn):
    fields = task.model_dump()     # словарь с title и priority
    task_storage.update(**fields)  # добавить новые ключи или перезаписать существующие
```

- <mark style="color:#a3be8c">Экземпляр модели</mark> → <mark style="color:#81a1c1">словарь с полями</mark>. Результат можно распаковать через \*\*; при передаче полей в функцию или ORM-модель.
```python
event: Event = Event(**event_in.model_dump()) 
# Равнозначно :
#event = Event(   
#    source_event_id=event_in.source_event_id,  
#    source=event_in.source,  
#    occurred_at=event_in.occurred_at,  
#    type=event_in.type,  
#    data=event_in.data,  
#    schema_version=event_in.schema_version  
#)
```
#### TaskIn.<mark style="color:#e1d123ff">model_validate</mark>(<mark style="color:#b48ead">obj</mark>) → <mark style="color:#a3be8c">TaskIn</mark> - Преобразование(валидация) объекта в объект pydantic-схемы
```python
data = DeliveryOut.model_validate(
    delivery1, # ORM объект Delivery
    from_attributes=True # получать значение из атрибутов
)

print(data)
# delivery_id=280 subscriber_id=2 event_id=UUID('...')

print(type(data))
# <class 'schemas.DeliveryOut'>

data.model_dump() ->
{
    'delivery_id': 280,
    'subscriber_id': 2,
    'event_id': UUID('...')
}
```

## Валидация входа - Шаблон Something<mark style="color:#b48ead">In</mark>
```python
Проверка для входящих переменных или аргументов обязательна всего для двух параметров:
1. Обязательно ли его прислать(иметь в теле запроса\где-то) или нет
	x: int               -> обязательно
	x: int = 1           -> необязательно, есть значение по умолчанию
2. Может ли значение быть Null или нет
	x: int | None        -> может быть Null, но переменная обязана присутствовать в обрабатываемом объекте
	x: int | None = None -> может быть Null, но если такой переменной нет, то она создается со значением (здесь None)
Null --> None NUll в JSON будет переведен в None в python

ВЫЗОВ ФУНКЦИИ ПРОИЗОЙДЕТ ТОЛЬКО ЕСЛИ ТЕЛО ЗАПРОСА ПРОШЛО ВАЛИДАЦИЮ
class MessageIn(BaseModel):
    text: str
    delay: int = 0
    reply_to: int | None = None


{"text": "Привет", "reply_to": null}  -> ФУНКЦИЯ СРАБОТАЕТ
{"text": "Привет", "delay": 0, "reply_to": null}


{"delay": 5}                          -> ФУНКЦИЯ НЕ СРАБОТАЕТ. 
При попытке найти обязательный атрибут text, класс не найдет его и просто не станет вызывать функцию
```
## Валидация ответа - Somethin<mark style="color:#b48ead">Out</mark> скрытие служебной информации
Если схема запроса описывается в аргументах функции, то схема ответа - в декораторе
<mark style="color:#bf616a">response_model=BookOut</mark>
Альтернатива - через аннотацию ->
BookIn проверяется до функции - Неверное тело запроса -> 422
BookOut после функции - Обработчик вернул неподходящие данные -> 500
Но в таком случае функция может успеть добавить id и занести в базу, однако на выход оно не пойдет. Это ошибка приложения
```python
class BookIn(BaseModel):
    title: str
    pages: int

class BookOut(BaseModel): # валидация ответа
    id: int
    title: str
    pages: int

@app.post("/books", response_model=BookOut) # здесь валидация ответа прикрепляется
def post_book(book: BookIn):
Альтернативный вариант
@app.post("/books")
def post_book(book: BookIn) -> BookOut:#теперь здесь валидация ответа прикрепляется

    return {
        "id": 1,
        "title": book.title,
        "pages": book.pages,
        "internal_note": "для внутреннего использования",
    }

```
# 6. Статусы ответа: <mark style="color:#f03d4fff">HTTPException</mark> и <mark style="color:#a3be8c">status_code</mark>
<mark style="color:#f03d4fff">HTTPException</mark> - исключение FastAPI c заданным HTTP-статусом и пояснением. FastAPI превращает это исключение в ответ клиенту
<mark style="color:#d08770">status_code</mark>  передает нужный статус ответа - ошибки для исключения, нужного ответа для декоратора в пост

| Группа | Значение                                                          |
| ------ | ----------------------------------------------------------------- |
| `1xx`  | Промежуточная информация                                          |
| `2xx`  | Успешное выполнение                                               |
| `3xx`  | Перенаправление или указание использовать сохранённую копию       |
| `4xx`  | Запрос нельзя выполнить по причинам, связанным с запросом клиента |
| `5xx`  | Ошибка на стороне сервера                                         |
## <mark style="color:#a3be8c">status_code</mark> - Настройка статусов ответа
По умолчанию POST возвращает 200.
<mark style="color:#a3be8c">status_code=</mark> - аргумент в декораторе(рядом с <mark style="color:#d08770">response_model=</mark>), либо аргумент ошибки(перед <mark style="color:#f03d4fff">details=</mark>. он <mark style="color:#a3be8c">задает статус ответа при успешном или <mark style="color:#f03d4fff">другом выполнении</mark></mark>


```python 
# Статус обычного ответа после return:
@app.post('/books', response_model=BookOut, status_code=201)

# Статус при выполнении конкретного raise:
raise HTTPException(status_code=409, detail='Книга уже существует')
```
<mark style="color:#e1d123ff">Чтобы передавать не просто число, а корректный статус, нужно импортировать status</mark>
```python
from fastapi import status
...
@app.delete('/books', status_code=status.HTTP_204_NO_CONTENT) # принятый вариант

IDE будет предлагать starlette.status и может автоматически экспортировать - это допустимо, потому что fastapi переэкспортирует эту же библиотеку и ИДЕ просто убирает лишний путь импорта. Но принято импортировать из фастапи
```

**404 Not found - запросили то, чего нет в базе**
Пример поиска и ответа 404: [[#GET — получить запись|GET]].
**409 Conflict. Создание конфликтует с данными, имя занято**
Пример проверки до добавления записи: [[#POST — создать запись|POST с проверкой дубликата]].
# 7. Операции с ресурсом: методы <mark style="color:#d08770">GET, POST, PUT и DELETE</mark>
## <mark style="color:#81a1c1">GET</mark> — получить запись
### **404 Not found - запросили то, чего нет в базе**
```python
from fastapi import HTTPException
books = [
	{"id": 1, "title": "Python"},
]

@app.get("/books/{book_id}")
def get_book(book_id: int):
	for book in books:
		if book["id"] == book_id
			return book

	#стандартная конструкция - этот блок кода не выполнится, если не сработает return
	raise HTTPException(
	status_code=404
	detail = "Книга не найдена"
	)
```

## <mark style="color:#a3be8c">POST</mark> — создать запись
### **Body()** - передача тела запроса целиком
```python
from fastapi import FastAPI, Body

app = FastApi()
tasks = []

@app.post("/tasks")  
def post_tasks(body: dict = Body()):
#Возьми тело HTTP-запроса, преобразуй JSON {'title': 'заголовок'} в словарь и передай в переменную body 
#body = {'title': 'заголовок'}
#при этом FasAPI не знает какие ключи в словаре, он просто имеет к ним доступ

    result =  {  
        'id': len(tasks) + 1,  
        'title': body['title'],  
        'priority': body['priority'],  # Здесь возникнет проблема, если такого ключа нет. 
		# body.get('priority') решит проблему (setdefault тоже, но незачем менять сам body). Также для таких случаев есть pydantic
        'status': 'open',  
    }  
    tasks.append(result)  
    return result


если будет что-то вроде
result = TaskIn(
	id=
	title=
	...
) ТО валидация TaskIn не пройд


```
### **BaseModel** - передача тела запроса после проверки
#### Базовые примеры - простая бизнес-логика и запись результата в словарь
```python
"""
POST /tasks HTTP/1.1
Host: 127.0.0.1:8000`
Content-Type: application/json

{"title": "Купить книгу", "priority": 2}
"""
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()
tasks = []

class TaskIn(BaseModel):
	title: str
	priority: int | None = None

@app.post("/tasks")
def post_tasks(body: TaskIn):
#теперь фастапи различает поля по типам и позволяет к ним обращаться

	result = {
		"id": len(tasks) + 1,
		"title": body.title,
		"priority": body.priority,
		"status": "open",
	}
	tasks.append(result)
	return result

ВАРИАНТ С ВАЛИДАЦИЕЙ на сохранение
допустим tasks аннотирован так
tasks = [TaskSave] #TaskSave(BaseModel): id: int, title ....

тогда невалидированные поля просто не примутся, body.title обязательно должен предварительно быть валидирован
в нашем случае он уже валидирован через body: TaskIn
но body: dict = Body() не валидирует сами переменные

сохранение через класс
result = TaskSave(
	id = len(tasks) + 1,
	title = body.title,
	priority = body.priority,
	status = "open",  # допустим в тасксейв эти поля описаны так
)
tasks.append(result)
return result
```
#### Получение <mark style="color:#e1d123ff">события</mark> через pydantic-схему -> перевод в ORM и запись события в базу данных. Распаковка схемы в модель
```python
from schemas import EventCreate # pydantic-схема для валидации и преобразования совместимых полей
from models import Event # ORM-модель в которую нужно перевести схему для отправки в бд
from config import engine # пул соединений с базой
from sqlalchemy.orm import Session # объект-оператор соединения  
...

@event_router.post('')  
def create_event(event_in: EventCreate):  
    event = Event( # явно передаем поля в ORM. если поля точно совпадают, можно просто **event_in.model_dump()  
        source_event_id=event_in.source_event_id,  
        source=event_in.source,  
        occurred_at=event_in.occurred_at,  
        type=event_in.type,  
        data=event_in.data,  
        schema_version=event_in.schema_version  
    )  
# Явная передача допускается, но если поля совпадают, то можно воспользоваться 

Корректный способ:
@event_router.post('')  
def create_event(event_in: EventCreate):  
    event = Event(**event_in.model_dump()) 

    # записываем орм-объект в базу  
    with Session(engine) as session:  
        session.add(event)  
        session.commit()
	# return event после коммита отдаст пустой джсон, поскольку сессия после коммита освобождает поля объекта для записи
	return None # для простоты, но здесь может быть валидация, продолжение бизнес логики или что угодно
```
### **409 Conflict. Создание конфликтует с данными, имя занято**
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastApi()
users = [{"id": 1, "name": "Тимур"}]

class UserIn(Basemodel):
	name: str

@app.post('/users')
def post_user(body: UserIn):
	for user in users:
		if body.name == user['name']:
			raise HTTPException(
				status=409,
				detail='Имя уже задано'
			)
	
	result = {'id': len(users)+1, 'name': body.name}
	users.append(result)
	return result
		

```
## <mark style="color:#d08770">PUT</mark> — полностью заменить запись
Используются те же методы
```python
запрос:
PUT /books/4
{"title": "Новое название", "pages": 250}

@app.put(               #PUT '/books/4' - book_id=4
	'/books/{book_id}', #'/books/{book_id}' - получает адрес запроса и извлекает {book_id} = 4
	response_model = BookOut # Валидация ответа - защита от ошибки в функции
	)
def replace_book(
	book_id: int, #Должно совпадать с именем в {book_id} - декоратор передаст значение сюда  
	#body {"title": "Новое название", "pages": 250}
	body: BookIn #Декоратор передаст тело сюда, если оно соответствует описанному в BookIn. иначе - 422
	) 
    target = None  # Здесь books это список словарей, а не БД, поэтому реализация через флаги
    conflict = False  # Флаги позволят утвердить факт после проверки всего списка полностью
	# Альтернатива флагам - несколько итераций с ранним выходом (но нормальная реализация - черед БД)
    for book in books:  
        if book['id'] == book_id: # Нашли конкретную книгу по id. гарантия уникальности id обеспечивается не этой функцией  
            target = book  
            continue         # проверяем все остальные книги на уникальность нового названия, цикл продолжается  
  
        if body.title == book['title']: # проверяем уникальность названия.  
            conflict = True   #Не можем выбрасывать ошибку прямо в цикле, поскольку для 409 нужно гарантировать условие:  
            # книга найдена, но название занято. если выбросим 409 ДО окончания цикла, то может оказаться            # что название занято, но книга не будет найдена в цикле. Что означает 404, а это другая ошибка  
    if target is None: # Если цикл не нашел нужную книгу - всегда 404  
        raise HTTPException(  
            status_code=404,  
            detail='Книга не найдена'  
        )  
    if conflict: # Книга найдена, но если конфликт - 409  
        raise HTTPException(  
        status_code=409,  
        detail='Название занято'  
    )  
    #Здесь уже гарантируется, что книга найдена и название не занято другими книгами  
    target['title'] = body.title  
    target['pages'] = body.pages  
  
    return target
```
## <mark style="color:#f03d4fff">DELETE</mark> - удалить запись
DELETE /books/4 - удалить ресурс по адресу. Успешный ответ обычно один из двух способов
1. 200 OK + тело (удаленный ответ или любой)
2. 204 No Content, тела нет
Если ресурса нет - 404



# 8. <mark style="color:#ff80a6ff">Архитектура</mark> приложения - роутеры, слои, структура 
## APIRouter - вынесение части пути и соответствующие методы в группу
from fastapi import APIrouter требуется импорт
<mark style="color:#ff80a6ff">router_name = APIrouter([prefix])</mark> создание роутера
<mark style="color:#a3be8c">prefix='/частьпути'</mark> объявление маршрута. может находиться в <mark style="color:#81a1c1">создании роутера</mark> либо в <mark style="color:#81a1c1">прикреплении роутера</mark>, но при наличии в <mark style="color:#f03d4fff">обоих местах</mark> <mark style="color:#f03d4fff">будет дублироваться</mark>
<mark style="color:#d08770">app.include_router(router_name, [prefix</mark>]) - прикрепление роутера к приложению
### <mark style="color:#b48ead">Декоратор метода вместо app.get:</mark>
<mark style="color:#e1d123ff">@routername.get('/путь')</mark> - стандарт,  создали роутер и вызвали по этому же имени:
	<mark style="color:#ff80a6ff">router = APIrouter()</mark> - можно не указывать часть пути, а можно указать.
	@<mark style="color:#e1d123ff">router.get('/путь')</mark> прикрепили к методу по этому же имени
	
<mark style="color:#81a1c1">@name.router.get('/путь'</mark>) - вызов роутера, созданного в другом файле через импорт всего файла
```python
catalog.py
from fastapi import APIrouter

router = APIrouter(prefix='/catalog')

main.py
import catalog
...
app.include_router(catalog.router)
@catalog.router.get('/abcd')
...
```
Логичнее использовать такой способ для одного файла с роутерами
```python
routes.py
import ...
...

catalog = APIrouter('/catalog')
sellers = APIrouter('/selers')
...

main.py
import routes
...
app.include_router(routes.catalog)
```
Подобный способ чаще используется с фабрикой роутеров, а не хардкодом

Начиная с версии 0.137.0 маршруты, подключенные ниже include_router тоже включаются.
Есть много способов организовать работу роутеров
- Через общий файл роутеров, который импортирует методы каждого роутера
- Через файл роутер + его методы
- Через фабрику роутеров - автоматизированную функцию для создания

### Базовый вариант: модуль роутер + метод
catalog.py
```python
from fastapi import APIrouter

router = APIrouter(prefix='/catalog')

@router.get('/stock')
def get_stock():
	return {'available': True}
```
main.py
```python
from fastapi import FastApi
import catalog

app = FastAPI()

app.include_router(catalog.router)
```
теперь GET /catalog/stock вернет {'avalable': True}
1. при импорте catalog выполнился весь его код
2. при include_router прикрепили все методы роутера к приложению
### Фабрика роутеров - для универсальной логике маршрутов и автоматического создания роутеров
Фабрика роутеров - обычная функцая, которая создает и возвращает новый APIrouter
```python
#routes.py - файл с фабрикой роутеров
from fastapi import APIRouter

def make_router(resource: str):
	router = APIRouter(prefix = f'/{resource}') # создали роутер с нужным префиксом

	@router.get('/info') # сразу делаем универсальные методы для созданных роутеров, иначе они ничего не делают
	def get_info():
		return {'resource': resource} # просто возвращаем имя ресурса

	return router
	
--------
#main.py

from fastapi import FastApi, APIRouter
from routes import make_router
app = FastAPI()

app.include_router(make_router('books'))#GET /books/info → {"resource": "books"}
app.include_router(make_router('users'))#GET /users/info → {"resource": "users"}

shared = make_router('public')
app.include_router(shared, prefix = '/internal') #GET /internal/public/info → {"resource": "books"}
```
### Универсальный роутер - <mark style="color:#81a1c1">один метод для нескольких маршрутов (префиксов</mark>)
Просто создать роутер без префикса, а префикс назначить в include_router
```python
#health.py (router_name.py)
from fastapi import APIrouter

router = APIrouter() #не назначаем здесь префикс, чтобы можно было назначить несколько разных

@router.get('/health') # эндпоинт не знает какой у него префикс, он не может получить префикс данный извне
def get_heath():       # но его можно получить через объект Request в котором хранится весь путь запроса
	return {'status': 'ok'}
-----------------------------
#main.py

from fastapi import FastAPI
from health import router as health # import health -> health.router, или без алиаса просто router, но тогда может быть конфликт

app = FastAPI()

app.include_router(health, prefix='/legacy')
app.include_router(health, prefix='/api/v2')
```
Теперь GET /legacy/health и GET /api/v2/health вызывают один метод
Есои нужно получить имя префикса,то можно передать доступ через Request
```python
from fastapi import APIrouter, Request

router = APIrouter() 

@router.get('/health') 
def get_heath(request: Request):       
	prefix = request.url.path.split('/')[1] # получить путь из юрл запроса, разделит, извлечь нужный сегмент
	return {'status': 'ok',
			'name': prefix} # name: legacy
```

## Service - бизнес-правила
Этот слой содержит операции, относящиеся к бизнес-логике приложения.

Допустим в слое данных есть
```python
# data.py - data layer с условным словарем вместо БД
prices = {1: 100}

def load_price(product_id: int):
    return prices.get(product_id) # запрашивает значение по ключу словаря, если такой есть. 1 -> 100
```

тогда сервисный слой будет включать операции с полученными данными
```python
# service.py - сервисный слой
from data import load_price # операции для получения данных и для работы с данными - в разных модулях

def calculate_total(product_id: int, vip: bool):
    price = load_price(product_id)
    if price is None:
        return None
    return price - 10 if vip else price # бизнес правило - скидка вип клиентам
```

api-слой
```python
from fastapi import APIRouter, HTTPException 
from service import calculate_total

router = APIRouter(prefix='/quotes')

# GET /quotes/1?vip=true
@router.get('/{product_id}') # поскольку vip не передан в пути, функция будет искать подходящий аргумент дальше - в query параметрах
def get_product(product_id: int, vip: bool = False): # в query параметре стоял vip с подходящим типом, поэтому параметр будет принят
	total = calculate_total(product_id, vip)
	if total is None:
		raise HTTPException(
		status: 404
		detail: 'Товар не найден'
		)
	return {'total': total}
```
## Data layer - операции с данными (чаще всего бд). Граница
## <mark style="color:#e1d123ff">Dependencies</mark> - вынесение зависимостей отдельно, чтобы обеспечить альтернативные пути для тестов
Если посмотреть на обычный endpoint, то аргумент, объявленный в функции, может прийти из: 
- Тела запроса - event_in: EventCreate
- Пути - GET /events/{event_id} -> event_id: UUID
- query-параметра -GET /events  (/events?event_id=... в url, но в обработчике он не пописан) -> event_id: UUID
```python
@app.post('/task/{task_id}')
def get_event(task_id:UUID, task_in: TaskIn, public: boolean)
	...
Условный пример сигнатуры:
task_id - путь
task_in - тело
public - query-параметр
```
Таким образом, <mark style="color:#e1d123ff">если аргумент сигнатуры не встречается ни в одном из трех этих мест</mark> - <mark style="color:#f03d4fff">endpoint возвращает 422</mark>, то же самое случится, <mark style="color:#f03d4fff">если вынести в сигнатуру получение внешнего объекта</mark>.
 Чтобы можно было записать в сигнатуру получение внешнего объекта, например соединения с базой - существует <mark style="color:#e1d123ff">Depends</mark>, который указывает на зависимость, а сами зависимости вызываются fastapi. Как правило, зависимости выносят в отдельный файл зависимостей - <mark style="color:#e1d123ff">dependencies.py</mark>
 Вся система работает как pytest и фикстуры.
 - <mark style="color:#e1d123ff">Depends</mark> принимает <mark style="color:#ff80a6ff">функцию</mark> и отдает ее результат(<mark style="color:#ff80a6ff">yield/return</mark>) в <mark style="color:#b48ead">endpoint</mark>
 - После того, как <mark style="color:#b48ead">endpoint</mark> заканчивает работу, fastapi возвращается к <mark style="color:#ff80a6ff">функции</mark> и доводит ее до конца, как и pytest с фикстурами. Таким образом обеспечивается закрытие файлов\соединений после работы эндпоинта

<mark style="color:#e1d123ff">dependencies.py</mark> - файл зависимостей рядом с роутами
```python
from config import engine
from sqlalchemy.orm import Session

def db_session():
	with Session(engine) as session:
		yield session
```

 main.py, routes.py или любые файлы с эндпоинтами
 ```python
from fastapi import Depends
from dependencies import db_session
...
@router.get('/events/{event_id}')
def get_event(event_id: UUID, session: Session = Depends(db_session)):
	result = db_session.get(Event, event_id)
	... # когда эндпоинт закончится - fastapi вернется к db_session и закончит функцию, что закроет соединение
 ```
# 9. Тестирование API
## <mark style="color:#b48ead">TestClient</mark> - отправка тестовых HTTP-запросов без запуска сервера
### Определение и пример использования
Тест-клиент - виртуальный симулятор браузера внутри кода, который умеет отправлять запросы приложению и принимать ответы без запуска реального сервера, в обход сетевого уровня.
- Запросы проходят внутри Python-процесса без сетевого подключения; вызовы клиента синхронные, await не нужен. Для асинхронных тестов есть AsyncClient.
- Каждый вызов обрабатывается изолировано
- Fastapi позволяет подменять зависимости(Depends), например, для проверки записи в БД используя тестовую бд, а не рабочую
```python
from fastapi.testclient import TestClient
from main import app #все импорты выполняются = приложение загружено

client = TestClient(app)#создаем объект, способный отправлять приложению тестовый запрос

# Формируем запрос POST, который передается напрямую внутри python-процесса, без сетевого подключения
responce = client.post('/inventory/999/reserve&quantity=1')
#fastapi обработал его обычным путем и сормировал ответ 
#response.json() - тело ответа
#response.status_code - только код ответа

assert responce.status_code == 404
```
responce - объект httpx.Responce, объект ответа HTTP
### Основные методы TestClient
- client<mark style="color:#e1d123ff">.get</mark>(<mark style="color:#b48ead">url, *, params=None, ...</mark>) — получить данные из endpoint.
- client<mark style="color:#e1d123ff">.post</mark>(<mark style="color:#b48ead">url, *, data=None, json=None, params=None, ...</mark>) — отправить данные, часто создать запись.
- client<mark style="color:#e1d123ff">.put</mark>(<mark style="color:#b48ead">url, *, data=None, json=None, params=None, ...</mark>) — заменить данные ресурса целиком.
- client<mark style="color:#e1d123ff">.patch</mark>(<mark style="color:#b48ead">url, *, data=None, json=None, params=None, ...</mark>) — изменить часть данных ресурса.
- client<mark style="color:#e1d123ff">.delete</mark>(<mark style="color:#b48ead">url, *, params=None, ...</mark>) — удалить ресурс.
### client<mark style="color:#e1d123ff">.post</mark>(<mark style="color:#b48ead">url, *, data=None, json=None, params=None, ...</mark>) — путь запроса и тело
- <mark style="color:#b48ead">url</mark> — путь к endpoint, например /items или /items/42.
- <mark style="color:#b48ead">params</mark> — параметры URL после ?; передаются словарём и подходят, например, для фильтра или количества.
```python
client.get("/items", params={"limit": 10})
```
- <mark style="color:#b48ead">data</mark> — поля формы. Endpoint FastAPI принимает их через параметр Form.
```python
client.post("/login", data={"username": "alice", "password": "secret"})
```
- <mark style="color:#b48ead">json</mark> — <mark style="color:#a3be8c">Python-объект</mark>, например словарь. Клиент преобразует его в <mark style="color:#e1d123ff">JSON-тело</mark> запроса; endpoint FastAPI принимает его как тело запроса, часто через Pydantic-модель.
```python
client.post("/items", json={"name": "Book", "price": 10})
```

Для client<mark style="color:#e1d123ff">.post</mark>(), client<mark style="color:#e1d123ff">.put</mark>() и client<mark style="color:#e1d123ff">.patch</mark>() тело можно передать через <mark style="color:#b48ead">data</mark> или <mark style="color:#b48ead">json</mark> — по тому, что ожидает endpoint.
###  Объект ответа - <mark style="color:#e1d123ff">HTTPX Responce</mark>
#### Цепочка обработки от проверки endpoint до получения ответа
```python
response = client.post('/events', json=event)
```
1. `client.post()` отправляет HTTP POST-запрос приложению.
2. FastAPI запускает соответствующий endpoint.
3. Endpoint выполняет `return`.
4. FastAPI формирует из результата HTTP-ответ: статус, заголовки и тело.
5. `TestClient` получает этот ответ и возвращает объект `httpx.Response`.
#### <mark style="color:#b48ead">Атрибуты</mark> Responce
%% col-start %%

%% col-break:19,b:secondary %%

- .<mark style="color:#b48ead">status_code</mark>
- .<mark style="color:#b48ead">reason_phrase</mark>	
- .<mark style="color:#b48ead">headers</mark>
- .<mark style="color:#b48ead">text</mark>
- .<mark style="color:#b48ead">content</mark>		
- .<mark style="color:#b48ead">encoding</mark>	
- .<mark style="color:#b48ead">url</mark>	
- .<mark style="color:#b48ead">request</mark>	
- .<mark style="color:#b48ead">cookies</mark>
- .<mark style="color:#b48ead">history</mark>
- .<mark style="color:#b48ead">elapsed</mark>

%% col-break:23,b:secondary %%

- int	
- str	
- Headers
- str
- bytes	
- str	
- URL	
- Request	
- Cookies	
- list
- timedelta

%% col-break:58,b:secondary %%

- HTTP-код: 200, 201, 404, 500
- Текст статуса: Created, Not Found
- Headers	Заголовки ответа
- Тело ответа в виде текста
- Тело ответа в виде байтов
- Кодировка текста
- URL запроса
- Объект исходного запроса
- Cookies ответа
- Предыдущие ответы при перенаправлениях
- Время обработки запроса

%% col-end %%
####  <mark style="color:#e1d123ff">Методы</mark> Responce
| Метод                 | Возвращает                | Назначение                      |
| --------------------- | ------------------------- | ------------------------------- |
| `.json()`             | Python-объект             | Разбирает JSON из тела ответа   |
| `.raise_for_status()` | `Response` или исключение | Проверяет HTTP-статус           |
| `.read()`             | `bytes`                   | Читает тело ответа              |
| `.iter_bytes()`       | Итератор                  | Читает тело порциями в байтах   |
| `.iter_text()`        | Итератор                  | Читает тело порциями как текст  |
| `.iter_lines()`       | Итератор                  | Читает тело построчно           |
| `.iter_raw()`         | Итератор                  | Читает исходные байтовые данные |
| `.close()`            | `None`                    | Закрывает поток ответа          |
#### Метод response<mark style="color:#e1d123ff">.json()</mark> - словарь, не содержащий объекты, которые в response отдавал endpoint
<mark style="color:#ff80a6ff">json ответа</mark> - не объект ORM, а именно ответ обработчика, <mark style="color:#ff80a6ff">который лежит в return метода обработчика</mark>
<mark style="color:#a3be8c">json() разбирает JSON и возвращает Python-словарь.</mark>
<mark style="color:#e1d123ff">Именно поэтому через response.json()['event_id'] можно получить идентификатор события</mark>
```python
response.status_code
# 201

response.reason_phrase
# 'Created'

response.text # строка
# '{"event_id":"a12b34cd-1234-5678-9012-123456789abc"}'

response.content #байтовый литерал
# b'{"event_id":"a12b34cd-1234-5678-9012-123456789abc"}'

response.json() # словарь
# {'event_id': 'a12b34cd-1234-5678-9012-123456789abc'} 
```
## Подмена зависимостей Depends с помощью app.dependency_overrides
У объекта приложения есть специальный словарь <mark style="color:#e1d123ff">dependency_overrides</mark>.
Когда fastapi встречается с аргументом, который получает <mark style="color:#b48ead">функцию</mark> из <mark style="color:#ff80a6ff">Depends</mark>, fastapi сначала сверяется с этим словарем, чтобы найти в нём <mark style="color:#b48ead">эту же функцию</mark> и если находит соответствующую запись, <mark style="color:#d08770">отдает в endpoint результат работы функции-значения записи</mark>, хотя при обычной работе он получил бы результат работы функции-ключа.
- Пока значение есть в словаре - приложение <mark style="color:#f03d4fff">не</mark> работает стандартным путем, поэтому <mark style="color:#f03d4fff">нужно гарантировать удаление ключа из dependency_overrides</mark> 
-  <mark style="color:#f03d4fff">Depends принимает вызываемую функцию!</mark> Поэтому нельзя подменить ее обычным значением. Нужно обеспечить вызываемую функцию, при необходимости обернуть объект в функцию
```python
# импорт зависимости под алиасом. Важен сам объект, поэтому новое имя не влияет
from dependencies import db_session as app_db_session # нужно заменить чтобы не было конфликта. как альтернатива - использовать name= в аргументах фикстуры db_session, чтобы фикстура могла обращаться и по алиасу в тестах

# Называем тестовую функцию, чтобы pytest ее распознал и подставил фикстуру
def test_event_create(db_session): #db_session - имя для фикстуры. не требует импорта - будет подставлено при запуске тестов
	# не следует называть внутренню функцию test_* или *_test, иначе будет воспринято как отдельный тест
	def _test_db_session(): -- !ОБОРАЧИВАЕМ ОБЪЕКТ В ФУНКЦИЮ ДЛЯ ПОДМЕНЫ!
		return db_session  # поскольку Depends, как и фикстуры, требует вызываемую функцию

	app.dependency_overrides[app_db_session] = test_db_session
# теперь в словаре только {app_db_session: test_db_session}
# когда приложение попытается обратиться к функции в словаре, fastapi перенаправит в функцию из значения, пока есть запись
# поскольку python работает с сылками, имя не имеет значения, если это тот же объект 
	try:
	# работа с тест клиентом 
		...
	finally:
		app.dependency_overrides.pop(app_db_session, None) -- !!обязательно вернуть как было!!

```

## Ловушки проверки и валидации различных сущностей  (дата, ORM и др.)
### Множественные <mark style="color:#ff80a6ff">преобразования</mark> <mark style="color:#a3be8c">datetime</mark> во время теста - от фикстуры к базе и обратно к тестовой функции
datetime легко преобразуется из <mark style="color:#e1d123ff">строки</mark> в <mark style="color:#b48ead">объект python</mark> и дальше в <mark style="color:#d08770">объект postgresql</mark>. 
- Каждое преобразование может немного изменить текстовое представление, поэтому в тестах <mark style="color:#f03d4fff">следует сравнивать не строковое представление, а объекты</mark> времени из источника - <mark style="color:#b48ead">исходный объект из фикстуры</mark> и <mark style="color:#ff80a6ff">объект прошедший через базу данных</mark>
```python
# внутри фикстуры event 
return { ... 'occurred_at': datetime.now(tz=timezone(timedelta(hours=-2))).isoformat(), ...}

#внутри модели - объект datetime, в бд преобразуется как timestamptz. 
#ВАЖНО! без DateTime(timezone=True) зона будет сброшена и это приведет к 
occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

# внутри теста
assert response_out.occurred_at == datetime.fromisoformat(event["occurred_at"])
```

- <mark style="color:#f03d4fff">Тип столбца в БД не изменится при изменении модели!!</mark> Чтобы изменить тип в самой бд, нужно сгенерировать ревизию поверх изменения и применить ревизию к бд.
Если в таблице были naive-даты, то при добавлении столбцам типа <mark style="color:#b48ead">sqlalchemy.DateTime(timezone=True)</mark>, БД автоматически добавит значениям часовой пояс, однако это будет <mark style="color:#ff80a6ff">пояс сессии соединения</mark> (<mark style="color:#e1d123ff">show time zone;</mark>)
Если в базу были добавлены данные с другим часовым поясом - момент времени изменится и будет отличаться от того, который был на входе.
- Временные метки в БД хранятся <mark style="color:#f03d4fff">не с тем поясом, с которым попали в БД</mark> а <mark style="color:#f03d4fff">переводятся в пояс самой БД</mark>. Это следует из предыдущего пункта

## Негативные сценарии
# 10. Интеграция
## Связь с Python
## Связь с SQL и PostgreSQL
## Связь с Git и рабочим проектом
