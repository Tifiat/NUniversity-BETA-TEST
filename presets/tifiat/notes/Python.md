# Установка и настройка Python

## Основные команды Python в консоли
```python
Структура ->    python [ключи Python] (файл.py | -m модуль | -c "код") [аргументы и флаги программы]

python - текущий интерпретатор. py - лаунчер, выбирающий пайтон по умолчанию и передающий запуск

py --list или py -0                    показать найденные установленные версии
py --list-path или py -0p              все установленные системные версии и их пути. Текущий будет подсвечен звездочкой 
					                   Венв появится с полным путем, но без версии, версию можно узнать отдельно через --version
py -3.13                               Запустить конкретную установленную версию
py -3.11 файл.py                       Выполнить файл выбранной версией
py -h                                  Справка лаунчера
	 

python --version или -V     # версия Python
python --help и python -m [имя модуля] --help   -> справка для команд модуля или самого пайтон
python               # интерактивная консоль Python
python file.py       # запуск файла
python -m module     # -m означает запуск модуля
python -c "code"     # -с означает запуск разового короткого кода
deactivate           выйти из текущего активированного венв

Примеры модулей для запуска через python -m:
venv                Создает виртуальное окружение
pip                 Управлять пакетами выбранного python (пакетный менеджер как apt, pacman и тд)
ensurepip           Восстановить или подключить пип
site                Посмотреть пути установки пакетов
unittest            Запустить тесты стандартной библиотеки
json.tool           Проверить и отформатировать джсон
любой сторонний пакет, например python -m uvicorn

команды pip (python -m pip [команда] --флаг)
install [пакет]             Установить пакет в текущее окружение. -U или --upgrade для обновления существующего
install ["пакет>=2,<3"]     Установить пакет с ограничением версии( в примере больше или равно 2 версии, но меньше 3 версии). -U --upgrade работают 
install -r [файл]           Установить зависимости из файла. -r дает доступ к файлу
instal [путь/'имя @ git+https//:...']     Установить пакет из локальных исходников, или скачать исходники из гитхаб и установить из них.
install -e [путь/'имя @ git+https//:...'] Использовать пакет из пути или из гит. В случае с гит пакет скачается в локальную папку. 
							e = editable, изменения подхватываются, ведь пакет не копируется в текущее окружение, а используется извне   
							python -m pip install -e "ИмяПакета @ git+https://адрес/репозитория.git" или e "C:\путь\к\пакету"
uninstall [пакет]           Удалить пакет из текущего окружения
list                        Список установленных пакетов
show [пакет]                Показать информацию об установленном пакете
freeze                      Показать точную версию установленных пакетов(снимок окружения)
check                       Проверяет совместимость зависимостей
```
## Скачивание интерпретатора
Интерпретатор - программа запускающая код, по сути сам python. 
Интерпретатором по умолчанию, который вызывается при команде python всегда будет тот,  который стоит первым в PATH
```python
1. Проверить установлен пайтон вообще или нет. Если он занесет в файл PATH - к нему можно обратиться из любого места системы через консоль вин
python --version 
Если несколько интерпретаторов в системе - между ними можно переключаться, запускается последний выбраный. Если пайтона нет в системе - то его вызов не сработает

2. Скачивание и установка любой нужной версии с python.org или мс стора. Можно сразу несколько разных - позже можно переключаться.
Убедиться, что интерпретатор добавлен в PATH, иначе к нему нельзя будет обратиться в консоли или ИДЕ не будет видеть конкретную версию в выборе интерпретаторов

В линукс можно подключиться к нужному компьютеру сети, залогиниться и подключиться к системе.
затем через имеющийся менеджер(apt, pacman и тд) установить пайтон, и менеджер пип

sudo apt update
sudo apt install -y python3-full python3-pip python3-pip-whl git
```
## Создание виртуального окружения (venv) - отдельной папки для проекта и его зависимостей
```python
Виртуальное окружение, virtual evironment, venv - обычно внутри папки проекта:
отдельная папка для настроек и установленных библиотек отдельно для проекта(может быть несколько в проекте)
Чтобы не засорять текущий системный пайтон(версия пайтона в отдельной папке - в нее можно заранее установить библиотеки, чтобы не доустанавливать в виртуальные окружения) -
обычно все зависимости устанавливают отдельно в виртуальное окружение

1. В консоли выбрать нужную папку
	dir - вывести список файлов и папок в текущей директории
	mkdir - создать новую папку. можно сразу структурой
	cd <имя папки> - сменить текущую папку

	с помощью этого можно попасть в нужную папку в системе, чтобы создать виртуальное окружение
2. Создать окружение.
	python -m venv .venv #или произвольное имя виртуального окружения - не принято)
	.venv может быть любым названием, сама точка просто принятый формат. Если будет использоваться несколько версий пайтон, можно удобно назвать окружения
	.v314 | venv314 | .venv14 и как угодно
	
	Соответственно для создания окружения другой версии, версия должна быть скачана, ее можно вызвать через лаунчер и обратиться также как к системному пайтону
	py -3.10 -m venv .venv310

```
## Активация окружения
Команды python для каждой отдельной консоли будут обращаться именно к активированному окружению в текущей консоли, либо к системному

<mark style="color:#d08770">Таким образом, при запуске нового окна консоли недостаточно просто попасть в папку проекта - нужно активировать конкретный пайтон для конкретного окна!</mark>
```python
Активация сокращает обращение к питону. Можно также просто запустить конкретный питон и работать из под его консоли.

Текущее окно воспринимает любую команду python как обращение к системному пайтону.
Можно изменить привязку, запустив скрипт Activate.ps1

cd в нужную папку, затем
PS E:\test> .venv\Scripts\Activate.ps1
(.lox) PS E:\test> python

В ЛИНУКС ТЕРМИНАЛЕ

source .venv\Scripts\Activate.ps1

# откроется тот же E:\test\.lox\Scripts\python.exe
	В активированном окружении:
	python app.py
	python -m pip install requests
	pytest

	вместо:
	.\.lox\Scripts\python.exe app.py
	.\.lox\Scripts\python.exe -m pip install requests
	.\.lox\Scripts\pytest.exe

(Политика запуска пс1 скриптов в системе меняется на разрешенную так
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser)
```

## pyproject.toml - общий файл настроек проекта, который читают некоторые инструменты
- **Для того, чтобы программа-билдер, который превращает проект в архив для публикации в pip могла получить название проекта, зависимости и  другие настройки**
- **Для того, чтобы другие инструменты, которые управляют проектом, могли получать сведения и настройки**


# 1. Основа языка
## Переменные и типы - в python нет переменных (это ссылки)
### Переменные - ссылки
```python
s = '1234'
t = s # t теперь ссылается на тот же объект, что и s
s = '!123' #ссылается на новый объект, однако t все еще на прежний

s == '!123'
t == '1234'
``` 
### Базовые типы
- <mark style="color:#e1d123ff">int</mark> — ограничение только памятью компьютера, все целые числа
- <mark style="color:#e1d123ff">bool</mark> — True или False
- <mark style="color:#e1d123ff">None</mark> — отсутствие значения. В условиях считается False
### <mark style="color:#e1d123ff">float</mark> — числа с точкой
Из-за особенностей работы двоичных вычислений процессора и десятичных дробей,  float не точен в некоторых вычислениях, например
```python
0.1 + 0.2 == 0.30000000000000004

Округление через .Xf где X - знаки после точки
>>> s = 0.1 + 0.7 
>>> print(s) 0.7999999999999999

>>> s = 0.1 + 0.7 >>> 
print(f'{s:.2f}') 0.80
```
Для точных значений, как и в SQL используется decimal, в python он представлен классом
```python
from decimal import Decimal, getcontext, localcontext

# Глобальное изменение точности
getcontext().prec = 6
print(Decimal("1") / Decimal("3"))  # 0.333333

# Временное изменение точности внутри блока with
with localcontext() as ctx:
    ctx.prec = 10
    print(Decimal("1") / Decimal("3"))  # 0.3333333333

```
### <mark style="color:#e1d123ff">str</mark> — Строки
#### Как не стоит работать со строками
При итерации строк и добавлении значения, или подобных манипуляциях, лучше хранить промежуточный результат не в строках, а в списках или других структурах, потому что строки могут занимать гораздо больше памяти, что будет влиять при больших строках (содержимое файлов и тд)

%% col-start %%

%% col-break:b:secondary %%

Как НЕ нужно делать
```python
output = ''  # строка для хранения
for char in word.strip():  
    if char in 'aoiue':  
        output += f'ub{char}' #з аписываем в строку в цикле
    else:  
        output += char

print(output) # popi -> pubopubi
```

%% col-break:b:secondary %%

Как лучше делать
```python
output = []  
for char in word.strip():  
    if char in 'aoiue':  
        output.append(f'ub{char}')  
    else:  
        output.append(char)

print(''.join(output)) # popi -> pubopubi
```

%% col-end %%


#### ОСНОВНЫЕ ПРЕФИКСЫ СТРОК PYTHON
```python
"..." — обычная строка str; Python обрабатывает escape-последовательности вроде \n.
r"..." — тоже str, но обратные косые черты сохраняются для дальнейшей обработки.
	Двойной обратный слеш в обычной строке воспринимается интерпретатором как символ обратного слеша
	r"/d" аналогично "//d"
f"..." — str с подстановкой выражений внутри {}.
b"..." — последовательность байтов bytes, а не текстовая строка str.
u"..." — оставлено для совместимости; в Python 3 не меняет обычную строку.
rf"..." и fr"..." совмещают raw- и f-поведение. В Python 3.14+ появились ещё t-строки для отдельного механизма шаблонов;
```
#### Escape-последовательности
```python

ОСНОВНЫЕ ESCAPE-ПОСЛЕДОВАТЕЛЬНОСТИ
\n	перевод строки
\t	горизонтальная табуляция
\\	символ обратной косой черты \
\' и \"	кавычка и двойная кавычка внутри строки
\r	возвращает курсор в начало текущей строки, не переходя на новую. в терминале это позволит обновлять прогресс на одной строке
\b	возврат на один символ назад. не стирает, но следующий напечаанный символ может его затереть. также можно использовать для лоудеров в терминале
\f, \v, \a	перевод страницы, вертикальная табуляция, сигнал
\xhh	символ по двум шестнадцатеричным цифрам
\ooo	символ по восьмеричному коду
\uXXXX, \UXXXXXXXX	символ Unicode по 4 или 8 шестнадцатеричным цифрам
\N{name}	символ Unicode по имени
``` 
#### Сравнение строк и проверка через оператор <mark style="color:#ff80a6ff">in</mark>

```python
"Zebra" < "apple"  # True: строки сравниваются посимвольно
"apple" < "zebra"  # True

"backend" in "python backend"  # True
"java" in "python backend"     # False
```

- Сравнение строк идёт слева направо по символам. Регистр учитывается.
- <mark style="color:#ff80a6ff">in</mark> проверяет, входит ли фрагмент в строку, и возвращает <mark style="color:#b48ead">bool</mark>.

#### Индексы, срезы и неизменяемость строки

```python
text = "backend"

text[0]     # 'b' — первый символ
text[-1]    # 'd' — последний символ
text[2:4]   # 'ck'
text[4:]    # 'end'
text[::-1]  # 'dnekcab'

# Строка неизменяема:
# text[0] = "B"  # TypeError
text = "B" + text[1:]  # создаётся новая строка
```

#### Методы строк
- Строковые методы <mark style="color:#f03d4fff">не изменяют исходную строку</mark>: обычно они возвращают новую строку. Методы проверки возвращают <mark style="color:#b48ead">bool</mark>, поиска — индекс или количество.
##### Очистка пробелов по краям
```python
text = "  Python  "

text.strip()   # 'Python'
text.lstrip()  # 'Python  '
text.rstrip()  # '  Python'

"abexampleba".strip("ab")  # 'example'
```

- <mark style="color:#e1d123ff">strip</mark>(<mark style="color:#b48ead">chars=None</mark>) удаляет по краям пробельные символы; с <mark style="color:#b48ead">chars</mark> удаляет любые символы из указанного набора.
- <mark style="color:#e1d123ff">lstrip</mark>(<mark style="color:#b48ead">chars=None</mark>) удаляет слева, <mark style="color:#e1d123ff">rstrip</mark>(<mark style="color:#b48ead">chars=None</mark>) — справа.
- <mark style="color:#b48ead">chars</mark> — набор символов, а не цельная подстрока: <mark style="color:#e1d123ff">strip</mark>() убирает символы из него по одному, пока они стоят у края.

##### Разделение и соединение строк
```python
text = " one   two   three "
text.split()  # ['one', 'two', 'three']

"one,two,three".split(",", 1)  # ['one', 'two,three']
"a,,b,".split(",")             # ['a', '', 'b', '']

lines = """first
second
"""
lines.splitlines()  # ['first', 'second']

parts = ["Python", "SQL"]
" + ".join(parts)  # 'Python + SQL'
"".join(parts)     # 'PythonSQL'

key, separator, value = "name=Ann=admin".partition("=")
# key == 'name', separator == '=', value == 'Ann=admin'
```

- <mark style="color:#e1d123ff">split</mark>(<mark style="color:#b48ead">sep=None, maxsplit=-1</mark>) разделяет строку и возвращает список.
  - Без <mark style="color:#b48ead">sep</mark> пробелы и переводы строк схлопываются.
  - С явным <mark style="color:#b48ead">sep</mark> пустые части между соседними разделителями сохраняются.
  - <mark style="color:#b48ead">maxsplit</mark> ограничивает число разделений.
- <mark style="color:#e1d123ff">rsplit</mark>(<mark style="color:#b48ead">sep=None, maxsplit=-1</mark>) разделяет справа; удобно, если ограничено число разделений.
- <mark style="color:#e1d123ff">splitlines</mark>(<mark style="color:#b48ead">keepends=False</mark>) делит текст по переводам строк; с <mark style="color:#b48ead">keepends=True</mark> оставляет их в частях.
- Разделитель записывается слева от точки: <mark style="color:#e1d123ff">join</mark>(<mark style="color:#b48ead">iterable</mark>) соединяет строки этим разделителем. Все элементы должны быть строками, иначе будет <mark style="color:#f03d4fff">TypeError</mark>.
- <mark style="color:#e1d123ff">partition</mark>(<mark style="color:#b48ead">sep</mark>) делит строку по первому разделителю и возвращает три части: до разделителя, сам разделитель и остаток строки.
- <mark style="color:#e1d123ff">rpartition</mark>(<mark style="color:#b48ead">sep</mark>) делит по последнему разделителю справа.
- Если разделителя нет, <mark style="color:#e1d123ff">partition</mark>() возвращает исходную строку и две пустые строки; <mark style="color:#e1d123ff">rpartition</mark>() — две пустые строки и исходную.

##### Поиск фрагмента и проверка начала или конца

```python
text = "habib habib"

"abi" in text          # True
text.find("abi")        # 1 — индекс первого совпадения
text.find("java")       # -1 — совпадения нет
text.index("abi")       # 1
text.count("b")         # 4 — считает неперекрывающиеся совпадения

filename = "server.error.log"
filename.startswith(("server", "client"))  # True
filename.endswith((".log", ".txt"))        # True
```

- <mark style="color:#e1d123ff">find</mark>(<mark style="color:#b48ead">sub</mark>) возвращает индекс первого совпадения или <mark style="color:#b48ead">-1</mark>, если его нет.
- <mark style="color:#e1d123ff">index</mark>(<mark style="color:#b48ead">sub</mark>) ищет так же, но при отсутствии подстроки вызывает <mark style="color:#f03d4fff">ValueError</mark>.
- <mark style="color:#e1d123ff">count</mark>(<mark style="color:#b48ead">sub</mark>) возвращает число неперекрывающихся вхождений. Методы поиска принимают необязательные границы <mark style="color:#b48ead">start</mark> и <mark style="color:#b48ead">end</mark>.
- <mark style="color:#e1d123ff">startswith</mark>(<mark style="color:#b48ead">prefix</mark>) и <mark style="color:#e1d123ff">endswith</mark>(<mark style="color:#b48ead">suffix</mark>) проверяют начало и конец строки, чувствительны к регистру. Можно передать кортеж вариантов; также принимают границы поиска <mark style="color:#b48ead">start</mark> и <mark style="color:#b48ead">end</mark>.

##### Замена и удаление части строки

```python
text = "one two two"

text.replace("two", "three")     # 'one three three'
text.replace("two", "three", 1)  # заменится только первое вхождение

"report.csv".removesuffix(".csv")  # 'report'
"test_report".removeprefix("test_")  # 'report'
```

- <mark style="color:#e1d123ff">replace</mark>(<mark style="color:#b48ead">old, new, count=-1</mark>) возвращает строку с заменами. <mark style="color:#b48ead">count</mark> ограничивает их количество.
- <mark style="color:#e1d123ff">removeprefix</mark>(<mark style="color:#b48ead">prefix</mark>) и <mark style="color:#e1d123ff">removesuffix</mark>(<mark style="color:#b48ead">suffix</mark>) удаляют точную подстроку в начале или конце. Доступны с Python 3.9.

##### Изменение регистра

```python
text = "hello PYTHON"

text.lower()      # 'hello python'
text.upper()      # 'HELLO PYTHON'
text.capitalize() # 'Hello python'
text.title()      # 'Hello Python'
text.swapcase()   # 'HELLO python'
"Straße".casefold() == "STRASSE".casefold()  # True
```

- <mark style="color:#e1d123ff">lower</mark>() и <mark style="color:#e1d123ff">upper</mark>() меняют регистр всех букв.
- <mark style="color:#e1d123ff">capitalize</mark>() делает заглавной первую букву строки, остальные переводит в нижний регистр.
- <mark style="color:#e1d123ff">title</mark>() делает заглавной первую букву каждого слова.
- <mark style="color:#e1d123ff">swapcase</mark>() меняет регистр на противоположный.
- <mark style="color:#e1d123ff">casefold</mark>() подходит для сравнения строк без учёта регистра, в том числе некоторых букв, которые <mark style="color:#e1d123ff">lower</mark>() не сводит к одной форме.

##### Проверка состава строки
```python
"Python".isalpha()    # True
"Python3".isalnum()   # True
"123".isdecimal()     # True
"²".isdecimal()       # False
"²".isdigit()         # True
"⅕".isnumeric()       # True
" \t".isspace()       # True
"".isalpha()          # False
"name_1".isidentifier()  # True
```
- <mark style="color:#e1d123ff">isalpha</mark>(), <mark style="color:#e1d123ff">isalnum</mark>(), <mark style="color:#e1d123ff">isdecimal</mark>(), <mark style="color:#e1d123ff">isdigit</mark>(), <mark style="color:#e1d123ff">isnumeric</mark>(), <mark style="color:#e1d123ff">isspace</mark>(), <mark style="color:#e1d123ff">islower</mark>(), <mark style="color:#e1d123ff">isupper</mark>(), <mark style="color:#e1d123ff">istitle</mark>(), <mark style="color:#e1d123ff">isidentifier</mark>() возвращают <mark style="color:#b48ead">bool</mark>.
- Проверяется вся строка целиком; пустая строка для этих проверок даёт <mark style="color:#b48ead">False</mark>.
- <mark style="color:#e1d123ff">isdecimal</mark>() проверяет обычные десятичные цифры; <mark style="color:#e1d123ff">isdigit</mark>() принимает ещё некоторые цифры вроде <mark style="color:#a3be8c">²</mark>; <mark style="color:#e1d123ff">isnumeric</mark>() также принимает числовые символы вроде <mark style="color:#a3be8c">⅕</mark>.
- <mark style="color:#e1d123ff">isidentifier</mark>() проверяет, подходит ли строка под правила имени переменной. Зарезервированное слово вроде <mark style="color:#a3be8c">class</mark> тоже проходит эту проверку.
##### Форматирование: text.<mark style="color:#e1d123ff">format</mark>(<mark style="color:#b48ead">\*args, \*\*kwargs</mark>) и f-строки
```python
name = "Ann"
count = 3
price = 12.5

"Привет, {}!".format(name)  # 'Привет, Ann!'
"{name}: {count}".format(name=name, count=count)  # 'Ann: 3'
"Цена: {:.2f}".format(price)  # 'Цена: 12.50'

f"{name}: {count}"  # то же можно записать через f-строку
```

- <mark style="color:#e1d123ff">format</mark>(<mark style="color:#b48ead">args, kwargs</mark>) подставляет позиционные значения по порядку, а именованные — по имени.
- После <mark style="color:#b48ead">:</mark> задаётся вид значения: например, <mark style="color:#b48ead">.2f</mark> оставляет две цифры после точки.
- В f-строке выражения сразу пишутся в <mark style="color:#b48ead">{}</mark>; для нового кода обычно удобнее использовать её.

##### Выравнивание и заполнение строки

```python
"cat".center(7, "-")  # '--cat--'
"cat".ljust(6, ".")   # 'cat...'
"cat".rjust(6, ".")   # '...cat'
"42".zfill(5)         # '00042'
```

- <mark style="color:#e1d123ff">center</mark>(<mark style="color:#b48ead">width, fillchar=" "</mark>) выравнивает по центру.
- <mark style="color:#e1d123ff">ljust</mark>(<mark style="color:#b48ead">width, fillchar=" "</mark>) и <mark style="color:#e1d123ff">rjust</mark>(<mark style="color:#b48ead">width, fillchar=" "</mark>) выравнивают влево или вправо.
- <mark style="color:#e1d123ff">zfill</mark>(<mark style="color:#b48ead">width</mark>) дополняет строку нулями слева.

### Идентификаторы: правила именования переменных
Идентификатор - допустимое имя переменной, функции, класса и некоторых других объектов Python.
- Имя <mark style="color:#a3be8c">может начинаться с буквы или _</mark>
-  Со второго символа допустимы буквы, цифры и _
- <mark style="color:#e1d123ff">Python поддерживает</mark> многие Unicode-символы, в т.ч. <mark style="color:#e1d123ff">кириллицу.</mark>
- Зарезервированные (ключевые) слова вроде <mark style="color:#ff80a6ff">def, class, return и др. использовать нельзя</mark>
- Имена системных методов использовать можно, но они перегружаются в соответствии с областью видимости
Таблица <mark style="color:#a3be8c">допустимых</mark> и <mark style="color:#f03d4fff">недопустимых</mark> имен

| Пример                                       | Причина                  |
| -------------------------------------------- | ------------------------ |
| <mark style="color:#a3be8c">name</mark>      | Начинается с буквы       |
| <mark style="color:#a3be8c">_</mark>         | Подчёркивание допустимо  |
| <mark style="color:#a3be8c">_name</mark>     | Подчёркивание в начале   |
| <mark style="color:#a3be8c">name2</mark>     | Цифра не первая          |
| <mark style="color:#f03d4fff">2name</mark>   | Начинается с цифры       |
| <mark style="color:#f03d4fff">my-name</mark> | `-` — оператор вычитания |
| <mark style="color:#f03d4fff">my name</mark> | Пробел недопустим        |
| <mark style="color:#f03d4fff">@name</mark>   | Недопустимый символ      |
| <mark style="color:#f03d4fff">class</mark>   | Зарезервированное слово  |
| <mark style="color:#a3be8c">имя</mark>       | Unicode-буквы допустимы  |
Как проверяется валидность имени

%% col-start %%

%% col-break:b:secondary %%

Проверка идентификатора - <mark style="color:#f03d4fff">принимает ключевые слова за валидные</mark>
_____________
```python
"my_var".isidentifier()  # True
"яРусский".isidentifier()  # True
"2name".isidentifier()   # False
"class".isidentifier()   # True
```

%% col-break:b:secondary %%

Дополнительная проверка на принадлежность ключевому слову
_____________
```python
import keyword

name = "class"

valid = name.isidentifier() and not keyword.iskeyword(name)
print(valid)  # False
```

%% col-end %%


### <mark style="color:#e1d123ff">:=</mark> Моржовый оператор (Assignment Expression/ walrus operator) 

%% col-start %%

%% col-break:b:yellow-soft %%

Синтаксис
<mark style="color:#e1d123ff">(variable := expression)</mark> <mark style="color:#81a1c1">группировка обязательна</mark>

Применение:
- Присваивание внутри условий if и while
- Объявление переменной внутри list comprehensions
- Сохранение результата внутри выражения

%% col-end %%

Иногда нужно создать переменную только чтобы обозначить имя для выражения.
Оператор <mark style="color:#e1d123ff">:=</mark> позволяет сократить такую запись, <mark style="color:#ff80a6ff">вернув значение переменной сразу после создания и присвоения значения</mark>
При обычном присваивании выражение <mark style="color:#81a1c1">(variable = expression)</mark> ничего не возвращает, а значит и объекта для дальнейшей операции нет


%% col-start %%

%% col-break:20,b:secondary %%

Создание перед выражением
```python
def add(item):
	items = []
	items.append(item)
```

%% col-break:29,b:green-soft %%

Создание посреди выражения
```python
def add(item):
	(items := []).append(item)
```

%% col-break:32,b:red-soft %%

<mark style="color:#f03d4fff">Не компилируется</mark>
```python
def add(item):
	(items = []).append(item)

# как и None.append(...) -  не с чем взаимодействовать
```

%% col-break:19,b:red-soft %%

<mark style="color:#f03d4fff">Так всё равно нельзя</mark> 
```python
def add(item, items := []):
	items.append(item)
```

%% col-end %%
Моржовый оператор лишь возвращает значение после присвоение, синтаксически позволяя сократить код, но не отменяет нюансов работы компилятора - создание mutable при объявлении функции все равно создаст mutable вне функции, то есть все еще будет один и тот же список\словарь\тд для каждого отдельного вызова функции. 

где еще используется

%% col-start %%

%% col-break:b:secondary %%

```python
value = 10

if value > 5:
    print(value)

```

%% col-break:b:secondary %%

```python
if (value := 10) > 5:
    print(value)  # 10

Вместо числа 10 будет, например, результат работы функции, ввод пользователя или рандомное число
```

%% col-end %%

Чаще всего это используется для <mark style="color:#b48ead">цикла while</mark> чтобы удобнее обозначить условие выхода из цикла

%% col-start %%

%% col-break:b:secondary %%

```python
while (line := file.readline()) != "":
    process(line)
# Каждый проход будет сравниваться 




_______________________
def guessing_game():  
    random_int = random.randint(0, 100)  
    guess = None  
    while random_int != guess: # Либо через while True  
        guess = int(input())
		...
```

%% col-break:b:secondary %%

```python
while True:
    line = file.readline()
	#if line == '':
	if not line:
	    break
    process(line)
# Каждый проход будет сравниваться 

_______________
def guessing_game():  
    random_int = random.randint(0, 100)  
    while random_int != (guess:= int(input())):
	...




```

%% col-end %%
## Условия
### `if`, `elif` и `else`
if — выполнить блок, если условие истинно
elif — проверить следующее условие, если предыдущие ложны
else — выполнить блок, если все предыдущие условия ложны
### Тернарный оператор <mark style="color:#a3be8c">x() if</mark> <mark style="color:#b48ead">condition</mark> <mark style="color:#a3be8c">else y()</mark> - короткий if для одного-из-двух
Тернарный оператор — <mark style="color:#81a1c1">короткая запись if/else</mark>, которая выбирает из двух значений и возвращает результат.
Поэтому else обязателен.
<mark style="color:#81a1c1">lox() if age=19 else ne_lox() </mark>
Без else такая запись не работает.

<mark style="color:#d08770">Не используется, если внутри веток требуется несколько действий:</mark>

##  Логические операторы
### and, or, not
```python
and - оба условия истинные одновременно
	True  and True  -> True
	True  and False -> False
	False and False -> False
	возвращает первое falsy значение. если оба truthy то последнее значение
	5 and "ready" -> "ready"
	"" and "ready" -> ""

or - достаточно хоть одного истинного условия
	True or False -> True
	Возвращает первое truthy значение. если все falsy, то последнее из них
	"" or "anon" -> "anon"
	None or 0 -> 0
	поэтому встречается 
	display_name = nickname or username or "anonymous"

not - переворачивает истинность
	if not True -> False

Приоритет операторов not -> and -> or
	a or b and c == a or (b and c)

Короткое замыкание
	проверка не выполняется после первого: 
		ложного значения для and  - user is not None and user.is_active <- ошибки нет ,потому что вторая часть не выполняется если первая уже ложная
		истинного значения для or - is_admin or has_permission
		if payment["requires_2fa"] and not user["two_factor_enabled"]:  
		    return False
		если платеж не требует 2fa, то вторая часть не имеет значение(включена у пользователя или нет)
		если требует - когда у пользователя включена 2фа срабатывает not и происходит True and False -> условие не срабатывает, функция не прерывается.

Длинные требования переводоятся в код через разложение на отдельные факты 
	is_active = user.active
	has_allowed_role = user["role"] in {"admin", "developer"}
	has_verified_email = user.email_verified

	после этого итоговое условие читается лучше
	return is_active and has_allowed_role and has_verified_email
```
### Истинность значений — truthy / falsy
```python
Falsy - считаются ложными 
	False None 0 0.0 "" [] {} () set() - то есть нулевые числа, строки, пустые коллекции, None и сам False

Truthy -  считаются истинными, почти всё остальное
	-1 15 "hello" "False" [0] {"x": None}

таким образом вместо if len(release["artifacts"]) > 0 можно просто
	if release["artifacts"] - здесь же if not будет работать как if ___ == 0
```
## 🟡 `match / case`
### Шаблоны и порядок `case`
```python
условный оператор, выполняется только первый подошедший шаблон case. 
Нельзя свободно писать выражения в case, для шаблонов закреплен свой синтаксис
- Литерал - case 0: case "save" case None -> буквальное сравнение со значением
- Захват - match value: case x - создать имя и привязать к значению. Происходит x = value. Подходит под любое значение, поэтому ставится последним, или вместе с if
- _ - принять всё, но не сохранять, аналог else
- Guard - дополнительное условие case x if x > 0: -> это ==не тернарный оператор== 
- Или - |  - один из нескольких шаблонов, это не OR
-  Шаблон последовательности case [x, y] case(x, y) case [first, second, *rest] 
-  Шаблон словаря case {"type": "damage", "amount": amount} - проверяется:
	есть ли ключ "type" со значением "damage"
	если ли ключ "amount" затем его значение ==сохраняется== в amount 
	остальные ключи можно собрать в **rest, но они не мешают
- Вложенные шаблоны case {"type": "move", "position": [x, y]}: 
- as - сохранить и части и объект case [x,y] as point  - элементы и ссылка на всю последовательность
- Шаблон объекта класса - case Point(x=x, y=y) - подойдет объект класса Point, при этом его артибуты попадут в x и y
Правило порядка - ==сначала ставятся конкретные шаблоны, потом общие== 
```

### Литералы, альтернативы и случай по умолчанию
```python
match command:
	case "start" | "run": ->  | закреплен для match-case как "или". OR здесь просто вызовет ошибку
		print("запускаю")
	case "stop" | "exit":
		print("останавливаю")
	case _: -> case _ буквально аналог обычного else, то есть "случай со всем остальным" 
		print("хз") 
```


### Захват значения вместо сравнения
```python
number = 15
match number:
	case n: -> происходит "захват значения" n = number
		print(n) 
ТО ЕСТЬ БУКВАЛЬНО НОВАЯ ССЫЛКА НА ТОТ ЖЕ ОБЪЕКТ
data = {"Tim": 29}
match data:
	case d:
		print(d is data) -> True
		d["Jul": 27]
print(data) -> {"Tim":29, "Jul":27}

По этой причине сравнение НЕ следует делать, например так
expected = 10
match value:
	case expected: -> значение из value захватится в НОВУЮ переменную expected, вместо того, чтобы сравнить с существующей переменной 
	case x if x==expected: -> так правильно
	case x==expected -> так ошибка, при чем case True сработает, но x == expected не вычисляется, такого шаблона вообще нет,  ошибка синтаксиса
```
### Словари и вложенные шаблоны
```python
при работе со словарями 
events = [ {"type": "damage", "target": "xiao", "amount": 150}, ... ]
в итераторе, функции и тд
match event["type"]:
	case "damage" if event["amount"] > 0: --> ТАК НЕ ДЕЛАЮТ, ВЫЗОВЕТ ОШИБКУ ПРИ ОТСУТСТВИИ type

ВОТ ТАК ПРИНЯТО 
match event:
	case {
	'type': 'damage'
	'target': target -> создали переменную к которой теперь можно обращаться
	"amount": amount -> то же самое
	} if amount > 0: -> переменная получилазначение ключа, можно сразу проверить по нему
		return f"{target} получил {amount} урона"
```
## 🟢 Циклы
### Переменная цикла и изменение элементов
```python
for local_name in some_object — элементы чего-либо итерируются через локальную переменную

УЛОВКА С ПЕРЕМЕННОЙ 
#list, dict используются для наглядности, в реальном коде это затрет стандартные имена и вызовет ошибки
for i in list:
	i = 123  НЕПРАВИЛЬНО
for key, value in dict:
	value = 123  НЕПРАВИЛЬНО
Подобное не изменит значение, поскольку локальная переменная ссылается на объект
Переприсваивание локальной переменной не изменит объект, на который она ссылается, а изменит саму переменную

соответственно обращаться следует через сам объект
for key, value in dict:
	dict[key] = 123
for index, i in enumerate(list):
	if i == 20 #опционально, если так надо 
		list[index] = 123

либо через индекс этого объекта отдельно
for i in range(len(list)):
	if list[i] == 20:
		list[i] = 123

либо через методы того объекта, на которые ссылается локальная переменная 
for i in list:
	i.append(10) #такое будет работать

for i in range(len(n)):
	n[i] += 1
```

### Поиск объекта в коллекции и ссылка на него

Если нужно найти конкретный объект в коллекции по критериям, а действия провести уже <mark style="color:#f03d4fff">ПОТОМ, ЕСЛИ</mark> такой нашелся - можно сделать так:
1. Создать переменную вне цикла
2. Найти нужный элемент коллекции в цикле и присвоить его внешней переменной. Локальная переменная продолжит итерироваться, но ссылка на нужный объект уже лежит во внешней переменной
3. Производить действия над внешней переменной - это будет менять объект внутри коллекции
Пример:
```python
id_word = [[1, 'a'], [2, 'b'], [3, 'c']]
target = None # вынуждены назвать имя, чтобы проверка if target: do_smth прошла
for obj in id_word:
	if obj[0] == 1:
		target = obj
		break
target[0] = 2 #id_word == [[2, 'a'], [2, 'b'], [3, 'c']]
```

### Флаги при обходе
<mark style="color:#a3be8c">Флаги</mark> - распространенная практика, когда нужно собрать несколько разрозненных фактов в течении итерации, чтобы использовать <mark style="color:#81a1c1">одну ПОЛНУЮ итерацию для гарантии нескольких наблюдений</mark>, а не <mark style="color:#f03d4fff">несколько итераций с ранним выходом</mark>
### `while`, `break` и `continue`
```python
while
break — закончить цикл
continue — пропустить ОСТАВШУЮСЯ итерацию
```

## Функции
### Создание функции, вызов и `return`
```python
def add(left, right): - создать функцию. Пока функцию не вызвали, её тело не выполняется.
	return left + right - немедленно завершить функцию и вернуть значение туда, где её вызвали.
	add(2, 3) - вызов функции; 2 и 3 здесь аргументы.

РАННИЙ RETURN / GUARD CLAUSE
Вместо длинного итогового условия можно сразу завершить функцию,
когда найдено нарушенное требование.
	if invalid_condition:
		return False
```

### Параметры, аргументы и значения по умолчанию
```python
ПАРАМЕТРЫ И АРГУМЕНТЫ
def add(left, right):
	left и right - параметры: локальные имена в определении функции.

add(2, 3)
	2 и 3 - аргументы: конкретные значения при вызове.

ЗНАЧЕНИЯ ПО УМОЛЧАНИЮ
def f(x, a=1, b=2) - параметры без значения по умолчанию должны идти раньше параметров с ним.

Значения по умолчанию создаются один раз при создании функции.
Поэтому изменяемый список или словарь в default-аргументе будет общим между вызовами.

	def add_items(item, items=[]):
		items.append(item)
		return items

	add_items(1) -> [1]
	add_items(2) -> [1, 2]

Обычный безопасный вариант:
	def add_items(item, items=None):
		if items is None:
			items = []
		items.append(item)
		return items

	add_items(1) -> [1]
	add_items(2) -> [2]
```

### Позиционные и именованные аргументы <mark style="color:#e1d123ff">/ и *</mark>
```python
ПОЗИЦИОННЫЕ И ИМЕНОВАННЫЕ АРГУМЕНТЫ
Именованный аргумент передают вместе с именем параметра.
Позиционные аргументы должны идти раньше именованных.
	create_user("Tim", age=30) - нормально
	create_user(name="Tim", 30) - ошибка

/ - параметры слева от него можно передавать только по позиции.
* - параметры справа от него можно передавать только по имени.

*args тоже создаёт границу: параметры после него передаются только по имени.
```
Сигнатура не только определяет количество аргументов, но и задает публичный контракт вызова функции
Если в будущем переименовать параметры функции, то если какой-то код вызывал такой параметр по имени, код больше не будет работать. Однако если запретить вызывать по имени через /, то такой ошибки не может случиться и можно смело переименовывать параметры

| Сигнатура              | Правило                                                |
| ---------------------- | ------------------------------------------------------ |
| `def f(a, b)`          | Оба любым способом                                     |
| `def f(a, b, /)`       | Оба только по позиции                                  |
| `def f(*, a, b)`       | Оба только по имени                                    |
| `def f(a, /, b, *, c)` | `a` — по позиции; `b` — любым способом; `c` — по имени |

### `lambda`
```python
LAMBDA
lambda parameters: expression - маленькая функция из одного выражения.
Выражение вычисляется и становится результатом; присваивание, return и обычный цикл внутри lambda нельзя.

	lambda x: x * 2
	lambda x: x if x > 0 else 0
	lambda numbers: [number * 2 for number in numbers]
	lambda: save(file)
	(lambda number: number * 2)(value) - сразу вызвать lambda; то же, что вызвать обычную функцию с value.
```

### Функции как объекты. `map` и `filter`
```python
ФУНКЦИИ КАК ОБЪЕКТЫ И ФУНКЦИИ ВЫСШЕГО ПОРЯДКА
def get_id(user):
	return user["id"]

get_id - объект функции; его можно сохранить, передать другой функции или вернуть из функции.
	function = get_id
	function(user)

Функция высшего порядка принимает функцию и/или возвращает функцию.
sorted(users, key=get_id) - sorted получает get_id и сам вызывает её для элементов users.

map(function, iterable, *iterables) - вызывает function для каждого элемента, возвращает ленивый итератор.
	Если iterable несколько, function получает по одному элементу из каждого.
	Возвращает не список, а генератор; если нужен список: list(map(...)).
	list(map(add, [1, 2, 3], [10, 20, 30])) -> [11, 22, 33]

filter(function, iterable) - вызывает функцию для каждого элемента, если результат truthy - элемент попадает в возвращаемый ленивый объект. То есть возвращаемый объект содержит только те исходные элементы iterable, которые после обработки function дают truthy результат. Функция только фильтрует значения, не меняет

	list(filter(is_active, users)) - в список попадут только активные пользователи.
	filter(None, iterable) - функцию не вызывает, оставляет только truthy-элементы.

	[user["id"] for user in users if user["is_active"]]
	list(map(get_id, filter(is_active, users)))
	Обе записи дадут список id активных пользователей.
```

### Docstring
Строка документации, записанная первой инструкцией внутри функции, класса или модуля.
Принято описывать <mark style="color:#d08770">ЧТО делает функция</mark>, а не КАК она это делает (то есть детали реализации не попадают в докстринг)
```python
def get_user(user_id: int) -> dict:
	"""Return a user by ID."""
	...

get_user.__doc__ или help(get_user) - получить docstring.
```
Существуют разные соглашения об оформлении, например Google-style и Sphinx-style.
При этом аннотацию типов можно не повторять, если она указана. А также важно <mark style="color:#81a1c1">описать существенные ограничения и исключения, если они входят в контракт</mark>
```python
def calculate_total(price: float, quantity: int) -> float:
    """
    Рассчитывает стоимость товаров.

    :param price: Цена одного товара.
    :type price: float
    :param quantity: Количество товаров.
    :type quantity: int
    :return: Общая стоимость.
    :rtype: float
    """
    return price * quantity
```
### Чистые функции и побочные эффекты
```python
ЧИСТЫЕ ФУНКЦИИ И ПОБОЧНЫЕ ЭФФЕКТЫ
Чистая функция при одинаковых аргументах возвращает одинаковый результат
и не изменяет внешнее состояние.
	def calculate_total(price, quantity):
		return price * quantity

Побочный эффект - изменение чего-либо помимо возвращаемого значения:
	изменение переданного mutable-объекта;
	изменение global/nonlocal состояния;
	запись в файл или БД;
	print/logging, сетевой запрос, отправка сообщения.

	def activate(user):
		user["active"] = True
		# изменяет исходный словарь -> побочный эффект

	def activate(user):
		result = user.copy()
		result["active"] = True
		return result
		# чистый вариант: возвращает новый словарь

В backend побочные эффекты необходимы, но полезно отделять вычисления бизнес-логики
от работы с БД, сетью и файлами. Функция, зависящая от изменяемого внешнего состояния,
тоже не является полностью чистой.
```
### Разделение большой функции на маленькие
```python
РАЗДЕЛЕНИЕ БОЛЬШОЙ ФУНКЦИИ
Функцию стоит делить, когда внутри несколько самостоятельных ответственностей или этапов.
Кандидаты: отдельная проверка, самостоятельное вычисление, повторяющийся код,
сложный фрагмент, которому можно дать понятное имя.
	def process(...):
		if not validate(...):
			return ...

		data = transform(...)
		save(data)
		notify(data)

Не нужно дробить каждую строку в отдельную функцию.
Цель - читаемость, тестируемость и разделение ответственности.
```
### Область видимости (scope) - суть
Самое главное правило:
<mark style="color:#d08770">Если не указан уровень, то если на уровне, не важно где, будет обращение к переменной, ВСЕ остальные неявные обращения будут обращаться к тому же уровню</mark>  поэтому

%% col-start %%

%% col-break:33,b:secondary %%

```python
ФУНКЦИЯ НЕ ОБРАЩАЕТСЯ К ГЛОБАЛЬНОЙ ПЕРЕМЕННОЙ, ИМЯ УЖЕ ЗАРЕГИСТРИРОВАНО КОМПИЛЯТОРОМ КАК ЛОКАЛЬНОЕ ЕЩЕ ДО ВЫПОЛНЕНИЯ КОДА
mode = 'safe'
def foo(flag):                   
	if flag:  # Если условие не выполнится, переменная не будет существовать, но функция все равно попытается обратиться именно к этому уровню, а не переключится на другой, подавив ошибку
		mode ='fast' 
	return mode    

print(foo(True)) # fast
print(foo(False)) # UnboundError 
```

%% col-break:28,b:secondary %%

```python
При этом вполне спокойно может обращаться к ней, если локальное имя не зарегистрировано

mode = 'safe'
def foo():                   

	return mode    

print(foo()) # safe
```

%% col-break:39,b:secondary %%

```python
settings = {"mode": "safe"}

def configure(fast):
    if fast:
        settings["mode"] = "fast"
    return settings["mode"]

print(configure(False)) # 'safe'
print(configure(True)) # 'fast'
print(settings) # {"mode": "fast"}

Здесь ошибки нет, потому что имя settings объявляется один раз, в обоих случаях обращение идет к одному и тому же словарю, то есть функция не чистая
```

%% col-end %%

### Отсутствие блочной видимости (block scope) в python
 В таких языках, как C++, Java или JavaScript, есть **блочная область видимости** (block scope). Если вы создали переменную внутри блока кода (например, внутри фигурных скобок `{}` или конструкции `with`), то за пределами этого блока переменная физически перестает существовать — сборщик мусора её стирает.

В Python <mark style="color:#d08770">блочной области видимости нет</mark>. В Python область видимости бывает только <mark style="color:#d08770">уровня функции или модуля</mark>. Всё, что вы объявляете <mark style="color:#f03d4fff">внутри блока with, блока if или цикла for, на самом деле «просачивается»</mark> (leak) в окружающую функцию.
```python 
for i in range(10)
	do_something()

print(i) # i все еще доступна, хоть блок в котором она объявлена уже закончен
```
С контекстными менеджерами также - переменная остается, но сделать с ней уже ничего нельзя
```python
with engine.connect() as connection:
	result = connection.______

print(connection) -- переменная доступна. на практике она бесполезна, сделать с ней ничего нельзя

with connection: - вызовет ошибку. не получится еще раз вызвать, несмотря на доступность переменной
	...
```
### Правило LEGB
```python
Scope - область, где пайтон ищет или создает переменную по имени
- LEGB - порядок поиска Local >> Enclosing >> Global >> Build-in
- Local - переменная внутри текущей функции

def f():
	x=10
print(x)  # не видит х, которая локальная для f()

- Enclosing - переменная во внешней функции
def outer():
	x = 10
	def inner():
		print(x) -> local переменной нет, но есть enclosing x == 10
	inner()
- Global - переменные на уровне файла
x = 100 #эта х не та, что внутри функции
def f():
	x=50 # это создаст новую, независимую от глобальной, локальную х
def f2():
	x = x + 1 # вызовет ошибку Unbound, поскольку x создается внутри функции и функция ожидает х из правой части тоже локальную, но ее еще нет
def f3():
	print(x) # при вызове функция сработает, сначала попробует найти локальную х, если не нашла - найдет глобальную
def f3_wrong():
	print(x)  # не сработает, функция ищет локальную х>>нашла факт присутствия в функции, но на момент вызова локальная х не создана
	x = 50  # поэтому ошибка UnboundLocal

	- Built-in - встроенные имена Python, которые доступны почти везде без импорта 
	print len list str int sum min max range
	их можно перекрыть переменной, поэтому 
	list = [1,2,3]
	x = list("abc") -> ошибка
```

### `global` - указать, что переменная является глобальной (на уровне файла)

%% col-start %%

%% col-break:b:secondary %%

Без global - создание новой переменной
_______________________
```python
MODE = "off"  
  
def set_mode(value):  
    #global MODE  
    if value not in ('off', 'on'):  
        return MODE -- ЗДЕСЬ ВЫЛЕТИТ ОШИБКА
  
    MODE = value  # создание новой переменной
    return MODE  # одноименная переменная
  
print(set_mode('on'))  # on - но это локальная
print(MODE)            # off не изменилась
```

%% col-break:b:secondary %%

C global - изменение существующей
___________
```python
MODE = "off"  
  
def set_mode(value):  
    global MODE # объявление глобальной переменной
    if value not in ('off', 'on'):  
        return MODE   # теперь нет ошибки - отается глобальная меременная
  
    MODE = value  # изменение глобальной переменной
    return MODE  
  
print(set_mode('on'))  # on - глобальная
print(MODE)            # on - она же
```

%% col-end %%

### `nonlocal` и замыкания. указывает на enclosing переменную
- Замыкание (Closures) - внутренняя функция, которая запоминает переменные внешней функции, и может использовать их после завершения работы внешней
```python
def outer(argum):
	def inner():  
		return argum**2
	return inner -> аргумент попадает в функцию, функция возвращает другую функцию, которая хранит этот аргумент и возвращает операцию с ним. Теперь переменная, в которую отдавали функцию, будет выполнять внутреннюю функцию, а внешняя выполняться уже не будет, но тем не менее внутренняя хранит результат работы внешней, это и есть замыкание


классический пример захваченного замыкания
def make_multiplier(argum):
	def multiply(num)
		return argum*num

	return multiply

double = make_multiplier(2) #double(2) -> 4 argum здесь - захваченное замыкание
triple = make_multiplier(3)
```

Nonlocal нужен там, где необходимо переприсвоить(изменить) значение переменной из внешней функции.
Иначе будет создана новая одноименная переменная
```python
ПРИМЕР инкапсуляции:
def make_counter():
	count = 0 #эта переменная инкапсулирована, ее почти невозможно вызвать. x.count не работает, 
	# make_counter.count тоже (так в принципе нельзя делать)
	def count():
		nonlocal count # придется использовать нонлокал, чтобы изменять переменную внешней функции, а не создавать новую.
		count += 1
	return count
x = make_counter()
x() -> 1
x() -> 2
```
Можно ссылаться nonlocal на переменную, которая не создана явно, а передана аргументом
```python
def make_limiter(max_uses):  
    def allow():  
        nonlocal max_uses  #Работает, хотя max_uses передана, а не объявлена внутри функции. Она все равно принадлежит области внутри внешней функции
        if max_uses > 0:  
            max_uses -= 1  
            return True  
        return False  
    return allow

a = make_limiter(2)
b = make_limiter(1)

print(a())  # True
print(a())  # True
print(a())  # False
print(b())  # True
print(b())  # False	
```

## 🟢 Коллекции

### <mark style="color:#e1d123ff">list</mark> — изменяемый упорядоченный список <mark style="color:#e1d123ff">[a, b, c, ...]</mark>
```python
numbers = [10, 20, 30]
numbers[0]  # 10 — индексация начинается с нуля
numbers[-1] # 30 — последний элемент
```

- Список хранит элементы по порядку; значения могут повторяться.
- Элементы можно менять, добавлять и удалять.

#### Индексы и срезы списка
Можно задать шаг для среза
```python
letters = ["a", "b", "c", "d", 'e']

letters[1]     # 'b' По индексу
letters[-1]    # 'd' По индексу в обратном порядке. -2 -3 и тд тоже работают
letters[1:3]   # ['b', 'c']  Срез от 1 включительно до 3 невключительно
letters[:2]    # ['a', 'b']  Срез от начала до индекса 2 невключительно
letters[::2]   # ['a', 'c', 'e']  СРЕЗ С ШАГОМ 2 - от начала до конца [:]
letters[::-1]  # ['d', 'c', 'b', 'a'] СРЕЗ С ОТРИЦАТЕЛЬНЫМ ШАГОМ - в обратном направлении от начала до конца
```

- Срез записывается как <mark style="color:#b48ead">list[start:stop:step]</mark>; <mark style="color:#b48ead">stop</mark> в результат не входит.
- Срез создаёт новый список. Индексы за пределами списка в срезе допустимы.
```python
def plus_minus(seq):
    first = seq[0] if seq else 0
    return first + sum(seq[1::2]) - sum(seq[2::2])

plus_minus([10, 20, 30, 40, 50, 60]) ->
10 + 20 - 30 + 40 - 50 + 60
```

#### Добавление и удаление элементов

```python
items = ["python", "sql"]

items.append("git")          # добавить один элемент в конец
items.extend(["html", "css"]) # добавить элементы из итерируемого объекта
items.insert(1, "api")       # вставить перед индексом 1

items.remove("sql")  # удалить первое совпадение
last = items.pop()   # удалить и вернуть последний элемент
items.pop(0)         # удалить и вернуть элемент по индексу
items.clear()        # удалить все оставшиеся элементы
```

- <mark style="color:#e1d123ff">append</mark>(<mark style="color:#b48ead">element</mark>) добавляет один элемент в конец.
- <mark style="color:#e1d123ff">extend</mark>(<mark style="color:#b48ead">iterable</mark>) добавляет элементы из другого итерируемого объекта.
- <mark style="color:#e1d123ff">insert</mark>(<mark style="color:#b48ead">index, element</mark>) вставляет элемент перед указанным индексом.
- <mark style="color:#e1d123ff">remove</mark>(<mark style="color:#b48ead">value</mark>) удаляет первое совпадение; если элемента нет, будет <mark style="color:#f03d4fff">ValueError</mark>.
- <mark style="color:#e1d123ff">pop</mark>(<mark style="color:#b48ead">index=-1</mark>) удаляет и возвращает элемент. Без индекса забирает последний; пустой список или неверный индекс дают <mark style="color:#f03d4fff">IndexError</mark>.
- <mark style="color:#e1d123ff">clear</mark>() удаляет все элементы списка.

#### Поиск элемента

```python
languages = ["python", "sql", "python"]

"sql" in languages       # True
languages.index("sql")   # 1 — индекс первого совпадения
languages.count("python")  # 2
```

- <mark style="color:#e1d123ff">index</mark>(<mark style="color:#b48ead">value, start=0, stop=...</mark>) возвращает индекс первого совпадения; если элемента нет, будет <mark style="color:#f03d4fff">ValueError</mark>.
- <mark style="color:#e1d123ff">count</mark>(<mark style="color:#b48ead">value</mark>) возвращает количество совпадений.

#### Изменение, фильтрация и сортировка

```python
numbers = [3, 1, 2, 4]

numbers[0] = 10            # заменить элемент
numbers[1:3] = [20, 30]    # заменить часть списка
numbers[:] = [n for n in numbers if n % 2 == 0]  # оставить чётные в этом же списке

numbers.sort()              # сортирует этот список
numbers.sort(reverse=True)  # по убыванию
numbers.reverse()  # развернуть порядок в этом же списке
sorted_numbers = sorted(numbers)  # новый отсортированный список
```

- Присваивание по индексу или срезу меняет исходный список.
- <mark style="color:#e1d123ff">sort</mark>(<mark style="color:#b48ead">key=None, reverse=False</mark>) сортирует сам список и возвращает <mark style="color:#b48ead">None</mark>.
- <mark style="color:#e1d123ff">sorted</mark>(<mark style="color:#b48ead">iterable, key=None, reverse=False</mark>) возвращает новый список, исходная коллекция остаётся прежней.
- <mark style="color:#e1d123ff">reverse</mark>() меняет порядок элементов в самом списке.
- Срез можно использовать, чтобы заменить всё содержимое списка, не меняя сам объект. Простое присваивание имени внутри функции только переназначит локальную переменную.

```python
def keep_even(numbers: list[int]) -> None:
    numbers[:] = [number for number in numbers if number % 2 == 0]

values = [1, 2, 3, 4]
keep_even(values)  # values == [2, 4]
```

#### Копирование списка

```python
from copy import deepcopy

original = [[1], [2]]
same = original          # тот же объект
shallow = original.copy() # новый список, но вложенные списки общие
shallow[0].append(3)     # изменение видно и через original

independent = deepcopy(original)  # копируются и вложенные объекты
```

- <mark style="color:#e1d123ff">copy</mark>() и срез <mark style="color:#b48ead">[:]</mark> создают поверхностную копию: вложенные объекты остаются общими.
- <mark style="color:#e1d123ff">deepcopy</mark>(<mark style="color:#b48ead">object</mark>) из модуля <mark style="color:#e1d123ff">copy</mark> копирует и вложенные объекты.

### <mark style="color:#e1d123ff">tuple</mark> — кортеж, неизменяемая упорядоченная последовательность

```python
point = (10, 20)
also_point = 10, 20  # скобки можно опустить
single = (5,)        # запятая создаёт кортеж из одного элемента

point[0]   # 10
point[1:]  # (20,)
```

- Элементы кортежа нельзя заменить, добавить или удалить после создания.
- У одноэлементного кортежа обязательна запятая: <mark style="color:#b48ead">(5,)</mark>. Запись <mark style="color:#b48ead">(5)</mark> — обычное число в скобках.

#### Изменяемый объект внутри кортежа

```python
data = ([1, 2], 3)

data[0].append(4)  # список внутри изменился: ([1, 2, 4], 3)
# data[0] = []     # TypeError: нельзя заменить элемент кортежа
```

- Неизменяем сам состав кортежа, но изменяемый объект внутри него можно менять.

#### Методы и использование кортежа как ключа

```python
point = (10, 20, 10)

point.count(10)  # 2 — сколько раз встретилось значение
point.index(20)  # 1 — индекс первого совпадения

coordinates = {(10, 20): "point"}  # кортеж подходит на роль ключа
```

- <mark style="color:#e1d123ff">count</mark>(<mark style="color:#b48ead">value</mark>) считает совпадения; <mark style="color:#e1d123ff">index</mark>(<mark style="color:#b48ead">value, start=0, stop=...</mark>) возвращает индекс первого совпадения или вызывает <mark style="color:#f03d4fff">ValueError</mark>, если элемента нет.
- Кортеж можно использовать как ключ словаря или элемент множества, только если все его элементы хэшируемы.
- Кортеж с вложенным списком использовать как ключ нельзя: сам список изменяемый и нехэшируемый.

### Механика срезов для всех sequence (list, tuple, string и т.п.). <mark style="color:#b48ead">Сложение срезов из одного элемента</mark>
```python
def first_last(seq): # вернет объект того же типа, что и на входе
    return seq[:1] + seq[-1:] # Для последовательности из одного элемента этот пример вернёт его дважды

first_last([1, 2, 4, 5])       # [1, 5]
first_last("asdfg")             # 'ag'
first_last((1, 2, "a", "b"))    # (1, 'b')
```
Срез берет элементы от <mark style="color:#a3be8c">включительно</mark> до не <mark style="color:#d08770">включительно</mark> <mark style="color:#a3be8c">[0</mark>:<mark style="color:#d08770">3]</mark> -> индексы 0-1-2

<mark style="color:#a3be8c">Срезы можно складывать - сложение дает результат того же типа</mark>. <mark style="color:#d08770">Результат сложения по индексу будет зависеть от того, как тип объекта по индексу ведет себя при сложении</mark>

Таким образом <mark style="color:#ff80a6ff">можно складывать срезы из одного элемента, вместо попытки сложить элементы по индексам</mark>
%% col-start %%

%% col-break:b:secondary %%

```python
#def foo -> seq[:1] + seq[-1:]

foo('abc') -> 'ac'
foo((1,2,5)) -> 15
```

%% col-break:b:secondary %%

```python
#def foo -> seq[0] + seq[-1]

foo('abc') -> 'ac' #'a' +'c' == 'ac'
foo((1,2,5)) -> 6  # 1 + 5 == 6
```

%% col-end %%

- <mark style="color:#ff80a6ff">Срез создаёт новый объект того-же типа</mark>. Индексы за пределами списка в срезе допустимы.
%% col-start %%

%% col-break:b:secondary %%

Синтаксис срезов любого sequence
```python
letters[1]     # 'b' По индексу
letters[-1]    # 'd' По индексу в обратном порядке. -2 -3 и тд тоже работают
letters[1:3]   # ['b', 'c']  Срез от 1 включительно до 3 невключительно
letters[:2]    # ['a', 'b']  Срез от начала до индекса 2 невключительно
letters[::2]   # ['a', 'c', 'e']  СРЕЗ С ШАГОМ 2 - от начала до конца [:]
letters[::-1]  # ['d', 'c', 'b', 'a'] СРЕЗ С ОТРИЦАТЕЛЬНЫМ ШАГОМ - в обратном направлении от начала до конца
```

%% col-end %%

Срезы с шагом можно использовать вместо блоков if-else для операций с индексами
```python
def plus_minus(seq):
    first = seq[0] if seq else 0
    return first + sum(seq[1::2]) - sum(seq[2::2])

plus_minus([10, 20, 30, 40, 50, 60]) ->
10 + 20 - 30 + 40 - 50 + 60
```
### <mark style="color:#e1d123ff">dict</mark> —  Словарь
#### Ключи и создание словаря
Ключ не просто хранится, он хэшируется для быстрого поиска, но из-за этого ключ <mark style="color:#b48ead">обязан иметь стабильный хэш </mark>
Это практически значит быть неизменяемым, однако не совсем - 
Кортеж ([1, 2], 3) - неизменяемый, но список внутри нехэшируемый, поэтому такой кортеж нельзя использовать как ключ, хоть он и неизменяем по сути
```python
{1:1, 'str':1, (1,2,3):3} - так можно

Можно присвоить  переменной ключ с изменяемым значением из словаря, и менять словарь через эту переменную
d = {"numbers": [1,2,3]}
returned_list = d.setdefault('numbers', []) # можно напрямую =d["numbers"], но это сломается, если ключа не будет, поэтому лучше так
returned_list.append(4)     #d == {"numbers":[1,2,3,4]}
```

СОЗДАНИЕ СЛОВАРЯ
```python
d = {пустой или ключи-значения}
d = dict(val1 = 's', val2 ='d')  # {'val1':'s', 'val2':'d'} - только для строк
d = dict([(1, 1), (2,4)])        # {1: 1, 2: 4}
d = {a: a**2 for a in range(7)} - через генератор

случаи выше не позволят пропустить значения, но можно также использовать создание через fromkeys
d = dict.fromkeys(['a', 'b']) # {'a': None, 'b': None}
```
#### Доступ к содержимому и <mark style="color:#d08770">методы словаря</mark>
```python
dict_obj.get(ключ, deafult) - запрашивает ключ если есть, если его нет - возвращает значение по умолчанию(None если отсутствует)
В отличие от setdefault - он не создает новый ключ и не добавляет default в значения, он просто отдает его

setdefault(keyname, value) - возвращает значение, лежащее в ключе. если нет ключа, то создает ключ со значением value, либо None если не указан

.pop(key, None) - если есть ключ: удаляет запись из словаря и возвращает значение ключа. Если ключа нет, возвращает None или другое значение. Если второй аргумент не указан - выбрасывает ошибку

dict_obj[ключ] - запросит только существующий, либо упадет с ошибкой 

keys(), values(), items() - динамическое представление ключей\значений\пар (ключ, значение)

assert value in dict_obj -- проверка будет именно по ключам, не по значениям.
соответственно 
value in dict равносильно value in dict.keys()




clear(), copy(), update() - очистить, скопировать весь словарь, добавить содержимое всего словаря

del() -удалить и ключ и значение

dict1.update(dict2) --- словарь 2 запишется поверх первого, все ключи обновят значения, новые ключи добавятся со своими значениями.
```
#### `dict` — наполнение и фильтрация: примеры
```python
ПРИМЕР НАПОЛНЕНИЯ СЛОВАРЯ В ФУНКЦИИ
@dataclass  
class Character:  
	character_id: str  
	tags: list[str] = field(default_factory=list)  

characters = [  
	Character("xiao", ["anemo", "dps"]),  
	Character("faruzan", ["anemo", "support"]),  
	Character("nahida", ["dendro", "support"]),  
	Character("wanderer", ["anemo", "dps"]),  
	Character("amber", []),  
]  

def group_by_tag(characters: list[Character]) -> dict[str, list[Character]]:  
	result: dict[str, list[Character]] = {}  #-> создание и аннотация словаря 
	for character in characters:  -> идем по персонажам в списке
		for tag in character.tags: -> идем по тегам у персонажа 
			result.setdefault(tag, []).append(character) 
		# ->Собираем наш словарь, если ключа с тегом нет, создаем ключ=тег и пустой список, если есть,                           #получаем этот список, сразу кладем туда персонажа
	return result 

d = group_by_tag(characters)  
for k, v in d.items():  
	print(f'{k}: {[c.character_id for c in v]}')
	# anemo: ['xiao', 'faruzan', 'wanderer']
	# dps: ['xiao', 'wanderer']
	# support: ['faruzan', 'nahida']
	# dendro: ['nahida']

ПРИМЕР ФИЛЬТРАЦИИ СЛОВАРЯ 
задача - найти set (множество) среди значений словаря и преобразовать в список. # словарь в котором есть set нельзя преобразовать в джсон, среди ключей не может быть set поскольку он изменяемый
реализация - рекурсивная функция: если в значении словарь - вызывает саму себя уже для этого словаря. 
Если нашли множество - преобразовали. Иначе - продолжать до конца цикла

def find_invalid(obj: dict):  #ВНИМАНИЕ!! нельзя (dict) - иначе перепишется имя для проверки isinstance
	for key, value in obj.items():  
		if isinstance(value, dict):  
			find_invalid(value)  
		elif isinstance(value, set):  
			obj[key] = list(value)  # ВНИМАНИЕ!!! - нельзя value = list(value)
			#obj[key] = list(obj[key]) то же самое, но тупее 
			print(obj[key])  
		# else: continue  - не влияет ни на что
	return  
find_invalid(data)

почему нельзя value = list(value) описано в разделе о цикле for (переписывание локальной переменной, а не того, на что она ссылалась до этого)
```
### <mark style="color:#e1d123ff">set и frozenset </mark>- множества
```python
set = {1, 2, 3, 3, 2, 1} либо set_obj = set(1,2,3,3,2,1) >>> будет 1 2 3

	- игнорирует повторы
	- & - есть и там и там, c = а | б, либо c= a.union(b) - объединение множеств (повторы игнорируются множествами),
	- update - итерирует добавляемое (со списком extend) abc == 'a' 'b' 'c'
	- add - добавляет один объект (append для списков) abc == 'abc'
	- discard() - удалить элемент, если такой есть
```
## 🟢 Comprehensions (генераторы)
### `list`, `dict` и `set`
```python
	- list comprehension — [x for x in range(1, 19) if not x%2]
	- dict comprehension — {x:x**2 for x in range(1, 4)}
	- set comprehension — {x%3 for x in range(19)}
```
## 🟢 Распаковка
### Что такое распаковка
```python
	РАСПАКОВКА — это извлечение элементов из одного объекта и передача их по отдельности
	в другую конструкцию: функцию, список, словарь или несколько переменных.
```


### Распаковка последовательности: `*`
```python
* РАСПАКОВКА ПОСЛЕДОВАТЕЛЬНОСТИ
- элементы передаются как отдельные значения
- работает со списками и другими итерируемыми объектами

numbers = [1, 2, 3]
print(*numbers) выведет не [1, 2, 3], а 1 2 3

При распаковке в несколько переменных
a, *rest = [1, 2, 3]
a получит 1, а rest получит список [2, 3]

Звёздочка собирает все оставшиеся значения в список.
Без неё количество значений должно совпадать с количеством переменных:
a, b = [1, 2, 3] -> ValueError
```
### Распаковка словаря <mark style="color:#e1d123ff">**dict_name</mark>  - трансформация и передача <mark style="color:#a3be8c">{'key': 'value'}</mark>  <mark style="color:#f03d4fff">--></mark> <mark style="color:#81a1c1">key = 'value'</mark>  (только для подходящих ключей)
<mark style="color:#e1d123ff">**dict_name</mark>  (распаковка словаря)
- передаёт пары ключ-значение отдельно
- используется при <mark style="color:#a3be8c">создании словаря</mark> и при<mark style="color:#d08770"> вызове функций</mark>
- при передаче значений при распаковке создается <mark style="color:#81a1c1">поверхностная копия</mark>
Не работает для невалидных имен переменных. Например, <mark style="color:#b48ead">'11'</mark> может быть значением ключа, но <mark style="color:#b48ead">11</mark> не может быть именем.
```python
old_dict = {'one': '1'}
new_dict = {**old_dict} # новый словарь получил копию верхнего уровня, а не ссылки на старые значения
# то есть аналог  old_dict.copy()
# на практике он получил dict(one = '1'). Словарь предполагает такой способ создания, поэтому это работает


с функциями также
def foo(name, age):
	...
user = {"name": 'Tim', 'age': 30}

foo(user) -- очевидно не сработает
foo(**user) -- получит foo(name="Tim", age=30)

Можно перезаписывать словарь несколькими словарями по очереди:
for override in overrides:
	result = {**result, **override} # словарь перезаписывает сам себя и еще значения сверху. можно через update
На каждой итерации новые значения записываются поверх старых.
```

Подобным образом можно распаковывать различные объекты, которые можно представить в виде словаря, например датаклассы\pydantic-модели и тд. Предварительно нужно убедиться, что они корректно представлены в виде словаря
```python
from models import EventORM #ORM модель с теми же полями и одним автоматически генерируемым uid
class Event(BaseModel): # pydantic-модель
	...
	
event_in = Event(...) # объект модели. на практике будет получен из тела запроса- event_in: Event 

event = EventORM(**event_in) -- не работает, поскольку pydantic-модель не словарь
event = EventORM(**dict(event_in)) -- сработает, поскольку идет распаковка словаря созданного из модели, но это не нативно

Корректный способ:
event = EventORM(**event_in.model_dump()) -- метод самого pydantic для подобных случаев.

```

### <mark style="color:#81a1c1">*args и **kwargs </mark>(принятые, но не обязательно эти имена) - аргументы функции, собирающие аргументы в <mark style="color:#e1d123ff">кортеж</mark> и в <mark style="color:#e1d123ff">словарь</mark>  
#### <mark style="color:#e1d123ff">*args</mark> — сбор лишних позиционных аргументов без имени <mark style="color:#a3be8c">в кортеж</mark>
собирает позиционные аргументы в кортеж, то есть аргументы без имени, которые приходят в функцию в виде готовых значений
```python
def func(a, b, *args): ... 

func(1,2,3,4,5) ---> a=1, b=2, args=(3,4,5)
```
Соответственно <mark style="color:#e1d123ff">*args</mark> может взаимодействовать с распаковкой, принимая значения
```python
num =[3,4]
func(1,2 *num) --> изначально функция ожидала аргументы подряд, 
*num это распаковка из [3,4] в 3, 4  -> предоставили функции аргументы подряд, а не списком
*args в аннотации собирает 3, 4 в кортеж (3, 4) (условно, ведь синтаксически 3, 4 тоже является допустимой записью кортежа)

```
#### <mark style="color:#e1d123ff">**kwargs</mark> собирает именованные аргументы в словарь
```python
def foo(**kwargs): ...

foo(name='Tim', age=30) -> **kwargs 
kwargs == {'name':'Tim', age: 30}
```
Это открывает <mark style="color:#ff80a6ff">взаимодействие с распакованными объектами</mark>, поскольку распаковка может подготовить вход для kwargs
```python
user = {"name": "Tim", "age": 25, "job": "lox"} 
# чтобы отправить словарь как аргумент в функцию, нужно его распаковать
 **user станет name='Tim', ...
a **kwargs превратит это обратно в словарь


def foo(**kwargs): ...
foo(**user) --- кажется, что не особо много смысла, однако функция не ожидает словарь,она примет любое количество именованных аргументов, и в том числе мы можем дополнительно распаковать словарь. то есть допустимо
foo(salary='500rub', **user) или подобное
```

При чем переход из словаря в аргумент и из аргумента в словарь в таком сочетании <mark style="color:#b48ead">не означает, что нельзя использовать неподходящие имена переменных</mark>. Переход произойдет плавно, <mark style="color:#d08770">даже если ключ нельзя представить как имя</mark>, <mark style="color:#f03d4fff">в отличие от обычной распаковки</mark>
```python
info = {'1name'="Tim", 'a-ge':25}

def foo(**kwargs): ...

foo(**info) --- сработает, несмотря на то, что ключи info даже нельзя использовать в качестве имен аргументов
```
#### <mark style="color:#b48ead">*args и **kwargs можно использовать вместе:</mark>
```python
def f(a, b, *args, **kwargs):
	a и b примут первые позиционные аргументы;
	args соберёт остальные позиционные аргументы в кортеж;
	kwargs соберёт оставшиеся именованные аргументы в словарь.
```
## 🟢 Встроенные функции

### Некоторые полезные встроенные функции
```python
ОБХОД С НОМЕРОМ
enumerate(iterable, start=0) - при обходе отдает пару: номер и значение.
	start - с какого номера начать. По умолчанию 0.
	Сам исходный объект не меняется.

	for number, name in enumerate(names, start=1):
		print(number, name)

ОБХОД НЕСКОЛЬКИХ ПОСЛЕДОВАТЕЛЬНОСТЕЙ
zip(first, second, ...) - на каждом шаге собирает элементы с одинаковыми индексами в кортеж.
	for name, level in zip(names, levels):
		print(name, level)

	Останавливается вместе с самым коротким источником.
	zip(first, second, strict=True) - вместо молчаливой остановки выбросит ошибку, если длины разные.

СОРТИРОВКА
sorted(iterable, key=None, reverse=False) - возвращает новый отсортированный список. Исходный объект не меняется.

	key - функция, которая возвращает значение для сравнения каждого элемента.
	reverse=True - развернуть весь порядок сортировки.

	ordered_players = sorted(
		players,
		key=lambda player: (-player["score"], player["deaths"]),
	)

	Кортеж из key сравнивается слева направо: сначала score, при равенстве — deaths.

ПРОВЕРКА НЕСКОЛЬКИХ ЗНАЧЕНИЙ
any(iterable) - True, если есть хотя бы одно truthy-значение.
all(iterable) - True, только если truthy все значения.
	any([]) -> False
	all([]) -> True

	has_alive_player = any(hp > 0 for hp in health_points)
	all_players_alive = all(hp > 0 for hp in health_points)

МИНИМУМ И МАКСИМУМ
min(iterable) / max(iterable) - выбрать наименьший / наибольший элемент.
Можно передать несколько значений: max(3, 7, 2) -> 7.

	self._hp = max(0, min(value, self.max_hp))
	Сначала min ограничивает значение сверху self.max_hp, затем max — снизу нулём.

СУММА
sum(iterable, start=0) - складывает числа из одного итерируемого объекта.
	start прибавляется к сумме.
	sum([10, 20, 30], 5) -> 65
	Несколько списков отдельными аргументами передавать нельзя.

СЛЕДУЮЩИЙ ЭЛЕМЕНТ ИТЕРАТОРА
next(iterator, default) - берет следующий элемент из итератора.
	Если элементы закончились, возвращает default; без default возникает StopIteration.
	next сам ничего не ищет: отбор делает генератор или другой итератор.

	active_user = next((user for user in users if user["active"]), None)
```

# 2. Объектная модель и ООП
## Классы
### Класс, объект, `__init__`, `__init_subclass__` и `self`
```python
- class
- объект
- __init__
- self - класс это чертеж, а когда bob = Dog() то создается объект. self это ссылка на текущий объект.
	    - bob = Dog("name") примет Dog(bob, "name)  если __init__(self, name)
```
- `__init__()` вызывается при создании экземпляра класса.
- `__init_subclass__()` <mark style="color:#e1d123ff">Выполняется надклассом</mark> при создании дочернего класса. То есть это не приписаный дочернему классу рекурсивный метод в случае с примером ниже, а просто способ передать надклассу информацию, что создан подкласс.
<mark style="color:#f03d4fff">@classmethod можно не указывать, тк __init_subclass__ считается им автоматически</mark>

<mark style="color:#e1d123ff">super</mark>() привязан к классу,<mark style="color:#b48ead"> в котором написан</mark>
<mark style="color:#d08770">cls</mark> привязывается к классу, который запустил цепочку вызовов.
<mark style="color:#ff80a6ff">По этой причине Product и User доходят до Root и попадают в <mark style="color:#d08770">cls</mark> без явной передачи</mark>
```python
class Root:  
    subclass = []  
	
	#обычно здесь стоит @classmethod но конкретно этот будет обрабатываться как метод класса даже без него
	def __init_subclass__(cls):  
       Root.subclasses.append(cls)  
       print(f'Root: Создан подкласс {cls.__name__}' )  
  
class Base(Root):  
    subclasses = []  

	#обычно здесь стоит @classmethod но конкретно этот будет обрабатываться как метод класса даже без него
    def __init_subclass__(cls):  
       super().__init_subclass__() # Base провоцирует Root запустить функцию напрямую. Обычно она запускается автоматически, но здесь класс ее дергает намеренно, после события создания уже своего подкласса 
       Base.subclasses.append(cls)  
       print(f"Base: Создан подкласс: {cls.__name__}")  
  
  
class Product(Base):  
    pass  
  
class User(Base):  
    pass  
  
print(Base.subclasses)  
print(Root.subclasses)

#Root: Создан подкласс Base
Сразу при объявлении Base. Root.subclass == [Base]

#Root: Создан подкласс Product
При объявлении Product -> вызвался Base.__init_subclass__(Product) -> 1. в нем сначала идет  super(). 
-> Root.__init_subclass__(Product) пополняет список и выводит принт. Root.subclass == [Base, Product]

#Base: Создан подкласс: Product
После вызова super() внутри Base.__init_subclass__, функция продолжается.
2. Base.subclass == [Product]
3. выводится этот принт

#Root: Создан подкласс User
#Base: Создан подкласс: User
Та же цепочка вызовов - последним добавляется юзер.
Если поменять порядок внутри Base и сначала делать принт, а затем вызывать super().__init_subclass__ то порядок принтов будет обратным

#Base.subclass: [<class '__main__.Product'>, <class '__main__.User'>]
#Root.subclass: [<class '__main__.Base'>, <class '__main__.Product'>, <class '__main__.User'>]
```

### Атрибут класса и атрибут экземпляра
```python
	class Test:
	    value = 0
	test1 = Test()
	test2 = Test()
	test1.value = 1
	test2.value  будет 0, потому что test1.value создает внутри экземпляра класса новый атрибут self.value

	class Test:
	    value = 1
	    def __init__(self):
	        self.value = 0
	test1 = Test()
	test2 = Test()
	test1.value = 1
	test2.value  # >>> 0, потому что существует переменная для класса, тогда как Test.value == 1
	- сам пайтон автоматически при запросе атрибута сначала запрашивает у объекта, потом у класса. то есть если нет self.value, автоматом будет браться value класса и изменяться из-под любого экземпляра соответственно
```


### `return self` и цепочка вызовов
```python
	- ==return self==
	class Builder:
	    def set_name(self, name: str):
	        self.name = name
	        return self  # >>> можно без этой строчки, тогда функция будет работать также, однако вернув объект, мы получим возможность продолжить давать команды через точку вот так:
	b.set_name('Timur').set_age(30).set_lox(False)  # и так далее
```
## Методы
### Обычный метод и `@staticmethod`
```python
	- обычные
	- staticmethod
	    - лежит внутри класса для удобства, но по сути отдельный метод, который не подсавляет self

	class Math:
	    @staticmethod
	    def add(a, b):
	        return a + b
	m = Math()
	m.add(2,3)  # --- со статик методом функция принимает (a=2, b=3), без - (self, a, b)
	- при том без статик метода можно вызвать через класс Math.add(2, 3) - тогда ошибки нет, ведь нет self (экземпляр класса) и нет cls (сам класс)
```


### `@classmethod` и `cls`
```python
- classmethod
	- работает над самим классом, cls вместо self
	- нужен, если при наследовании должен вернуться именно тот класс, который вызвал.
	- то есть например класс имеет переменную, метод увеличивает эту переменную. другой класс наследует и тоже увеличивает эту переменную. Если это не классметод, то увеличится переменная исходного класса, а у наследуемого нет

class Base:
	counter = 0

	def __init__(self):
		self.inc()

	@classmethod
	def inc(cls):
		cls.counter += 1
class Derived(Base):
	pass

Base()   counter 0 -> 1
Derived()  counter 1 ->2  (при создании взялся от базового класса)
Base()    counter 1 ->2
Base()  counter 2->3
Derived() counter 2 ->3
Если бы это был не классметод, то счетчик не был бы разделен

Можно сделать то же самое через
def __init__(self):
	type(self).counter +=1 -> type(self) указывает на класс, которым является экземпляр, то есть здесь будет либо Base.counter +=1 либо Derived.counter +=1
```

## Наследование и композиция
### Композиция
```python
- inheritance наследование
- Композиция
	- использование объекта класса внутри другого класса

class Weapon:
	def __init__(self, damage):
		self.damage = damage
class Character:
	def __init__(self):
		self.weapon = Weapon(100)
```
### `super()`
```python
- super()
	- вызывает родительский класс. Можно создать одноименный метод в наследнике и сперва вызвать родительский метод и продолжить работу, вместо того, чтобы одноименный метод затер старый, при этом не надо тот же код писать второй раз

super().func()

class Mage(Character):  
	def __init__(self,name, hp, mana):  
		super().__init__(name, hp)  
		self.mana = mana
	def describe(self):  
	return f"{super().describe()}, {self.mana} mana"
```

## `property`
### Геттер
```python
	- @property
	    - Декоратор, позволяющий обращаться к функции, как к переменной. Вызывать, но не изменять. Может иметь только (self), это геттер. Логично, потому что вызов obj.x -- нет аргументов
	    - obj.x вместо obj.x()
	    - (используется, чтобы подменить переменную функцией ( например с защитой\проверкой значения), чтобы код этого не заметил.
	    - Существует соглашение помечать реальные переменные префиксом _, а "публичный интерфейс" - проперти функцию оставить как переменную. ТО есть  проперти def hp() - как переменная хп, но на самом деле это функция-"переменная" которая возвращает _hp, но провела какую-то работу перед этим)

	class Player:
	    def __init__(self):
	        self._hp = 100
	    @property
	    def hp(self):
	        print("getter")
	        return self._hp
	hero = Player()
	print(hero.hp)  # вызов "переменной" запустит код этой переменной и вернет переменную
	print(hero.hp)  # -- геттер 100 геттер 100
```


### Сеттер и перехват изменения
```python
	- setter
	    - обязан получать как минимум один аргумент. Позволяет изменять геттер ( проперти метод). обычно декорирует метод, который называется также, как геттер, но можно сделать и другое название.

	@x.setter
	def x(self, value):
	    self._x = value

	- теперь можно obj.x = value. без сеттера можно вызвать проперти метод как переменную, но изменить ее как переменную будет нельзя
	- Это используется для перехвата присваивания. Но если нужно перехватить что-то типа append() для запрета добавлять больше 4 элементов в список, то можно создать свой класс и сделать переменную экземпляром этого класса. например

	class LimitedList(list):
	    def append(self, item):
	        if len(self) >= 4:
	            raise ValueError("Too many")
	        super().append(item)

	- Теперь если в другом классе self.members = LimitedList(), то при вызове team.members.append("Xiao") -  вызовется метод нового класса, хотя выглядит так, будто использовался стандартный
```
## Магические (специальные) методы
### `__repr__` и `__str__`
```python
- __repr__ - метод для отображения объекта в коллекции при дебаге, если сложить объекты в коллекцию и попытаться распечатать список - чтобы вывести не базовую __str__ информацию, а всю нужную для дебага, пайтон автоматически выведет именно repr при вызове из коллекции

# return f"User(user_id={self.user_id}, name={repr(self.name)})"
user1 = User(1, 'Alice')
user2 = User(2, 'Bob')
users_list = [user1, user2]
print(user1) # Пользователь Alice
print(users_list) # [User(user_id=1, name='Alice'), User(user_id=2, name='Bob')]

- def __str__ return f"Пользователь {self.name}" - определяет, что увидит пользователь при принте. например можно просто добавить return "Имя класса"  и тогда print(obj) -> "Имя класса"
- определяет представление объекта при попытке вызвать/превратить его в обычный
- рекомендуется писать репр после инит для каждого кастомного класса, стр только при необходимости, если он не должен дублировать репр
```

### `__eq__` и `__hash__`
```python
- def __eq__ (переопределение оператора == ) отвечает за вывод при сравнении obj1 == obj2 (true\false) по кастомным параметрам, иначе один объект не будет равен другому. синтаксис

def __eq__(self, other):
	if not isinstance(other, ClassName): # проверка принадлежности другого класса к нашему классу, например
		return NotImplemented #рекомендуется возвращать константу "не реализовано"
	return self.a == other.a and self.b == other.b #если а и б у двух объектов равны, то при проверке obj1 == obj2 вернется тру

- соответственно разница is и оператора == не только в сравнении ссылок и значений по ссылкам, но и в том, что == может быть переопределен==
- def __hash__ хэш - вычисленное из неизменяемого объекта число. у равных объектов хэш равен, но равный хэш не обязательно значит равенство объектов.
	- При переопределении __eq__ стоит переопределить хэш, поскольку иначе пайтон сделает объект нехэшируемым и его нельзя будет использовать в словарях и множествах.
	- просто сделать return hash((self.a, и остальное, что использовалось в eq)) по аналогии с предыдущим примером

def __hash__(self):
	return hash((self.a, self.b))
```
## `dataclass`
### Что даёт `@dataclass`
```python
Позволяет упростить написание полей для классов. Уже содержит __eq__, __repr__, __init__  и тд
по умолчанию обычно не хешируемый - рабочий __hash__ не гарантирован
Можно перевести в JSON-объект - описано в теме про джсон
Превращает Class Char: def __init__(self, name, lvl=1, hp, atk, def, crit. . .)  в

from dataclasses import dataclass
from typing import ClassVar
@dataclass #внутри это переформатируется в инит, репр и тд автоматически, просто упрощает синтаксис
Class Char:
	name: str
	lvl: int=1 #реализация значения по умолчанию
	hp: int
	created_count: ClassVar[int]=0 <-реализация переменной класса, не попадающей в инит и репр, общей для всех классов. 

Теперь при создании Amber = Char("Amber", hp = 1000) принт print(Amber) вызовет репр и выведется Char(name = "Amber", lvl=1, hp=1000)
также будет работать сравнение Amber == Amber2 True, поскольку реализован eq, хэш и тд
```

### `field` и `default_factory`
```python
- field() - параметры полей по умолчанию внутри датакласс
	- важно понимать, что mutable объекты, созданные в значениях по умолчанию, сохраняются в отдельной технической области для значений по умолчанию (__defaults__) , что может выглядеть как создание (объявление переменной) объекта вне функции. таким образом def foo(x=[]) функция будет при каждом вызове и назначении разным переменным изменять один и тот же объект, тогда как def foo(): x =[] создает новый список для функции каждый раз.
	- Таким образом в датаклассе, если бы подобная запись была легитимной

@dataclass
class Team:
	members: list[str] = []

- то это бы превратилось в def __init__(self, members =[]), что сделало бы некорректно работающий список, поэтому реализация @dataclass предусматривает специальную функцию для настройки полей, в том числе создания mutable объектов по умолчанию
- Использование - from dataclasses import dataclass, field

members: list[str] = field(default_factory = list)
password: str = field(repr=False)  # не показывать поле при print(obj), однако можно вызвать само поле print(c.password)
selected: bool = field(compare=False)  # исключить поле из сравнения (поле не влияет на результат obj1  == obj2)
id: int = field(init=False)  # не принимать аргумент при инициализации. Такие аргументы вычисляются позже, например в __post_init__
- default_factory - принимает callable, все, что можно вызвать через () -> list, dict, class, function, пр. и затем сохраняет это как инструкцию для создания значения по умолчанию, если не было передано значение.
	- default_factory=list  - становится функцией list(), таким образом внутри выполнится что-то вроде

self.members = default_factory()  # выполнится list() результат -  []
- Таким образом можно передать не просто пустой список как значение по умолчанию, а любую callable функцию, которая выполнится и положит результат в переменную
- на примере с кастомным классом
- ==inventory: Inventory = field(default_factory=Inventory)==
- превратится в ините внутри датакласса в
- ==self.inventory = Inventory()==
- также будут работать лямбда функции, например
- field(default_factory=lambda: []) равносильно field(default_factory=list
- frozen -> @dataclass(frozen=True) - делает неизменяемыми ссылки на поля. то есть нельзя через присвоение изменить поле, однако манипуляции с изменяемыми объектами - поле объекта не меняется, меняется объект, на который ссылается это поле. поэтому:
	- c.members = ["Yae"] или c.members = []   - нельзя
	- c.members.append("Yae")
	- c.members.clear() (читаемее всего) или del c.members[:] , c.members[:] = [] - можно, потому что поле указывает на тот же объект списка, объект не меняется на другой, меняется сам список
	- ==обычно в frozen кладут неизменяемые объекты==
	- tuple, frozenset, str, int -  но не список
- slots - оптимизирует хранение данных, ускоряет работу, но как побочный эффект, нельзя создать новое поле через c.obj = value, однако можно менять существующие
	- @dataclass(slots=True)
```
## 🟢 `Enum`
```python
	- Enum
	- auto()
```
# 3. Аннотации типов
## `typing` — описание типов данных
### Базовые аннотации и контейнеры

Аннотации не защищают от неправильных типов, а существуют только для читаемости.
- :  означает, что ожидается
- -> означает, что вернется
def add(a: int, b: int) -> int: - принимает 2 числа и отдает число
- x: list[Path] и также list[str] list[int] - тип список, и тип элементов внутри списка
	- list[int | str] или устаревшее list [Union[str, int]] - несколько допустимых типов для элементов списка
- dict[str, int] - тип для ключа и значения внутри словаря
- tuple - конкретный состав кортежа. Имеет два режима записи
	- ==Фиксированный вызов== x: tuple[int, int, str] будет ровно (int, int, str), количество и порядок элементов фиксированы
	- ==Любая длина== x: tuple[int, ...] ровно 2 параметра - объект и элипсис. Будет любое количество элементов, но только заданного типа
	- Задать определенные элементы и затем любую длину невозможно через обычный тупл, то есть tuple[int, str, ... - некорректно
	- Но подобное можно реализовать через TypeVarTuple и распаковку типов
- Union[int, float] - устаревшая запись int | float  - или целое число, или дробное
- Optional[str] устаревшая запись str | None
- X | None - либо объект Х, либо ничего.

```python
Типичная запись вне контекста классов, это работает даже для глобальных переменных

tasks: list[TaskSaver] = []
```
### `Literal` и `TypeAlias`
```python
- Literal["easy", "hard"] - конкретные строки из указанных — def load(mode: Literal["json", "yaml"]):
- TypeAlias - позволяет создать собственный тип, чтобы не повторять аннотацию часто используемых параметров переменных

from typing import TypeAlias
PathsMap: TypeAlias = dict[str, list[Path | None]]
cache: PathsMap  # вместо cache: dict[str, list[Path | None]]
- С версии 3.12 ввели новый синтаксис

type PathMap = dict[str, list[Path | None]]
```

### `Self`
```python
-  -> Self  - вернуть текущий класс при наследовании. Сама аннотация не влияет на выполнение кода, но иде будет предлагать методы из нужного класса после точки.
	- такая аннотация принята для методов, возвращающих self

class Builder:
	def set_name(self, name: str) -> Self:
		self.name = name
		return self

- Указывает, что при наследовании ожидается возвращение текущего класса b.set_name('x').set_age(10)

class Animal: ...
class Dog(Animal): ...
def get_animal() -> Animal:  # >>> указание на то, что метод вернет класс животное, ведь собака тоже животное, запись корректная
	return Dog()
```

### `Protocol`
```python
- Protocol - механизм, с помощью которого можно описать требования к объекту. и сообщить IDE, что если объект имеет указанные методы\свойства, то он подходит, хотя от самого класса с (Protocol) он при этом не наследуется
	- Используется при написании библиотек, чаще всего в реальном коде уже реализовано, выглядит как ==def f_name(arg: Protocol_class_name)==

from typing import Protocol
class Saver(Protocol):
	def write(self, text: str) -> None:
		...

- теперь если есть функция, которая принимает что-то, у чего можно вызвать .write(''), может указать это что-то как класс Saver. Работать будет и без этого, но так иде сможет предлагать соответствующие опции в контекстном меню, иначе иде не будет индексировать все входящие функции

def func_name(some_obj: Saver):
	some_obj.write("lox")

- аналогично со свойствами

class HasName(Protocol):
	name: str  # теперь def rename(person: HasName): person.name = "lox" - ожидает всех персон, у которых есть имя
```

### `Generic` и `TypeVar`
```python
- Generic - механизм, с помощью которого сделана запись list[int], dict[str, int] и т.п. контейнеры
	- позволяет одному классу работать с разными типами, сохраняя инфу о них для иде и проверщиков типов

from typing import TypeVar, Generic
T = TypeVar("T") #классическая запись для обозначения "любой\какой-то неизвестный тип"
class Box(Generic[T]): #класс работает с каким-то типом Т
	def __init__(self, value: T): #теперь можно указать Т как тип
		self.value = value

- теперь вместо x = Box("10") или x = Box(10) и т.д. можноявно указать тип  ==x = Box[str]("10") или x = Box[int](10)==
- Это нужно, чтобы иде понимала тип x.value и предлагала соответствующие методы и подсвечивала ошибки типов
- Чаще всего самому писать не приходится, но ==generic-типы== встречается повсеместно
```
# 4. Исключения и продвинутые конструкции
## Исключения
### Базовая форма: `try / except / else / finally`
```python
базовая форма 
try:
#строка кода без ошибки - выполнится
#строка кода с ошибкой, для которой есть блок except - вместо дальнейшего кода выполняется этот блок
except SomeError: 
#код выполняется вместо того, который вызвал ошибку SomeError
else: #НЕОБЯЗАТЕЛЬНАЯ ЧАСТЬ
#Код выполняется, если try выполнился полностью, не вызвав исключение
finally:
#Код выполняется в любом случае после всей конструкции
#ВАЖНО! finally Вызовется до return, поэтому он сам НЕ ДОЛЖЕН содержать return, чтобы не перебить другой
```

### Несколько `except` и порядок ошибок
```python
	
Except-блоки
1. несколько разных except подряд. По аналогии с match-case общие ошибки должны идти после конкретных.
except Error1: ...
except Error2: ... 
...           
Таким образом 
	НЕ ДОЛЖНО БЫТЬ В ТАКОМ ПОРЯДКЕ!
	except OSError:  
	    print("Любая ошибка ОС")
	except FileNotFoundError:  
	    print("Файл не найден")
	поскольку FileNotFoundError является частью OSError, а значит в принципе не может быть вызван при таком порядке.
	Однако, в обратном порядке либо обнаружится ошибка файл не найден, либо любая другая ос ошибка, если она вообще есть

2. сколько угодно типов ошибок, при первом подходящем исключении выполнится блок 
except(ValueError, KeyError, ...):
	
3. Пустой эксепт, не принято делать. Вызовется при любом BaseException, куда входят действия с клавиатуры и тд
except: 
#любой BaseException

4. Любая ошибка (На деле входящие в состав BaseException.Exception, по сути безопасный пустой эксепт). 
except Exception:
#можно считать, что ловим любую ошибку
Можно, но разделения на конкретную ошибку\баг кода не будет. 
```

### `else`
```python

else-блоки 
1. Если в except нет return и нужно гарантировать выполнение только при успешном try
try:
    number = int(text)
except ValueError:
    print("Не число")
#else:
save_number(number) #такой код выполнится даже после исключения и вызовет ошибку

2. Выносим из try тот код, котороый НЕ должен обрабатываться исключением
try:
    number = int(text)
    save_number(number) #если не вынести в else, то может вызвать блок Except
#В ситуации, когда save_number не поглощает такую жеошибку, а отдает наружу, и при этом важно разграничить в какой именно момент была получена ошибка, вот здесь нужно вынести в блок else, где внешний обработчик ошибок уровнем выше ее поймает
except ValueError:
    ...
```

### `finally`
```python

finally-блоки
1. Когда нужна очистка ресурсов
file = open(...)
try:
    ...
finally:
    file.close()
# close выполнится даже при исключении

2. нежелательно использовать return здесь
try:
    return 42
finally:
    return 100 # при успешном try перед 42 вызовется finally и функция вернет 100, перебив успешный try
```

### Иерархия исключений
```python

Структура ошибок BaseException -
BaseException
├── SystemExit
├── KeyboardInterrupt
└── Exception
    ├── ValueError
    ├── TypeError
    ├── LookupError
    │   ├── KeyError
    │   └── IndexError
    ├── OSError
    │   └── FileNotFoundError
    └── ...
```
### raise и raise SomeError("сообщение") - создать исключение самому
Создает исключение и либо кто-то его обработает, либо ошибка дойдет до вершины программы и вызовет traceback
Код ниже raise не выполняется как и у return. 
return - "возвращает" (значение), raise - "выбрасывает" (ошибку)
Использование:
```python
def withdraw(balance, amount):
    if amount > balance:
        raise ValueError("Недостаточно средств")
	
    return balance - amount

raise без указания типа во время обработки исключения(внутри except) = выбросить то же исключение, которое обрабатывается, re-raise
try:
    save_payment(payment)
except DatabaseError as e:
    logger.error("Save failed: %s", e)
    raise #умеет залоггировать ошибку, но не решать - передает дальше
```
### <mark style="color:#ff80a6ff">КАК</mark> именно обрабатывать ошибки
Чаще всего их логгируют. Текст сообщения ошибки можно перевести в строку, а затем передать в консоль или в лог
```python
... Исключению можно передать кастомную f-строку как аргумент - это текст ошибки
if not (0 < order[pos] <= remain[pos]):  
    raise ValueError(f'Некорректное количество {pos} в заказе: {order[pos]} при остатке {remain[pos]}')
... #Некорректное количество espresso в заказе: 5 при остатке 2

Далее в обработчике можно перехватить тип ошибки и через алиас получить конкретное сообщение
...
except ValueError as e:  
    print(f'error {e}') -- получили ту самую f-строку и обернули ее в другую f-строку. таким образом любое другое исключение отдаст свое уникальное сообщение
	#error Некорректное количество espresso в заказе: 5 при остатке 2

Чаще всего это идет в лог, который уже, в зависимости от настроек, выведет это в консоль или в файл
logger.error(f'error {e}') #то же самое сообщение отправится туда, куда настроен логгер
```
Логирование описано в[[Web и Backend#12. Настройки, окружение и логирование#Логирование - запись событий работы приложения| Логирование]].
### Собственные исключения (типы ошибок)
```python
Можно создать свой тип ошибки, если стандартные ValueError, TypeError и т.п. плохо описывают ситуацию
class SomeError(Exception):
    pass
#raise SomeError("текст сообщения")
Поддерживается вложенность, которая работает по логике общее -> конкретное 
class SomeError2(SomeError)
class AnotherError(SomeError2) и тд

Базовое использование:
class ReleaseError(Exception):
    pass
	
def publish_release(release):
    if release["status"] != "draft":
        raise ReleaseError("Release is not draft")
...
try:
    publish_release(release)
except ReleaseError:
    ...

ХРАНЕНИЕ ДОПОЛНИТЕЛЬНЫХ ДАННЫХ И ИХ ИСПОЛЬЗОВАНИЕ:
class InsufficientBalanceError(Exception):
    def __init__(self, balance, amount):
        self.balance = balance
        self.amount = amount
			
        super().__init__(
            f"Баланса {balance} недостаточно для {amount}"
        ) #Поскольку базовый класс принимает текст сообщения, а этот класс не принимает - мы прописываем его внутри сами

def withdraw(balance, amount):
    if amount > balance:
        raise InsufficientBalanceError(balance, amount) #новый инит принимает конкретные данные, а не просто текст ошибки

    return balance - amount
	
try:
    ...
except InsufficientBalanceError as e:
    print(e.balance)
    print(e.amount) #Теперь можно обработать эти данные
	print(e) #Так можно увидеть сам текст ошибки из super().__init__
```
### Где обрабатывать ошибку, а где передавать выше ( выбрасывать)    
```python
ПРАВИЛО:
Глуши ошибку на том уровне, где понимаешь, что с ней делать.
Если уровень не умеет принять решение - пусть идет дальше.

пример создали raise, но пропустили дальше:
class UserNotFoundError(Exception):
    pass
	
	
def get_user(user_id):
    user = repository_get_user(user_id)
	
    if user is None:
        raise UserNotFoundError(user_id) #Решить, что делать, когда юзера нет - выдать сообщение, вернуть HTTP 404 и тд - не задача функции.
	
    return user
Обрабатываем дальше:
def handle_get_user(user_id):
    try:
        user = get_user(user_id)
    except UserNotFoundError:
        return {"status": 404, "error": "User not found"}
	
    return {"status": 200, "user": user}

пример re-raise Ошибка попала в except, но она идет дальше и обрабатывается except на другом уровне
def save_release(release):
    try:
        repository.save(release)
    except DatabaseError as e:
        logger.error("Failed to save release: %s", e)
        raise #Если функция поймает ошибку, она залоггирует ее, но саму ошибку пропустит выше
			
try:
    save_release(release)
except DatabaseError:
    return {"status": 503, "error": "Database unavailable"} #Ошибка залоггируется функцией и обработается этим исключением

изменение типа ошибки другим уровнем. Except вызывает raise другой ошибки
def get_user(user_id):
    try:
        return database.fetch_user(user_id)
			
    except DatabaseConnectionError:
        raise RepositoryUnavailableError()

ошибка выбрасывается функцией в одном случае и обрабатывается в другом:
def load_age(text: str) -> int | None:
    try:
        age = int(text)
    except ValueError:
        return None #Если возраст не распознался - обрабатываем ошибку. Возраст не указан - возращаем ничего
	
    if age < 0:
        raise ValueError("Age cannot be negative") #Возраст распознался, но он невалиден - выбрасываем ошибку. Возраст указан, но в нем ошибка
	
    return age

пример как.НЕ надо делать
def get_user(user_id):
    try:
        return repository_get_user(user_id)
    except Exception:
        return None #БД недоступна, баг, неправильный запрос, нет юзера - ловится любая из этих ошибок
```
### Исключения как часть контракта функции
```python
Контракт функции:
Что она принимает -> что возвращает (typing)
Какие ошибки может выбросить -> при каких условиях (docstring)

контракт str -> int | None 
def parse_age(text):
    try:
        return int(text)
    except ValueError:
        return None

то же, но контракт str -> int  и ValueError в докстринге
def parse_age(text):
	"""
    Convert text to an integer age.
	
    Raises:
        ValueError: If text cannot be converted to an integer.
    """
    return int(text)

Не нужно документировать все ошибки, только ожидаемые.
Python при этом не проверяет raises - если появились те, что не заявлены контрактом - это ошибка разработчика

```
## Итераторы и генераторы
### Iterable и iterator
```python
Iterable - объект, по которому можно начать проход. Объект, из которого пайтон умеет по одному выдавать элементы
list
tuple
str (символы)
dict
set
range 

Iterator - объект конкретного прохода. 
Помнит, где находится -> выдает следующий элемент -> идет дальше -> сообщает, что элементов больше нет

Итерируемый объект можно обходить сколько угодно раз. 
Итератор обычно одноразовый(начало - проход - конец), он не обязан возвращаться в начало.
```
### iter(), next() и StopIteration - ручная реализация циклов
```python
iter(iterable) создает объект (итератор), хранящий текущую позицию обхода. (в момент создания, позиция перед первым элементом)
iter(iterator) - вернет первый итератор, а не новый. То есть 
it1 = iter(users)
it2 = iter(it1)
next(it1) #позиция в it2 тоже сдвинется
поэтому не сломается
	
for user in iterator - можно выполнить один раз для одного итератора
for user in iterable - даст тот же результат, но можно сделать сколько угодно раз, это создает разные итераторы внутри
	
	
next(iterator) возвращает следующий элемент из итератора и сдвигает позицию вперед, пока не выбрасывает StopIteration.
next(iterator, default) - По исчерпании итератора вернет значение default, который может быть любым объектом.
Однако! ошибку хоть и можно передать вторым аргументом, она не выбросится, а пернется объектом ошибки
next(gen, OutOfRangeIdError("ID закончились")) НЕ ВЫЗОВЕТ ОШИБКУ, А ВЕРНЕТ ОБЪЕКТ КЛАССА "ОШИБКА"

ЕСЛИ НУЖНА ОШИБКА ПРИ ИСЧЕРПАНИИ ИТЕРАТОРА
try:
    user_id = next(get_id)
except StopIteration:
    raise OutOfRangeIdError("Закончились доступные ID") 
	
Работает только для итератора. next(users) из примера работать не будет, ошибка типов.
	
StopIteration - исключение, сообщающее, что элементов больше нет, итератор исчерпан
Поскольку это исключение, list(iterator) на исчерпанном итераторе даст пустой список, а не список со значением стоп или просто стоп

users = ["Ann", "Bob"]
iterator = iter(users)
print(next(iterator)) #Ann 
print(next(iterator)) #Bob
print(next(iterator)) # StopIteration Технически принт не печатает, исключение возникает раньше

таким образом, реализация цикла for выглядит примерно так:
#for user in users:
#    print(user)
	
iterator = iter(users)
	
while True:
    try:
        user = next(iterator)
    except StopIteration:
        break
	
    print(user)
```
###  Генераторные выражения - "ленивый" comprehention синтаксис для функций
```python
(expression for item in iterable) - базовая форма
(expression for item in iterable if condition) - с условием

iterator = (user fo user in users) Работает также как
iterator = iter(users)
Поэтому для таких простых итераторов легче использовать iter


Пример использования в качестве фильтра для цикла for - почти нет смысла использовать, легче просто if внутри for
gen = (x for x in items if condition)

for x in gen:
    do_something(x)

	То же самое можно было бы сделать, если поместить if внутрь цикла и так даже лучше в этом конкретном примере

Наиболее частое использование - внутри функций, например sum
sum(x*2 for x in range(3))

list comprehension: # [0,1,2]
l = [x for x in range(3)]
генераторное выражение: # <generator object ...>
g = (x for x in range(3))
примечательно, что list(x for x in range(3)) тоже будет скорее генераторным выражением внутри функции list(), а не comprehention, хотя результат отдают один с разным механизмом работы

Объект генератора ЯВЛЯЕТСЯ ИТЕРАТОРОМ, который умеет <что-то>

numbers = [1, 2, 3, 4]
	
gen = (x**2 for x in numbers)
	
next(gen) #1
next(gen) #4
next(gen) #9
next(gen) #16
next(gen) #StopIteration

Ленивое вычисление - не вычислять все сразу за раз, а получать значение по необходимости 
Вычислить миллион квадратов и потом получать их из списка - нерационально
	result = [x**2 for x in range(1_000_000)]
	
Создать генератор, делающий то же самое и получать результаты по очереди
	result = (x**2 for x in range(1_000_000))
	next(result) #и так далее

Можно превратить генератор в список, полностью исчерпав его
list(gen) #много раз вызывает next(gen), пока не получит StopIteration
list(gen) #повторный получит исчерпанный генератор, поэтому результат будет [] подобно list()
```
### Функции с yield - генераторные функции
```python
Как только в функции появляет yield - это уже генераторная функция
базовый вид	
def gen():
    ... #вызов 1 - этот код выполняется
    yield 10 #возвращается при первом вызове
    ... #при вызове 2 работа продолжается отсюда
	yield 20 #возвращается при втором вызове и тд до StopIteration
	...
g = gen()
next(gen)
Генераторная функция - тоже итератор.
yield, как и return, возвращает значение, но после этого замораживает состояние
повторный вызов функции продолжает код после предыдущего yield

yield from это короткая запись формы
for i in iterable:                | Просто yield from iterable
	yield i                       |

def get_paid_amounts(payments):
    for payment in payments:
        if payment["status"] != "paid":
            continue
	
        amount = int(payment["amount"])
	
        if amount > 0:
            yield amount
	
gen = get_paid_amount(payments)
	
next(gen) #сумма первого оплаченного заказа
next(gen) # сумма второго и тд

Вручную next() обычно не применяется, цикл сам автоматически вызывает его
for payment in gen:
print(payment) # будет вызывать print(next(gen)) автоматически до исчерпания генератора
```
### Ленивые вычисления и выбор list  / generator
```python
Список сразу вызывает процесс для каждого элемента и сохраняет ВСЕ результаты
result = [process(x) for x in items]

Генератор при создании ничего не считает, при запросе выдает результат по очереди
result = (process(x) for x in items)

Главное свойство ленивости - если не потребуется, все элементы никогда не будут обработаны

Генератор нужен, если
0. САМОЕ частое использование(остальные практически не встречаются) - использование генераторного выражения для передачи iterable в функцию
	some_function(
	    transform(x)
	    for x in items
	)
	sum(x for x in items)
	any(condition(x) for x in items)
	max(transform(x) for x in items)

1. Нужно описать условие (фильтр) для одного цикла и вызывать через его короткое имя нужные элементы, 
вместо того, чтобы заранее вычислять и хранить в памяти ВСЕ данные.
ТОЛЬКО когда итератор не итерирует все объекты подряд.
Или для цепочки, либо в конкретных случаях, где это оправдано
Или когда обработка не находится рядом, а идет где-то дальше.:

	Не делать
		gen = (x for x in items if condition) 
		for x in gen: #НЕ ИМЕЕТ ПРАКТИЧЕСКОГО СМЫСЛА
		    #if condition: тогда легче сделать здесь
			do_something(x)
	
	Цепочка ленивых вызовов становится читаемее огромного цикла
		lines = (
		    line.strip()
		    for line in file
		    if line.strip()
		)
			
		records = (
		    json.loads(line)
		    for line in lines
		)
			
		valid_records = (
		    record
		    for record in records
		    if record["active"]
		)
			
		for record in valid_records: #Длинный вложенный цикл становится читаемее через цепочку ленивых вызовов
		    save(record)
	
	Потребитель не перебирает все данные, а сам управляет объемом чтения
		failed = (
		    event
		    for event in events
		    if event["status"] == "failed"
		)
		#где-то в другом месте кода 
		first_10 = itertools.islice(failed, 10)
	
2. Данные можно потреблять последовательно
	def iter_valid_payments(payments):
	    for payment in payments:
	        ...
	        yield result
				
	for payment in iter_valid_payments(payments):
	    save(payment)

Список нужен, если 
1. Нужно обращаться по индексу
	users[0]
	users[10]
2. Нужно узнать количество через len() #len(generator) не работает
3. Нужно пройти данные несколько раз
	users = [...]
	for u in users:
		...
	for u in users:
		...
			
	Технически, можно сделать то же самое не через список, а через генераторную функцию - ее тоже можно вызвать несколько раз
	Но в таком случае, все данные вычисляются КАЖДЫЙ раз для кажого цикла
	В случае со списком - все данные вычислятся ОДИН раз и каждый цикл будет работать с заранее вычисленными данными
4. Все результаты нужны одновременно 
	Функция должна вернуть JSON- массив всех пользователей 
	return [serialize_user(user) for user in users]
	
```
## Декораторы - функции, которые создают обертку ( добавляют код, вокруг других функций)
### Что такое декоратор
```python
Декторатор - функция, которая принимает функцию_1 и возвращает функцию_2, которая выполняет функцию_1 и делает что-то еще.
Декоратор, проще говоря, содержит набор дополнительных действий, которые нужно произвести над функцией, которую он декорирует

Принцип работы:
	
def say_hello(): # Функция 1
	print("hello")
	
def add_logging(func):
	def wrapper(): # Функция 2
		print("start")
	
		func()
	
		print("end")
	
	return wrapper # Обычное замыкание - вернули функцию, которая запомнила аргумент, но здесь аргумент - другая функция
	
теперь можно вызвать функцию say_hello(), но с доп действиями так:
	
	add_logging(say_hello)()
	# start
	# hello
	# end
	
А можно сделеать то же самое, если расположить функцию say_hello ниже декорирующей и применить декорирующую функцию как декоратор
		
	@add_logging
	def say_hello():
		print("hello")
		
	say_hello()
	#start
	#hello
	#end

Общий вид: 

def decorator(func):
	def wrapper():
		...#какие-либо действия до\после\над функцией
		func()
	return wrapper
	
@decorator
def some_func():
	... # При вызове этой функции, вместо нее вызовется функция-декоратор, аргументом которой будет some_func	
```
### `*args и **kwargs` в декораторах - чтобы декоратор мог оборачивать функции с аргументами
```python
Декоратор не ограничивает применение к функциям - поэтому не может заранее знать, к чему его применят
Если в декораторе не предусмотрена передача аргументов внутренней функции - она не сможет принять функцию, которая требует аргументы 
Поэтому можно просто указать любые аргументы как *args и **kwargs

Базовый вид
def decorator(func):
	def wrapper(*args, **kwargs)
		... #какие-то действия
		func(*args, **kwargs) #ВАЖНО!! Если функция что-то возвращает, то враппер тоже должен возвращать результат работы функции
		... #какие-то действия
		#return func(*args, **kwargs) - выпускаем результат наружу
			
	return wrapper
	
@decorator
def some_func(arg1, arg2)
	print(f"{arg1} and {arg2})
	
	
Что произойдет при some_func(1, 2):
	
аналогично можно написать
decorator(some_func)(1,2)
пайтон автоматически отдаст функцию декоратору, а ее аргументы передаст дальше
	
decorator(some_func) => wrapper
	
дальше вызываем wrapper(1,2)
внутри wrapper ->
some_func(1,2) и доп действия

Таким образом просто добавились действия decorator к работе some_func
Аргументы самой some_func передались через *args

```
### functools.wraps передача метаданных врапперу от функции
```python
Если декорировать функцию, то при попытке получить информацию о функции, на самом деле получим информации о wrapper декоратора. 
В коде это выражается так:
get_user.__name__ с декоратором "wrapper" без декоратора "get_user"
get_user.__doc__ с декоратором "None" без декоратора "Получает пользователя" (docstring функции)

Общий вид декоратора такой
from functools import wrapper
	
def logger(func)
	@wraps(func) #передали метаданные от исходной функции
	def wrapper(*args,**kwargs): #передали аргументы от исходной функции
		...
		return func(*args,**kwargs) #если функция должна что-то возвращать, мы возвращаем результат работы этой функции
	
	return wrapper

после wraps в враппере появляется __wrapped__ через который можено получить оригинальную функцию
например get_user.__wrapped__() вызовет недекорированную ориг функцию

```
### Декоратор с аргументами - настройка поведения декоратора через его аргументы
```python
Если нужно настроить поведение декоратора за счет аргументов - можно создать декоратор с аргументами, добавив еще один слой и обработав аргументы внутри враппера
НЕ ЗАБЫВАТЬ ЦЕПОЧКУ ВОЗВРАТОВ РЕЗУЛЬТАТА НАРУЖУ
from functools import wraps
	
def decorator_name(decorator_arg): #обращаемся по этому имени. можно задать знач по умолчанию
    def decorator(func): #можно использовать стандартные имена ролей decorator и wrapper, к ним не будут обращаться извне 
        @wraps(func)
        def wrapper(*args, **kwargs):
            # использовать decorator_arg
			#for _ in range(decorator_arg): например
            result = func(*args, **kwargs)
	
            return result
	
        return wrapper
	
    return decorator #вернули декоратор наружу, точнее вернули результат через цепочку возвратов

если есть значение по умолчанию, можно вызвать без явного указания 
@dec_name()
some_func
```
### Практические случаи применения декораторов
```python
1. Логирование - вместо ручного принта\лога внутри функции - универсальный декоратор
Вместо:
def get_user(user_id):
    print("ВЫЗВАНА get_user")
    ...
	
Вот так:
from functools import wraps
	
def log_call(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"CALL: {func.__name__}")
        return func(*args, **kwargs)
	
    return wrapper
	
@log_call
def get_user(user_id):
    return {"id": user_id}
	
@log_call
def delete_user(user_id):
    ...

2. Проверка доступа: аргумент декоратора - необходимая роль, для срабатывания функции
class AccessDeniedError(Exception): #кастомная ошибка для выбрасывания
    pass
	
	
def require_role(required_role):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs): #{"current_user": {... "role": "admin" ...}, ...}
            current_user = kwargs["current_user"] #среди именованных аргументов должен быть current_user
			#current_user == {... "role": "admin" ...}
            if current_user["role"] != required_role:
                raise AccessDeniedError("Access denied")
	
            return func(*args, **kwargs)
	
        return wrapper
	
    return decorator

@require_role("admin")
def delete_user(user_id, *, current_user):
    ...

теперь такой вызов будет валидед
delete_user(
    42,
    current_user={"id": 1, "role": "admin"},
)

3. Измерение времени - 
засекаем время до старта 
функция работает
finally засекает время ровно в момент return, но сам return откладывается до конца finally
результат отдается наружу
from functools import wraps
from time import perf_counter
	
def measure_time(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = perf_counter()
	
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = perf_counter() - start
            print(f"{func.__name__}: {elapsed} sec")
	
    return wrapper


```
##  Контекстные менеджеры
### Что такое контекстный менеджер - объекты, которые умеют работать с with
```python
Контекстный менеджер это объект(определенного класса) с методами __enter__ и __exit__, которые вызываются при входе и выходе в with автоматически

Пример:
class SomeContext:
    def __enter__(self):
        print("ENTER")
		return 123
	
    def __exit__(self,#Вызывается при выходе из with. Если выше была ошибка - она автоматически перейдет в аргументы 
				exc_type, #ValueError - тип ошибки, либо None
				exc_value, #объект ошибки ValueError("bad data"), либо None
				traceback # traceback ошибки, если есть, None если нет
				): 
        print("EXIT")
		#return True | (truthy) | exc_type is ValueError -> Любой truthy в return  == исключение подавляется и дальше не выходит
		#return False  -> любой  falsy и исключение не подавляется, with завершается с той же ошибкой, которая попала в сюда
#использование:
with SomeContext() as value: #вызывается __enter__() ->  его return помещается в value
	#уже здесь весь __enter__ выполнился, вывелось ENTER
	print(value) #123
	# здесь вызывается __exit__ . Возникшие ошибки попадают в него как аргументы


Контекстный менеджер часто заменяет шаблон
resource = Resource()
try:
use(resource)
finally:
resource.close()

на
with Resource() as resource:
	use(resource)
#внутри Resource.__exit__ может находиться self.close()  - это будет полным аналогом предыдущего примера
```
### contextlib - создание контекстного менеджера через декоратор функции, а не через класс
```python
Функция с декоратором @contextmanager обязана иметь yield. Все, что до него - воспринимается как __enter__, а то, что после него, как __exit__
Чтобы гарантировать, что возникшее исключение не прервет __exit__, соответствующую часть нужно обернуть в finally
Чаще всего это какие-либо виды очистки памяти, выход из контекста, восстановление состояния ( временно измененной настройки) и тд

from contextlib import contextmanager

@contextmanager
def some_context():
	resource = Resource()

	try:
		yield resource #то, что попадет в переменную as
	finally:
		resource.close() #cleanup() и что угодно, что обязано обработаться даже если выбросится исключение
		#return truthy и return falsy в этом месте будут работать как аналогичное в __exit__

with some_context() as resource:
...
Пример реального использования, км для временного изменения состояния
Меняем статус оффлайн-онлайн во время работы менеджера 
@contextmanager  
def temporary_status(obj, status):  
    obj_status = obj["status"]  
	  
    obj["status"] = status  
    try:  
        yield obj  
    finally:  
        obj["status"] = obj_status  
        return True #ошибка будет подавляться. если не указать конкретное условие с falsy, 
					#то делать return False нет смысла - ошибка и так выйдет   
	  
	  
user = {"id": 1, "status": "offline"}  
	  
with temporary_status(user, "online") as current_user:  
    print(current_user["status"])  # online  
	  
print(user["status"])  # offline
	
```
- `with`
- `__enter__`
- `__exit__`
# 5. Стандартная библиотека и работа с файлами
##  pathlib - Библиотека, позволяющая взаимодействовать с путем не как со строкой, а как с объектом.
```python
from pathlib import Path
x_path = Path("data/путьк файлу/file.json")
path = Path(r"C:\data\folder")  # r перед путем говорит интерпретировать строку буквально, потому что обратный слеш+буква в пути виндоус может превратиться в инструкцию. можно избежать написав обычный слеш, двойной обратный слеш( \\ будет считаться пайтоном как один слеш)
```
- `Path` - Хранит путь, но не проверяет, существует он или нет path = Path("путь"). при итерации не различает файлы и папки, нужно проверять через is_dir()
	- is_dir() - bool папка или нет, `is_file() - то же для файла
	- ==path.name==  Имя файла\папки
	- ==path.parent== родительский путь, например Path("C:/ProgramData)
	- ==path.suffix== расширение, если есть `НО папка с точкой тоже считается, поэтому требуется доп проверка через path.is_file()
	- ==path.stem== имя файла\папки без расширения
- `exists()` - проверяет существование x_path.exists() -> bool
- `mkdir()` - создать папку. ==Path("name").mkdir(exist_ok=True)== -> создать папку name/ и если такая есть, то флаг exist_ok=True сообщит ничего не делать. иначе выдаст ошибку, потому если папка уже есть
- `read_text()` - возвращает весь файл как текст. ==text = Path("file.json").read_text()==  -> переменная text теперь содержит строку с текстом из файла
- `write_text()` - перезаписывает содержимое файла текстом, либо создаст файл с этим содержимым. ==Pathc("file.txt").write_text("lox")==
- `glob()` -метод для поиска по шаблону, возвращает итератор, не список. каждый элемент - тоже путь
	- `for p in path.glob("*"): - типичный пример использования`
	- `*` - любая последовательность символов
	- `?` - ровно один символ
	- `[]` - один любой символ из набора, (`"file[123asd].*"` )  либо диапазон `[0-8]` - любая цифра кроме 9
	- `**` - ищет рекурсивно, то есть откроет все папки на пути, чтобы найти по шаблону. например
	- `Path("C:/").glob("**/*")` - пройдет вообще по всем папкам и файлам на диске с
	- просто поставить `**/` перед остальным шаблоном, чтобы открывать все папки внутри, либо то же самое, использовав `rglob()`
	- `rglob("*amd64*.dll")` то же самое что `glob("**/*amd64*.dll")`
## open() - контекстный менеджер для безопасной работы с файлами
```python
общая сигнатура
open(     
    file,          --- путь к файлу: строка или Path open(Path('data/cfg.txt'))
    mode="r",      --- режим открытя - чтение, запись и тд
    buffering=-1,  ---
    encoding=None, --- кодировка (только текст)
    errors=None,
    newline=None,
    closefd=True,
    opener=None,
)   ------------ возвращает файловый объект. file = open(...) - это не переменная с соержимым файла, а именно открытый файл. У файлового объекта уже есть операции

file.close() ->> поскольку это открытый файл, то его нужно закрыть после работы, иначе он продолжит занимать оперативную память и ресурсы пк
Обычно вручную закрывать не приходится, поскольку with гарантирует закрытие файла
```
### режимы (mode = "...") r, w, a, x, b
```
open(file, mode="r", encoding=None)

r — read
- чтение
- файл должен существовать
- режим по умолчанию

w — write
- запись
- создаёт файл, если его нет
- СТИРАЕТ существующее содержимое (один раз) при открытии

a — append
- добавление в конец
- старое содержимое сохраняется
- создаёт файл, если его нет

x — exclusive creation
- создаёт только новый файл
- если файл существует -> FileExistsError

b — binary
- работа с bytes вместо str (если файл не текстовый, например картинка)
- комбинируется с другими режимами:
  rb, wb, ab, xb

Без b используется текстовый режим.
Для текста обычно указывают encoding.
Для binary encoding не нужен.
```
### Кодировка и UTF-8
```python
Текстовый файл физически хранит bytes.

При чтении:
bytes -> декодирование -> str

При записи:
str -> кодирование -> bytes

open("config.txt", "r", encoding="utf-8")

encoding указывает правило преобразования bytes <-> str.

Для обычных текстовых файлов backend-проекта обычно использовать UTF-8.
Лучше указывать encoding явно, потому что системная кодировка
может отличаться на разных компьютерах.

Неправильная кодировка может вызвать UnicodeDecodeError
или некорректно отображённый текст.

В binary-режиме:
open("image.png", "rb")
работаем напрямую с bytes, encoding не используется.

str.encode("utf-8")   -> str в bytes
bytes.decode("utf-8") -> bytes в str
```
### Чтение файла
```python
file.read(size=-1)
- читает всё оставшееся содержимое
- возвращает str в текстовом режиме
- size ограничивает количество читаемых символов

file.readline(size=-1)
- читает одну следующую строку
- обычно сохраняет \n
- в конце файла возвращает ""

file.readlines(hint=-1)
- читает оставшиеся строки
- возвращает list[str]
- hint мягко ограничивает количество символов, не режет строки. то есть readlines(1000) будет чистать строки, пока на конец строки не будет символов больше хинт
Построчно обычно удобно:

for line in file:
    ...

Так не нужно заранее загружать весь файл в список.

У файлового объекта есть текущая позиция.
После read() до конца следующий read() вернёт "",
потому что позиция уже в конце файла.

текущую позицию можно сбросить на начало через закрытие и повторное открытие(кроме режима a), либо через file.seek(0)
```
### Запись в файл
```python
file.write(string)
- записывает str
- возвращает количество записанных символов
- НЕ добавляет \n автоматически

file.write("started\n")
file.write("finished\n")


file.writelines(lines)
- принимает iterable строк
- записывает строки подряд
- НЕ добавляет \n самостоятельно

file.writelines([
    "started\n",
    "finished\n",
])

Режим w:
- старый файл очищается при открытии

Режим a:
- новые данные дописываются в конец

Запись также изменяет текущую позицию файла.
```
### with - чтобы ошибка не помешала закрыть файл, автоматическое закрытие файла
```python
with open("file.txt", "r", encoding="utf-8") as file:
    text = file.read()

with:
- получает файловый объект;
- сохраняет его после as;
- после выхода из блока автоматически закрывает файл;
- закрывает его даже при исключении внутри блока.

После with имя file может ещё существовать,
но сам файл уже закрыт и читать/писать через него нельзя.

Прочитанные данные остаются обычными объектами Python:

with open("file.txt", encoding="utf-8") as file:
    text = file.read()

# здесь file закрыт
# text всё ещё доступен
```
## <mark style="color:#e1d123ff">json</mark> — работа с универсальным представлением данных
### Импорт
```python
import json
```

### json<mark style="color:#e1d123ff">.load</mark> / json<mark style="color:#e1d123ff">.loads</mark> / json<mark style="color:#e1d123ff">.dump</mark> / json<mark style="color:#e1d123ff">.dumps</mark> — четыре функции для обмена JSON и Python-объектами
- json<mark style="color:#e1d123ff">.loads</mark>(str) — <mark style="color:#e1d123ff">JSON-строка</mark> -> <mark style="color:#a3be8c">Python-объект</mark>: читает JSON из строки и возвращает словарь, список, строку, число, bool или None.
- json<mark style="color:#e1d123ff">.load</mark>(file) — <mark style="color:#81a1c1">JSON-файл</mark> -> <mark style="color:#a3be8c">Python-объект</mark>: читает JSON из уже открытого файла.
- json<mark style="color:#e1d123ff">.dumps</mark>(obj) — <mark style="color:#a3be8c">Python-объект</mark> -> <mark style="color:#e1d123ff">JSON-строка</mark>.
- json<mark style="color:#e1d123ff">.dump</mark>(obj, file) — <mark style="color:#a3be8c">Python-объект</mark> -> <mark style="color:#81a1c1">JSON-файл</mark>; записывает данные в уже открытый файл.

В json<mark style="color:#e1d123ff">.dump</mark>() и json<mark style="color:#e1d123ff">.dumps</mark>():
- <mark style="color:#b48ead">ensure_ascii=True</mark> по умолчанию заменяет не-ASCII символы на последовательности \uXXXX. <mark style="color:#b48ead">ensure_ascii=False</mark> оставляет их читаемыми. Это не меняет кодировку файла; при обратном json<mark style="color:#e1d123ff">.loads</mark>() получаются те же Python-значения.
- <mark style="color:#b48ead">indent=2</mark> добавляет отступы и переносы строк для читаемого JSON. По умолчанию (<mark style="color:#b48ead">indent=None</mark>) JSON записывается компактно.

### <mark style="color:#e1d123ff">JSON-строка</mark> -> <mark style="color:#a3be8c">Python-объект</mark>: json<mark style="color:#e1d123ff">.loads</mark>(str)
<mark style="color:#f03d4fff">Строка должна содержать валидный JSON.</mark> В JSON строки и ключи пишутся в двойных кавычках, а логические значения и отсутствие значения — строчными <mark style="color:#e1d123ff">true</mark>, <mark style="color:#e1d123ff">false</mark>, <mark style="color:#e1d123ff">null</mark>. Корнем JSON может быть не только объект, но и массив, строка, число или логическое значение.

Внешние кавычки могут быть одинарными: это синтаксис <mark style="color:#a3be8c">Python-строки</mark>. Внутри неё всё равно должен быть <mark style="color:#e1d123ff">JSON-синтаксис</mark>.
```python
json.loads('[1, 2, 3]')                    # [1, 2, 3] — list
json.loads('"hello"')                     # 'hello' — str
json.loads('42')                           # 42 — int
json.loads('{"id": 42, "active": true}')  # {'id': 42, 'active': True}
```
<mark style="color:#a3be8c">Python-словарь</mark> — это не <mark style="color:#e1d123ff">JSON-строка</mark>. В JSON-варианте нужны двойные кавычки и true:
```python
json.loads('{"id": 42, "active": True}')
# JSONDecodeError: в JSON должно быть true, а не True
```

### <mark style="color:#81a1c1">JSON-файл</mark> -> <mark style="color:#a3be8c">Python-объект</mark>: json<mark style="color:#e1d123ff">.load</mark>(file)
Аргумент file — <mark style="color:#f03d4fff">уже открытый файловый объект</mark>, а не путь к файлу.
```python
import json

with open("user.json", "r", encoding="utf-8") as f:
    data = json.load(f)  # в файле: {"id": 42, "active": true}

user_id = data["id"]  # data — обычный Python-словарь; в нём active будет True
```

### <mark style="color:#a3be8c">Python-объект</mark> -> <mark style="color:#e1d123ff">JSON-строка</mark>: json<mark style="color:#e1d123ff">.dumps</mark>(obj)
Функция принимает Python-объект и возвращает строку с валидным JSON. <mark style="color:#a3be8c">Python-словарь</mark> с одинарными кавычками сам по себе не является <mark style="color:#e1d123ff">JSON-текстом</mark>; при сериализации синтаксис преобразуется:
```python
data = {'id': 42, 'active': True}
text = json.dumps(data)
# '{"id": 42, "active": true}'
```
json<mark style="color:#e1d123ff">.dumps</mark>() сериализует переданное значение, но <mark style="color:#f03d4fff">не разбирает строку как JSON</mark>. Если передать невалидный текст как обычную Python-строку, он станет JSON-строкой, а не словарём:
```python
invalid_text = "{'name': 'Tim'}"
encoded_text = json.dumps(invalid_text)
json.loads(encoded_text)  # вернётся исходная строка, не словарь
```

### <mark style="color:#a3be8c">Python-объект</mark> -> <mark style="color:#81a1c1">JSON-файл</mark>: json<mark style="color:#e1d123ff">.dump</mark>(obj, file)
Функция сразу записывает объект в открытый файл. Вторым аргументом передаётся именно файловый объект:
```python
import json

data = {
    "id": 42,
    "active": True,
}

with open("release.json", "w", encoding="utf-8") as file:
    json.dump(data, file)  # в файле теперь лежит {"id": 42, "active": true}
```

### Пример в реальном коде — отфильтровать список и записать одним JSON-документом
Если вызывать json<mark style="color:#e1d123ff">.dump</mark> отдельно для каждого пользователя, в файл последовательно запишется несколько JSON-значений без разделителей. Это не будет одним валидным JSON-документом.
```python
import json
from pathlib import Path

users_sample = [
    {"id": 1, "name": "Ann", "active": True},
    {"id": 2, "name": "Bob", "active": False},
]

def save_active_users_bad(users: list[dict], path: Path) -> None:
    with open(path, "a", encoding="utf-8") as file:
        # ВОТ ТАК НЕ РАБОТАЕТ: несколько JSON последовательно записывается в файл
        for user in users:
            if user["active"]:
                json.dump(user, file, ensure_ascii=False, indent=2)


def save_active_users(users: list[dict], path: Path) -> None:
    # НУЖНО ЗАРАНЕЕ СФОРМИРОВАТЬ JSON-СОВМЕСТИМЫЙ ОБЪЕКТ И ЗАПИСАТЬ ЗА ОДИН РАЗ
    active_users = [user for user in users if user["active"]]
    with open(path, "w", encoding="utf-8") as file:
        json.dump(active_users, file, ensure_ascii=False, indent=2)

save_active_users(users_sample, Path("active_users.json"))
```

### <mark style="color:#e1d123ff">JSON-совместимые типы</mark> — Python -> JSON
| Python | JSON |
| --- | --- |
| <mark style="color:#a3be8c">dict</mark> | <mark style="color:#e1d123ff">object</mark> |
| <mark style="color:#a3be8c">list</mark> | <mark style="color:#e1d123ff">array</mark> |
| <mark style="color:#a3be8c">tuple</mark> | <mark style="color:#e1d123ff">array</mark> |
| <mark style="color:#a3be8c">str</mark> | <mark style="color:#e1d123ff">string</mark> |
| <mark style="color:#a3be8c">int</mark>, <mark style="color:#a3be8c">float</mark> | <mark style="color:#e1d123ff">number</mark> |
| <mark style="color:#a3be8c">True</mark>, <mark style="color:#a3be8c">False</mark> | <mark style="color:#e1d123ff">true</mark>, <mark style="color:#e1d123ff">false</mark> |
| <mark style="color:#a3be8c">None</mark> | <mark style="color:#e1d123ff">null</mark> |

Все вложенные значения тоже должны быть JSON-совместимыми. Например, <mark style="color:#f03d4fff">set</mark> и обычный объект класса напрямую сериализовать нельзя:
```python
json.dumps({"tags": {"python"}})
# TypeError
```

<mark style="color:#a3be8c">tuple</mark> сериализуется как JSON-массив, а при обратном json<mark style="color:#e1d123ff">.loads</mark>() возвращается <mark style="color:#a3be8c">list</mark>, не tuple:
```python
text = json.dumps((10, 20))
# '[10, 20]'
json.loads(text)
# [10, 20]
```

Ключи JSON-объекта должны быть строками. При сериализации поддерживаемый <mark style="color:#a3be8c">Python-ключ</mark> другого базового типа, например 42, станет строкой <mark style="color:#e1d123ff">"42"</mark>:
```python
text = json.dumps({42: "answer"})
# '{"42": "answer"}'

json.loads("42")    # 42 — int
json.loads('"42"')  # '42' — str
```

### <mark style="color:#a3be8c">dataclass</mark> и обычный class -> <mark style="color:#e1d123ff">JSON-совместимые данные</mark>
#### dataclasses<mark style="color:#e1d123ff">.asdict</mark>(obj, *, dict_factory=dict) — словарь из полей датакласса
asdict(obj) рекурсивно собирает поля датакласса в словарь. <mark style="color:#f03d4fff">Это ещё не гарантирует JSON-совместимость</mark>: set, Path, datetime и другие неподдерживаемые типы нужно преобразовать отдельно.
```python
from dataclasses import dataclass, asdict

@dataclass
class User:
    id: int
    name: str
    active: bool

user = User(
    id=42,
    name="Tim",
    active=True,
)
data = asdict(user)
# {'id': 42, 'name': 'Tim', 'active': True}
json.dumps(data)
# '{"id": 42, "name": "Tim", "active": true}'
```
Вложенные датаклассы тоже преобразуются: если значение поля — другой датакласс, оно станет вложенным словарём.

#### <mark style="color:#a3be8c">Обычный class</mark> -> <mark style="color:#e1d123ff">JSON</mark> — напрямую нельзя
json<mark style="color:#e1d123ff">.dumps</mark>(user_obj) не сериализует экземпляр обычного класса автоматически. Сначала нужно подготовить JSON-совместимые данные:

1. <mark style="color:#a3be8c">Явно создать словарь</mark> — можно выбрать только нужные поля.
```python
data = {
    "user_id": user.user_id,
    "name": user.name,
}
json.dumps(data)
```

2. <mark style="color:#a3be8c">Вынести преобразование в отдельную функцию</mark>.
```python
def user_to_dict(user):
    return {
        "user_id": user.user_id,
        "name": user.name,
    }

json.dumps(user_to_dict(user))
```

3. Использовать user.<mark style="color:#d08770">__dict__</mark> — <mark style="color:#d08770">нежелательный вариант</mark>: могут попасть лишние поля, например пароли; у класса с __slots__ атрибут __dict__ может отсутствовать. Вложенные значения всё равно должны быть JSON-совместимыми.
```python
json.dumps(user.__dict__)
```

## <mark style="color:#a3be8c">collections</mark> — удобные подклассы коллекций

### <mark style="color:#e1d123ff">defaultdict</mark>(<mark style="color:#b48ead">default_factory=None</mark>) — словарь с автоматическим значением для нового ключа

```python
from collections import defaultdict

counts = defaultdict(int)
counts["python"] += 1  # сначала int() -> 0, затем значение становится 1
```

- При чтении отсутствующего ключа через квадратные скобки вызывается заданная <mark style="color:#b48ead">default_factory</mark>, а результат сохраняется в словаре. Если фабрики нет, возникает <mark style="color:#f03d4fff">KeyError</mark>.
- Фабрикой могут быть, например, <mark style="color:#b48ead">int</mark> (даёт 0) и <mark style="color:#b48ead">list</mark> (даёт пустой список).
- При обычной записи нового ключа значение задаётся справа от <mark style="color:#e1d123ff">=</mark>.
- <mark style="color:#f03d4fff">Даже простое чтение отсутствующего ключа меняет словарь.</mark> Когда фабрика задана, <mark style="color:#f03d4fff">try/except KeyError</mark> такое чтение не остановит.

Собирать значения в группы по ключу:

```python
from collections import defaultdict

users = [
    {"name": "Ann", "role": "admin"},
    {"name": "Bob", "role": "user"},
    {"name": "Kate", "role": "admin"},
]

by_role = defaultdict(list)
for user in users:
    by_role[user["role"]].append(user["name"])

# {'admin': ['Ann', 'Kate'], 'user': ['Bob']}
```

#### Своя функция default_factory

```python
from collections import defaultdict

def counter_factory():
    value = 0

    def next_value():
        nonlocal value
        value += 1
        return value

    return next_value

values = defaultdict(counter_factory())  # вызов вернёт функцию для default_factory
values["first"]   # 1
values["second"]  # 2
```

- Обычную функцию передают без вызова: <mark style="color:#b48ead">defaultdict(list)</mark>.
- Если функция-фабрика возвращает другую функцию, внешнюю вызывают один раз, чтобы получить <mark style="color:#b48ead">default_factory</mark>.

#### Значение по умолчанию зависит от ключа

```python
class UserDict(dict):
    def __missing__(self, missing_key):
        value = f"value for {missing_key} is missing"
        self[missing_key] = value
        return value

dict_obj = UserDict()
dict_obj["anykey"]  # 'value for anykey is missing'; значение добавится в словарь
```

- <mark style="color:#e1d123ff">default_factory</mark> вызывается без ключа. Чтобы использовать имя отсутствующего ключа, переопределяют <mark style="color:#e1d123ff">__missing__</mark> у подкласса <mark style="color:#e1d123ff">dict</mark>.
- <mark style="color:#e1d123ff">__missing__</mark> вызывается при обращении через <mark style="color:#b48ead">dict_obj[key]</mark>; <mark style="color:#b48ead">dict_obj.get(key)</mark> его не вызывает.

### <mark style="color:#e1d123ff">Counter</mark>(<mark style="color:#b48ead">iterable=None, /, **kwargs</mark>) — словарь для подсчёта одинаковых элементов

```python
from collections import Counter

items = ["python", "sql", "python", "git", "python"]
counts = Counter(items) #Counter({'python': 3, 'sql': 1, 'git': 1})

counts["java"]  # 0; отсутствующий ключ не добавится
```

- Ключ — элемент, значение — сколько раз он встретился.
- На вход можно передать итерируемый объект, словарь с готовыми количествами или именованные количества.
- Например: <mark style="color:#e1d123ff">Counter</mark>(<mark style="color:#b48ead">python=5, sql=2</mark>). Именованные количества должны быть допустимыми именами переменных.
- В отличие от <mark style="color:#e1d123ff">defaultdict</mark>, чтение отсутствующего ключа возвращает <mark style="color:#b48ead">0</mark> и не добавляет его.

#### Основные методы

```python
from collections import Counter

counts = Counter("abacab")

counts.most_common(2)      # [('a', 3), ('b', 2)]
counts.update(["a", "c"])  # прибавляет количества к текущим
counts.subtract({"a": 1, "b": 5})  # вычитает; значения могут стать отрицательными
list(counts.elements())    # повторяет элементы по их положительному количеству
```

- <mark style="color:#e1d123ff">most_common</mark>(<mark style="color:#b48ead">n=None</mark>) → список пар (элемент, количество); с <mark style="color:#b48ead">n</mark> вернёт первые <mark style="color:#b48ead">n</mark>.
- <mark style="color:#e1d123ff">update</mark>(<mark style="color:#b48ead">iterable=None, \*\*kwargs</mark>) прибавляет количества. Обычный словарь через <mark style="color:#e1d123ff">update</mark>() заменяет значения.
- <mark style="color:#e1d123ff">subtract</mark>(<mark style="color:#b48ead">iterable=None, \*\*kwargs</mark>) вычитает количества; отрицательные значения сохраняются.
- <mark style="color:#e1d123ff">elements</mark>() возвращает итератор, повторяющий каждый элемент указанное число раз. Нулевые и отрицательные количества пропускаются.

### <mark style="color:#e1d123ff">deque</mark>(<mark style="color:#b48ead">iterable=(), maxlen=None</mark>) — очередь с добавлением и удалением с обоих концов

```python
from collections import deque

tasks = deque(["send_email", "generate_report"])
tasks.append("cleanup")  # добавить справа
current = tasks.popleft()  # забрать слева: 'send_email'
```

- Подходит для очереди: добавлять справа и забирать слева.
- Доступ по индексу есть, но около середины он медленнее; для частого доступа по индексам удобнее обычный <mark style="color:#e1d123ff">list</mark>.
#### Ограничение размера через maxlen

```python
from collections import deque

recent = deque([1, 2, 3], maxlen=3)
recent.append(4)      # deque([2, 3, 4])
recent.appendleft(1)  # deque([1, 2, 3])
```

- <mark style="color:#b48ead">maxlen</mark> ограничивает размер. При переполнении новые элементы добавляются, а элементы с противоположного конца удаляются.

#### Основные методы

```python
from collections import deque

q = deque([1, 2, 3, 4])

q.append(5)      # добавить справа
q.pop()          # удалить и вернуть справа
q.appendleft(0)  # добавить слева
q.popleft()      # удалить и вернуть слева

q.extend([5, 6])       # добавить несколько элементов справа
q.extendleft([-1, -2]) # добавить слева в обратном порядке

q.rotate(1)   # сдвинуть вправо: последний элемент станет первым
q.rotate(-1)  # сдвинуть влево: первый элемент станет последним
```

- <mark style="color:#e1d123ff">append</mark>(<mark style="color:#b48ead">x</mark>) / <mark style="color:#e1d123ff">pop</mark>() — добавить и удалить справа.
- <mark style="color:#e1d123ff">appendleft</mark>(<mark style="color:#b48ead">x</mark>) / <mark style="color:#e1d123ff">popleft</mark>() — добавить и удалить слева.
- <mark style="color:#e1d123ff">extend</mark>(<mark style="color:#b48ead">iterable</mark>) / <mark style="color:#e1d123ff">extendleft</mark>(<mark style="color:#b48ead">iterable</mark>) — добавить несколько элементов справа или слева. При <mark style="color:#e1d123ff">extendleft</mark> порядок элементов становится обратным.
- <mark style="color:#e1d123ff">rotate</mark>(<mark style="color:#b48ead">n=1</mark>) сдвигает очередь: положительное <mark style="color:#b48ead">n</mark> — вправо, отрицательное — влево.
- Удаление элемента из пустой очереди через <mark style="color:#e1d123ff">pop</mark>() или <mark style="color:#e1d123ff">popleft</mark>() вызывает <mark style="color:#f03d4fff">IndexError</mark>.
## <mark style="color:#e1d123ff">datetime</mark> — модуль стандартной библиотеки для работы с датами, временем и промежутками между моментами
### Импорт и Основные типы - каждый тип требует свой импорт
```python
from datetime import date, datetime, time, timedelta, timezone
```
- <mark style="color:#e1d123ff">date</mark> — календарная дата без времени и часового пояса.
- <mark style="color:#e1d123ff">datetime</mark> — дата и время; с часовым поясом описывает конкретный момент.
- <mark style="color:#e1d123ff">time</mark> — время суток без календарной даты.
- <mark style="color:#e1d123ff">timedelta</mark> — длительность или разница между датами и моментами.
- <mark style="color:#e1d123ff">timezone</mark> — часовой пояс с фиксированным смещением от UTC.


### <mark style="color:#e1d123ff">date</mark> — календарная дата
Создание: `date(year, month, day)`.

- `date.today()` → `date` — текущая локальная дата.
- `date.fromisoformat(date_string)` → `date` — дата из строки ISO, например `2026-08-30`.
- `date.fromtimestamp(timestamp)` → `date` — локальная дата для Unix timestamp.
- `date_obj.isoformat()` → `str` — строка вида `YYYY-MM-DD`.
- `date_obj.replace(year=..., month=..., day=...)` → `date` — новая дата; исходный объект не меняется.
- `date_obj.weekday()` → `int` — день недели: от `0` (понедельник) до `6` (воскресенье).

Unix timestamp — количество секунд с `1970-01-01 00:00:00 UTC`.

```python
order_date = date(2026, 8, 30)
order_date.isoformat()  # '2026-08-30'
```

### <mark style="color:#e1d123ff">datetime</mark> — дата и время
Создание: `datetime(year, month, day, hour=0, minute=0, second=0, microsecond=0, tzinfo=None, *, fold=0)`. `microsecond` задаёт микросекунды, `tzinfo` — часовой пояс, `fold` помогает различить повторяющееся время при переводе часов.

Если `tzinfo=None`, объект <mark style="color:#b48ead">naive</mark> — в нём не задан часовой пояс. Объект <mark style="color:#b48ead">aware</mark> содержит часовой пояс с определённым смещением относительно UTC.

- `datetime.now(tz=None)` → `datetime` — текущее локальное время без пояса; с `tz` возвращает момент в указанной зоне.
- `datetime.today()` → `datetime` — текущее локальное время без часового пояса.
- `datetime.fromisoformat(date_string)` → `datetime` — разбирает ISO-строку.
- `datetime.strptime(date_string, format)` → `datetime` — разбирает строку по заданному формату.
- `datetime.fromtimestamp(timestamp, tz=None)` → `datetime` — создаёт дату и время из Unix timestamp; без `tz` использует локальное время.
- `moment.date()` / `moment.time()` → `date` / `time` — извлекают дату или время суток.
- `moment.astimezone(tz)` → `datetime` — переводит тот же момент в другой часовой пояс.
- `moment.replace(...)` → `datetime` — создаёт копию с изменёнными частями.

<mark style="color:#f03d4fff">`datetime.utcnow()` возвращает naive-время UTC; начиная с Python 3.12 метод устарел.</mark> Для текущего времени UTC используй `datetime.now(timezone.utc)`.
### <mark style="color:#e1d123ff">timezone</mark> и региональные часовые пояса
`timezone` из `datetime` описывает только <mark style="color:#b48ead">фиксированное смещение</mark> от UTC. Сам класс не принимает строку вроде `"+03:00"`: ему нужен объект `timedelta`, но создавать отдельную переменную для него не нужно.
#### UTC — готовый пояс
`timezone.utc` — готовый объект UTC; в Python 3.11+ есть также короткий псевдоним `UTC`.
```python
datetime.now(timezone.utc)

from datetime import UTC
datetime.now(UTC)
```
#### Фиксированный оффсет — без отдельной переменной
Смещение можно записать прямо в `timedelta(...)` внутри `timezone(...)`, без отдельной переменной:
```python
datetime.now(timezone(timedelta(hours=3)))       # UTC+03:00
datetime.now(timezone(timedelta(hours=-5, minutes=-30)))  # UTC-05:30
```
Можно сразу указать этот пояс при создании объекта:
```python
moment = datetime(2026, 11, 18, 15, 37, tzinfo=timezone(timedelta(hours=3)))
```
Такой вариант подходит, если известен только оффсет. Он <mark style="color:#f03d4fff">не учитывает переходы на летнее время и исторические изменения</mark>.

#### Оффсет уже записан в строке
Если входная строка содержит `+03:00`, `datetime.fromisoformat(...)` сам создаст объект с соответствующим фиксированным поясом. `Z` поддерживается начиная с Python 3.11:
```python
moment = datetime.fromisoformat("2026-11-18T15:37:00+03:00")
```
Для строки с произвольным форматом тот же оффсет можно разобрать через `%z` в `datetime.strptime(...)`.
#### Локальный пояс компьютера
`datetime.now().astimezone()` возвращает текущее локальное время с поясом, который настроен в операционной системе. Это удобно для <mark style="color:#a3be8c">текущего времени на своём компьютере</mark>; конкретное имя зоны, например `Europe/Moscow`, здесь не задаётся.
#### Региональный пояс по имени
`zoneinfo.ZoneInfo("Europe/Moscow")` учитывает правила IANA для указанного региона, включая их изменения. Сам модуль `zoneinfo` входит в стандартную библиотеку, но база таких правил берётся из системы или пакета `tzdata`; на Windows часто нужно установить пакет отдельно.

```python
from zoneinfo import ZoneInfo

moment = datetime.now(ZoneInfo("Europe/Moscow"))
```

Если `ZoneInfo(...)` выдаёт `ZoneInfoNotFoundError`, в текущем окружении нет базы часовых поясов; установи её командой `python -m pip install tzdata`.
Основные методы `tzinfo` обычно вызываются через объект `datetime`:
- `moment.utcoffset()` → `timedelta` — смещение относительно UTC.
- `moment.tzname()` → `str` — название зоны.
- `moment.dst()` → `timedelta` — смещение летнего времени или `None`, если оно не применяется.

### <mark style="color:#e1d123ff">timedelta</mark> — промежуток времени
Создание через именованные аргументы: `timedelta(days=..., hours=..., minutes=..., seconds=...)`. Объект хранит длительность, а не календарный месяц или конкретную дату.

- `period.total_seconds()` → `float` — вся длительность в секундах.
- `datetime + timedelta` и `datetime - timedelta` → `datetime`.
- `datetime - datetime` → `timedelta`.

```python
created_at = datetime(2026, 8, 30, 12, tzinfo=timezone.utc)
lifetime = timedelta(hours=24)
expires_at = created_at + lifetime

check_time = datetime(2026, 8, 30, 13, tzinfo=timezone.utc)
remaining = expires_at - check_time
is_active = check_time < expires_at
```

### <mark style="color:#e1d123ff">time</mark> — время суток
Создание: `time(hour=0, minute=0, second=0, microsecond=0, tzinfo=None, *, fold=0)`. Без даты само по себе не задаёт конкретный момент.

- `time_obj.isoformat(timespec='auto')` → `str` — строка ISO с выбранной точностью.
- `time_obj.strftime(format)` → `str` — строка по заданному формату.
- `time_obj.replace(hour=..., minute=...)` → `time` — новая копия с изменёнными частями.
### Преобразование <mark style="color:#e1d123ff">объект datetime</mark> -> <mark style="color:#a3be8c">строка</mark>
Перевести можно разными путями. Под объектом datetime <mark style="color:#d08770">подразумевается любой объект времени - date, time, datetime,  timedelta и т.д.</mark>
#### <mark style="color:#e1d123ff">str</mark>(datetime) и <mark style="color:#81a1c1">print</mark>(datetime) - <mark style="color:#d08770">Представление __str__</mark>
<mark style="color:#e1d123ff">str и print</mark> - обе функции вызывают метод <mark style="color:#e1d123ff">__str__</mark> у объекта datetime
```python
moment = datetime.now(tz=timezone.utc)

print(moment)
#2026-11-18 15:37:06.262430+00:00
                                  ----- вызывают один и тот же метод, поэтому вид идентичный
str(moment)                           
#2026-11-18 15:37:06.262430+00:00
```

#### datetime<mark style="color:#e1d123ff">.isoformat</mark>(sep: str = "T", timespec: str = "auto") - <mark style="color:#d08770">ISO-вид</mark>
<mark style="color:#e1d123ff">isoformat</mark>() - встроенный метод с сепаратором Т. Сепаратор можно заменить только на <mark style="color:#f03d4fff">один символ юникода</mark> - убрать или добавить больше одного нельзя. timespec(ограничение точности) должен быть указан во множественном числе - <mark style="color:#a3be8c">'hours'/"minutes"/"seconds"</mark> и тд
```python
moment.isoformat(timespec='minutes')
#2026-11-18T15:48+00:00

moment.isoformat()
#2026-11-18 15:48:24.457210+00:00
```
#### datetime.<mark style="color:#e1d123ff">strftime</mark>(format: str) - <mark style="color:#d08770">Произвольный вид</mark>
<mark style="color:#e1d123ff">strftime</mark>() переводит объект в строку сразу по формату.  
Обратная операция перевода форматированной даты в объект (string <mark style="color:#b48ead">parse</mark> time): <mark style="color:#e1d123ff">strptime</mark>(date_str, format: str). format представляет собой строку с %-шаблонами для дня, месяца и тд. 
%Y - xxxx год а %y - xx год. 
`%m` — месяц, `%d` — день, `%H` — часы, `%M` — минуты, `%S` — секунды
`%f` — микросекунды; `%p` — AM/PM;
```python
moment.strftime('%d.%m.%yy текст')
#18.11.26y текст - шаблон принимает оодну букву
moment.strftime('%y%y%%')
#2626% - можно оперировать как угодно, можно экранировать сам символ %
```



### Преобразование <mark style="color:#a3be8c">строка</mark> -> <mark style="color:#e1d123ff">объект datetime</mark>
Обратная операция — разобрать строку по шаблону и создать объект. Строка и format должны соответствовать друг другу.
#### datetime.<mark style="color:#e1d123ff">strptime</mark>(date_str, format) - <mark style="color:#d08770">объект из строки произвольного формата</mark>
<mark style="color:#e1d123ff">strptime</mark>() — метод класса, который разбирает строку по %-шаблонам и возвращает объект `datetime`.
```python
date_str = "18.11.2026 15:37"
moment = datetime.strptime(date_str, "%d.%m.%Y %H:%M")
#datetime(2026, 11, 18, 15, 37)
```
Чтобы получить только дату или время, можно взять соответствующую часть результата:
```python
date_str = "18.11.2026"
date_value = datetime.strptime(date_str, "%d.%m.%Y").date()
#date(2026, 11, 18)

time_str = "15:37"
time_value = datetime.strptime(time_str, "%H:%M").time()
#time(15, 37)
```
Начиная с Python 3.14, дату и время можно разбирать напрямую через `date.strptime(...)` и `time.strptime(...)`.
#### <mark style="color:#e1d123ff">fromisoformat</mark>() - <mark style="color:#d08770">Объект из ISO-строки</mark> 
Если строка уже записана в ISO-формате, можно обойтись без %-шаблона. Метод есть у классов `date`, `time` и `datetime`.
```python
date_value = date.fromisoformat("2026-11-18")
#datetime.date(2026, 11, 18) - других данных нет, но это объект
time_value = time.fromisoformat("15:37:06")
moment = datetime.fromisoformat("2026-11-18T15:37:06+00:00")
```
`%z` в шаблоне `strptime` разбирает смещение часового пояса и создаёт <mark style="color:#b48ead">aware datetime</mark>. Если в строке нет часового пояса, результат будет <mark style="color:#b48ead">naive</mark>.
Если строка не соответствует шаблону, появится <mark style="color:#f03d4fff">ValueError</mark>.
### <mark style="color:#f03d4fff">Ловушки</mark>
- <mark style="color:#f03d4fff">Не смешивай naive и aware `datetime` при упорядоченном сравнении или вычитании.</mark>
- `replace(tzinfo=...)` прикрепляет пояс, но <mark style="color:#f03d4fff">не переводит</mark> время. Для перевода того же момента используй `astimezone(...)`.
- `timedelta(days=30)` — ровно 30 дней, а не следующий календарный месяц.
- `timezone(...)` задаёт фиксированное смещение; для региональных правил часового пояса используй `zoneinfo.ZoneInfo`.

##  functools модуль ст.библ. Набор функций высшего порядка, работающих над другими функциями
### partial - заранее определить часть аргументов в функции и вызывать через функцию более высокого порядка
```python 
partial(func, /, *args, **keywords) #func сама фугкция, *args заранее передаваемые позиционные аргументы, **kwargs заранее передаваемые именованные

Пример в коде:
from functools import partial

def multiply(left, right):
	return left * right

double = partial(multiply, 2) # передали как позиционный аргумент
triple = partial(multiply, right=3) # передали как именованный

print(double(5))# 10
print(triple(4))# 12
```
### cache и lru_cache - декораторы для сохранения результатов вывода функции
```python
Кэш хранит связь: Аргументы функции --> вычисленный результат
Аргументы должны быть хэшируемыми(как ключи словаря, list,dict,set - не подходят)

Зачем: если функция долго работает и всегда отдает один и тот же результат при одинаковых вводных, чтобы не вычислять ее повторно

сache - декоратор с неограниченным кэшем. 
	from functools import cache
	
	@cache
	def square(number):
	    print("вычисление")
	    return number * number
	
	
	print(square(4))  # вычисление → 16
	print(square(4))  # только 16: результат взят из кэша
	print(square(5))  # вычисление → 25

lru_cache(maxsize=128) - тоже самое, но с ограничением на количество результатов. Использовавшиеся давнее всего - удаляются (least recently used - lru)
по умолчанию maxsize=128, при указании без аргумента (@lru_cache)
	from functools import lru_cache
	
	@lru_cache(maxsize=2)
	def multiply_by_ten(number):
	    print(f"вычисление для {number}")
	    return number * 10
	
	
	multiply_by_ten(1)  # вычисление для 1
	multiply_by_ten(2)  # вычисление для 2
	multiply_by_ten(1)  # результат уже есть в кэше
	multiply_by_ten(3)  # кэш заполнен, удаляется давно не использовавшийся результат
	multiply_by_ten(2)  # вычисляется заново, потому что 2 уже удалили

Методы функции с этими декораторами:
	function.cache_info()   # статистика попаданий и промахов
		hits      — сколько раз результат взяли из кэша
		misses    — сколько раз функцию пришлось реально выполнить
		maxsize   — установленный лимит
		currsize  — текущее количество сохранённых результатов
	function.cache_clear()  # очистить кэш
	function.cache_parameters()  # узнать maxsize и typed
```

## itertools - модуль со вспомогательными инструментами для итераторов
### chain - последовательный итератор из нескольких итерируемых объектов
```python
itertools.chain(*iterables) - объединение нескольких итерируемых объектов
	*iterables - любое количество позиционных аргументов, каждый аргумент должен быть итерируемым.
	возвращается итератор
	исходные объекты не изменяются

	from itertools import chain


	first_batch = [1, 2]
	second_batch = (3, 4)
	
	numbers = chain(first_batch, second_batch)
	
	print(list(numbers))  # [1, 2, 3, 4]

itertools.chain.from_iterable(iterable) - обхединение объектов, которые находятся внутри одного объекта
	from itertools import chain
	
	batches = [
	    [1, 2],
	    [3, 4],
	    [5, 6],
	]
	
	numbers = chain.from_iterable(batches)
	
	print(list(numbers))  # [1, 2, 3, 4, 5, 6]

chain([1, 2], [3, 4])
# несколько источников передаются отдельными аргументами

chain.from_iterable( [[1, 2], [3, 4]] ) 
# один источник содержит внутри несколько источников
```
### combinations комбинации объектов из одного источника
```python
intertools.combinations(iterable, r)

получает итерируемый объект и отдает кортеж из r его элементов, с уникальными комбинациям
порядок не влияет - только уникальные комбинации
учитывается позиция, а не содержимое - то же значение считается другим элементом

в отличие от product, комбинируются не две копии исходного объекта, а допустимые внутри одного объекта 
комбинации из r элементов
items = ["A", "B", "C"]

print(list(product(items, repeat=2)))
# [
#     ('A', 'A'), ('A', 'B'), ('A', 'C'),
#     ('B', 'A'), ('B', 'B'), ('B', 'C'),
#     ('C', 'A'), ('C', 'B'), ('C', 'C'),
# ]

print(list(combinations(items, 2)))
# [
#     ('A', 'B'),
#     ('A', 'C'),
#     ('B', 'C'),
# ]
```
### product - итератор всех возможных комбинаций из нескольких итерируемых объектов
```python
itertools.product(*iterables, repeat=1)
получает несколько итерируемых объектов и возвращает итератор из кортежей со всеми возможными комбинациями 

repeat позволяет использовать один объект repeat раз, как если бы его несколько раз добавили в аргументы. 

ВАЖНО! product потребляет входящие элементы и сохраняет их значения - поэтому вход должен быть конечным, а большие источники могут занять много памяти

a = ['a','b'] b= [1,2]
print(list(product(a,b)))
# [
#     ('a', 1),
#     ('a', 2),
#     ('b', 1),
#     ('b', 2),
# ]

```

## Полезные стандартные функции
### operator.itemgetter - вызываемый объект для извлечения элементов по индексу, срезу или ключу
Удобная функция для передачи как ключ сортировки, поскольку это вызываемый объект. 
Требует создания экземпляра с инкапсуляцией фильтра для извлечения
```python
from operator import itemgetter

get_second = itemgetter(1) # извлекает по индексу 1
get_second(["a", "b", "c"]) # 'b'

# Сортировка списка словарей по ключу 
users = [ {"name": "Анна", "age": 28}, {"name": "Иван", "age": 22}, ] 

by_age = sorted(users, key=itemgetter("age")) # передаем как функцию для сортировки
```
### reversed(seq) - возвращает обратный итератор
### <mark style="color:#e1d123ff">getatr</mark>(obj, atr_name\[, default]) - получение объекта из атрибута
- `object` — объект, у которого запрашивается атрибут.
- `name` — имя атрибута в виде строки.
- `default` — необязательное значение, возвращаемое при отсутствии атрибута. Без него возникает `AttributeError`.
```python
getattr(delivery1, 'delivery_id') == delivery1.delivery_id
```

Чаще всего используется в итераторах, когда обращение по ключу нужно вынести в переменную.

%% col-start %%

%% col-break:32,b:secondary %%

Базовый пример
_________
```python
class User:
    name = 'Alex'

user = User()

getattr(user, 'name')# 'Alex'
user.name            # 'Alex'

getattr(user, 'age', 0) # 0
getattr(user, 'age')    # AttributeError
```

%% col-break:68,b:secondary %%

Реальный смысл использования - <mark style="color:#a3be8c">динамическое обращение к атрибутам</mark>
________
```python
keys = Delivery.__mapper__.column_attrs.keys()
# ['delivery_id', 'subscriber_id', 'status', 'event_id']

data = {}

for key in keys:
    data[key] = getattr(delivery1, key)

#######
{
    'delivery_id': 280,
    'subscriber_id': 2,
    'status': False,
    'event_id': UUID('...')
}
```


%% col-end %%


### `copy` и `deepcopy`
## re - ст. модуль для поиска фрагментов текста по регулярному выражению
```python
Шаблон описывает как должен выглядеть искомый фрагмент. Поиск возвращает найденное совпадение в виде объекта Match(либо None) или список совпадений.
Объект Match имеет свои методы для работы с совпадениями, в том числе может вернуть исходную строку, но требует проверки на наличие значения
flags опиывает поведение, например flags=re.IGNORECASE (re.I) для игнорирования регистра

ШАБЛОНЫ ПОИСКА #REGEXP таблица регулярные выражения:
	. - любой символ, кроме перевода строки
	\. - буквальная точка

	\d — цифра
	\D — любой символ, кроме цифры
	\w — буква, цифра или _
	\W — символ, который не входит в \w
	\s — пробельный символ: пробел, табуляция, перевод строки и др.
	\S — символ, который не входит в \s

	[abc] — один символ из перечисленных
	[0-9] — одна цифра от 0 до 9
	[^0-9] — один символ, кроме цифр

	* — сокр. от {0,} предыдущий символ или группа повторяется 0 или более раз
	+ — сокр. от {1,}предыдущий символ или группа повторяется 1 или более раз
	? — сокр. от {,1} предыдущий символ или группа встречается 0 или 1 раз
	{n} — ровно n повторений
	{m,n} — от m до n повторений

	^ — прикрепление к началу строки
	$ — прикрепление к концу строки
	| — один вариант или другой
	\b — граница слова

Основные методы поиска:
re.search(pattern, string, flags=0) - ищет ПЕРВОЕ совпадение с шаблоном в строке, возвращает объект Match, ЛИБО NONE, А ЗНАЧИТ НУЖНА ПРОВЕРКА
	import re
	
	text = "ID-42-ok, ID-58-ok"
	pattern = r"ID-(\d+)-ok"
	
	m = re.search(pattern, text)
	if m: #ОБЯЗАТЕЛЬНО, ЕСЛИ СОВПАДЕНИЯ НЕТ - НЕЛЬЗЯ ВЫЗВАТЬ ГРУППУ
		print(
		    m.group(0),  # "ID-42-ok" — всё первое совпадение
		    m.group(1)   # "42"       — часть внутри первых скобок
		)

re.match(pattern, string, flags=0) проверяет совпадение только с самого начала строки:
	re.match(r"\d+", "worker-17 failed")  # None
	re.match(r"\d+", "17 failed").group()  # "17"

re.findall(pattern, string, flags=0) - возвращает СПИСОК(не Match) кортежей групп всех совпадений по порядку.
	re.findall(r"\d+", "worker-17; retry 3")  # ["17", "3"]
	при наличии одной группы - результатом будет содержание скобок
	при наличии нескольких групп - результат будет кортежем из групп [(17, failed), (3, ready)]
	без скобок (группы) результат - весь шаблон

МЕТОДЫ И АТРИБУТЫ MATCH
	Методы вызываются только если результат поиска не None.
	(...) - скобки в шаблоне образовывают группу. Поиск идет по шаблону, выдача по группе, если есть скобки
	pattern = r"ID-(\d+)-ok, ID-(\d+)-ok"
	m = re.search(pattern, text)
	
	m.group(0) — всё совпадение "ID-42-ok, ID-58-ok"
	m.group(1) — первая захватывающая группа
	m.groups() — кортеж значений всех захватывающих групп ('42', '58')
	m.groupdict() — словарь значений именованных групп {} потоме что не задавалось имя группы
		именование в шаблоне - (?P<name>...)
		m.group("name") — получить её значение

	m.start() — индекс начала совпадения
	m.end() — индекс сразу после конца совпадения
	m.span() — пара (начало, конец)

	Можно передать номер группы:
		m.group(1)
		m.span(1)

	m.string — исходная строка; это атрибут, не метод
```

# 6. Модули и пакеты
## Модуль
```python
Модуль — .py-файл, код которого можно импортировать из другого Python-кода.

payments.py:
def calculate_fee(amount):
    return amount * 0.05

main.py:
import payments
payments.calculate_fee(1000)

import module
- загружает модуль;
- при первом импорте выполняет его код сверху вниз;
- создаёт имя модуля, через которое доступны его объекты.

from module import name
- импортирует конкретное имя;
- обращаться через module.name уже не требуется.

Модуль сам является объектом.
```
## Пакет
```python
Пакет — директория, объединяющая Python-модули и участвующая в импортах.

app/
├── main.py
└── services/
    ├── __init__.py
    ├── users.py
    └── payments.py

services -> пакет
payments.py -> модуль services.payments

Варианты импорта:

import services.payments
services.payments.calculate_fee()

from services import payments
payments.calculate_fee()

from services.payments import calculate_fee
calculate_fee()

Точки в имени показывают вложенность:
services.payments -> пакет services, модуль payments.

__init__.py — специальный файл пакета.
Подробно его роль разбирается отдельно.
```
## Абсолютные и относительные импорты
```python
Абсолютный импорт — полный путь от верхнего пакета:

from app.utils.currency import convert_currency

app -> utils -> currency -> convert_currency


Относительный импорт — путь относительно текущего пакета:

from .validation import validate_payment
# . = текущий пакет

from ..utils.currency import convert_currency
# .. = пакет уровнем выше


.   -> текущий пакет
..  -> на один уровень выше
... -> ещё на уровень выше

Абсолютные импорты обычно легче читать,
потому что сразу показывают полный путь.

Относительные импорты работают в контексте пакета.
Прямой запуск файла может сломать такой импорт:

python app/main.py

Тогда часто нужен запуск как модуля:

python -m app.main
```
##  `__name__`- имя модуля в зависимости от запускается/импортируется
```python
__name__ — специальная переменная, которую Python автоматически
задаёт каждому модулю.

Если модуль импортирован:
__name__ содержит его имя.

config.py:
print(__name__)

import config
# внутри config.py -> "config"

Для вложенного модуля имя может быть:
"app.services.payments"

Если файл запущен как главный:
python main.py

то внутри него:
__name__ == "__main__"

То есть:
- импортирован -> имя модуля
- запущен напрямую как главный -> "__main__"

таким образом, если импортировать main.py в другой модуль, и запустить этот модель, то тот, который запускает будет 
__name__ == '__main__"
а у импортированного main будет при этом
__name__ == 'main'
таким образом
if __name__ == "__main__": -> запускает код, только если модуль исполняется сам, а не импортирован
```
## `__init__.py` - специальный модуль пакета, выполняемый при импорте пакета
```python
__init__.py — специальный модуль пакета.

services/
├── __init__.py
├── users.py
└── payments.py

При загрузке пакета Python выполняет его __init__.py.

Файл может быть пустым — это нормально.

Через __init__.py можно предоставлять удобный интерфейс пакета:

# services/__init__.py
from .users import create_user

Теперь можно:
from services import create_user

вместо:
from services.users import create_user

Функция при этом остаётся определена в users.py —
__init__.py только импортирует и предоставляет это имя.

Не обязательно переэкспортировать всё содержимое пакета.
```
## Циклический импорт - модули не должны импортировать друг друга 
A -> B -> A

Python выполняет модули сверху вниз.
Если B пытается получить имя из A, которое A ещё не успел создать,
возникает импорт из partially initialized module.

Пример:
users.py -> imports payments
payments.py -> imports users

Обычно цикл устраняют:
- выносят общую логику в третий модуль;
- исправляют направление зависимостей между слоями;
- реже используют локальный import внутри функции.

Не стоит лечить цикл только перестановкой строк:
даже если код заработал, зависимость остаётся хрупкой.

Циклический импорт часто указывает на плохое разделение ответственности.
## Публичный интерфейс модуля
```python
Публичный интерфейс — функции, классы и константы,
которые модуль предлагает использовать внешнему коду.

def create_user(...):
    ...
# публичное имя

def _normalize_email(...):
    ...
# _ в начале = соглашение "внутренняя деталь реализации"

_ не делает имя реально private:
users._normalize_email() технически вызвать можно.

__all__ — список имён, которые модуль явно считает экспортируемыми:

__all__ = ["create_user", "get_user"]

В основном влияет на:
from module import *

Импорты через * обычно лучше не использовать —
явные импорты читаются понятнее.

Хороший модуль предоставляет небольшой понятный интерфейс,
а детали реализации оставляет внутренними.
```
##  Разделение кода по ответственности
```python
Модули и пакеты разделяют не просто по размеру,
а по ответственности.

Например:
services/users.py       -> бизнес-логика пользователей
repositories/users.py   -> работа с хранилищем пользователей
notifications/email.py  -> отправка писем
config.py               -> конфигурация

Полезный вопрос:
"По какой причине этот код может измениться?"

Если два куска кода меняются по совершенно разным причинам,
их часто стоит разделить.

Не нужно заранее создавать множество слоёв и файлов.
Разделение должно упрощать чтение и изменение проекта.
```
# 7. Тестирование и работа с проектом
##  <mark style="color:#e1d123ff">pytest</mark> - библиотека, которая автоматически находит и запускает тестовые файлы в проекте
установка: <mark style="color:#ff80a6ff">pip install pytest</mark>
запуск проверок: (из корня) <mark style="color:#e1d123ff">python -m pytest -q</mark>
- <mark style="color:#e1d123ff">-s</mark>  включить в консоли вывод print() внутри тестов. <mark style="color:#b48ead">python -m pytest <mark style="color:#e1d123ff">-s</mark> -q</mark>
- <mark style="color:#b48ead">--tb=no</mark> скрыть трейсбек <mark style="color:#b48ead">--tb=short</mark> - сделать трейсбек короче
### Механизм работы после запуска
1. Находит файлы `test_*.py` или `*_test.py`. (<mark style="color:#f03d4fff">только</mark> начало или конец названия, <mark style="color:#d08770">но не середина</mark>)
2. В них находит функции, начинающиеся с `test_`.
3. Вызывает каждую функцию.
4. Проверяет результат выполнения: успешное завершение означает `PASSED`, исключение или неудачный `assert` означает `FAILED`.
```python
# tests/test_basics.py

def test_addition():
	result = 2+3
	assert result == 5
```
теперь при запуске в консоли отобразится результат найденных и запущенных тестов
```bash
(.venv) python -m pytest -q
#вывод в консоли ниже
.                                                                                            [100%]
1 passed in 0.04s
```

### <mark style="color:#d08770">@pytest.fixture</mark> и фикстуры(<mark style="color:#d08770">fixture</mark>) - Функция для подготовки данных для тестов и декоратор, делающий функцию фикстурой
#### Синтаксис
- Результат работы фикстуры используется как одноименный объект в тестах
- Объект не импортируется, а принимается как аргумент тестовой функции. Позже он будет получен от фикстуры
-  Допустимо как вызов со скобками ( <mark style="color:#b48ead">@pytest.fixture()</mark> ), так и без  ( <mark style="color:#b48ead">@pytest.fixture</mark> ). Это реализовано создателями намеренно 
%% col-start %%

%% col-break:30,b:secondary %%

```python
import pytest

@pytest.fixture
def numbers():
	return [2, 3]

def test_sum(numbers):
	assert sum(numbers) == 5

def test_length(numbers):
    assert len(numbers) == 2
```

%% col-break:70,b:secondary %%

Импорт
___

обозначили функцию фикстурой - когда такое имя встретится, его свяжут с фикстурой
Механизм получения  будет включать логику, например тестовую базу данных и тд
/
______
когда пайтест найдет и запустит выполнение этой функции, в numbers попадет одноименная фикстура

____________

/
фикстура вызовется еще раз для каждого следующего теста с соответствующим аргументом

%% col-end %%
- Результат фикстуры кэшируется в пределах одного теста, между разными тестами он не переиспользуется ( при стандартном scope=function) а вызывается повторно
####  <mark style="color:#d08770">scope="область"</mark> - как долго хранить результат фикстуры и когда вызывать повторно
- По умолчанию scope=<mark style="color:#a3be8c">"function"</mark> это значит, что результат фикстуры будет использован только в функции, затем фикстура будет перезапущена для повторного получения значения. 
- В случае, когда фикстура выполняет тяжелую работу и переиспользуется несколькими тестами - <mark style="color:#b48ead">это означает, что она будет перезапускаться для каждого теста по отдельности</mark>. Но можно <mark style="color:#d08770">настроить так, чтобы значение вычислялось один раз</mark> и использовалось готовое
- <mark style="color:#f03d4fff">Фикстуры широкого scope не могут быть зависимы(получать аргументом) от фикстур более узкого scope - вызывает ошибку!!</mark>
- <mark style="color:#f03d4fff">Обратная сторона широкого scope</mark> - если один тест изменит  результат фикстуры - <mark style="color:#f03d4fff">другой тест получит уже измененное значение</mark>
<mark style="color:#d08770">Поэтому расширять scope следует с учетом побочного эффекта</mark>

| Значение     | Как долго переиспользуется результат |
| ------------ | ------------------------------------ |
| `"function"` | Один тест, по умолчанию              |
| `"class"`    | Все тестовые методы одного класса    |
| `"module"`   | Тесты одного Python-модуля (файла)   |
| `"package"`  | Тесты одного пакета                  |
| `"session"`  | Весь запуск pytest                   |
```python
@pytest.fixture(scope='session') # теперь значение будет вычисляться всего один раз за всю сессию запуска python -m pytest -q
def numbers():
	...
```

#### Другие аргументы декоратора фикстуры 
@pytest.fixture(<mark style="color:#b48ead">аргумент=...</mark>)

| Аргумент      | Возможные значения                                                           | Зачем нужен                                                                                                                                                                                  |
| ------------- | ---------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`scope`**   | `"function"` (по умолчанию), `"class"`, `"module"`, `"package"`, `"session"` | Определяет, как часто пересоздается фикстура. Например, `scope="session"` позволяет создать подключение к БД один раз на все тесты вместо переподключения перед каждым тестом.               |
| **`autouse`** | `True` / `False` (по умолчанию)                                              | Заставляет фикстуру запускаться автоматически для всех тестов в ее области видимости, даже если она не указана в аргументах тестовой функции. Удобно для очистки БД или настройки окружения. |
| **`params`**  | Список или кортеж значений, например `[1, 2, 3]`                             | Параметризует саму фикстуру. Тест, использующий ее, запустится столько раз, сколько элементов в `params`, получая текущее значение через встроенную фикстуру `request.param`.                |
| **`ids`**     | Список строк или функция                                                     | Задает читаемые имена для каждого прогона при использовании `params`, чтобы в отчете о тестировании было понятно, с какими именно данными упал тест.                                         |
| **`name`**    | Строка                                                                       | Позволяет задать фикстуре псевдоним, под которым ее нужно вызывать в тестах, если имя самой функции конфликтует с другими именами.                                                           |
|               |                                                                              |                                                                                                                                                                                              |
#### Фикстуры с <mark style="color:#e1d123ff">yield</mark> - <mark style="color:#ff80a6ff">генераторные фикстуры</mark>
- <mark style="color:#b48ead">Напоминание: обычные функции с yield при вызове next() выполняют код до yield, при последующих - код дальше, и так, пока не закончатся yield (yield внутри цикла либо хардкод). после последнего yield следующий вызов выполнит код до конца и затем будет StopIteration</mark>
Фикстуры с yield отдают свое значение, не прекращая работу. <mark style="color:#e1d123ff">После окончания тестов, pytest возобновляет генератор, чтобы выполнить очистку</mark>  
Фикстуры с yield  в первую очередь нужны для работы с контекстными менеджерами, открытыми файлами и пр. чему нужно гарантировать закрытие после использования.
<mark style="color:#f03d4fff">Поскольку результат кешируется - генераторные фикстуры нельзя использовать как генераторные функции</mark>
<mark style="color:#d08770">Повторный вызов</mark> переменной к которой прикреплена фикстура вызовет <mark style="color:#d08770">либо кэшированный результат(тот же scope)</mark> либо <mark style="color:#d08770">вызов новой фикстуры</mark>. Если фикстура подразумевает больше чем два вызова ( до yield и после), то все последующие не будут запущены

Базовый пример
```python
@pytest.fixture
def opened_file():
	f = TemporaryFile(mode='w+t') # открываем какой-либо файл
	yield f                       # отдаем файл наружу - он остается открытым
	f.close()                     # этот код выполнится автоматически после окончания тестов
```
Пример с контекстным менеджером
```python
@pytest.fixture
def db_session(test_engine): # получили пул соединений к тестовой базе данных
	with Session(test_engine) as session: # создали сессию
		yield session                     # сессия попадает наружу - но не закрывается. return бы сразу завершил менеджер

	# после выполнения тестов - pytest возвращается сюда чтобы дойти до конца файла - активируется выход из менеджера 
```
Подобное невозможно сделать с return - либо соединение не выходит наружу, либо не гарантируется закрытие файла, ведь нельзя выполнить код после return - нельзя будет закрыть файл
Finally срабатывает  <mark style="color:#f03d4fff">до</mark> return, поэтому просто закроет файл еще до выдачи наружу

%% col-start %%

%% col-break:48,b:secondary %%

```python
@pytest.fixture
def prepared_file():
    f = TemporaryFile(mode="w+t")
    try:
        data = Path("fixtures/event.json").read_text()
        f.write(data)
        f.seek(0) 
        yield f
    finally: # выполнится после возобновления
        f.close()
```

%% col-break:52,b:secondary %%

```python
@pytest.fixture
def prepared_file():
    f = TemporaryFile(mode="w+t")
    try:
        data = Path("fixtures/event.json").read_text()
        f.write(data)
        f.seek(0)
        return f
    finally: # вызовется прямо перед return закрыв файл еще до выдачи наружу
        f.close()
```

%% col-end %%
#### <mark style="color:#a3be8c">conftest.py</mark> - общий файл фикстур и единый файл импорта pytest
Все тесты в проекте хранятся в папке tests. Тесты внутри разбиты на функции, которые принимают аргументы. Все аргументы являются фикстурами внутри файла <mark style="color:#a3be8c">conftest.py</mark>
Сами тесты ничего не знают про фикстуры.

<mark style="color:#a3be8c">tests/test_db.py</mark>
```python
from sqlalchemy import text  
  
def test_connection(test_db):  
    with test_db.connect() as c:  
        result = c.execute(text('SELECT current_database();'))  
        assert result.scalar() == 'webhook_test'
```

<mark style="color:#a3be8c">tests/conftest.py</mark>
```python
"""Модуль хранения всех фикстур"""  
import pytest  
from config import test_engine  
  
  
@pytest.fixture  
def test_db():  
    return test_engine
```
#### Зависимости между фикстурами
Чтобы обеспечить, что сами фикстуры отдают уже проверенные соединения, можно сделать одну фикстуру зависимой от другой.
Например, в ситуации, когда<mark style="color:#e1d123ff"> одна фикстура должна выполниться один раз</mark> (scope="session"), а другая должна быть уверена, что р<mark style="color:#a3be8c">езультат работы первой верный</mark>, и <mark style="color:#d08770">вторая фикстура будет вызываться много раз</mark> и не должна вызывать вместе с собой первую - в таком случае <mark style="color:#f03d4fff">нецелесообразно объединять такие фикстуры в одну</mark>
- <mark style="color:#f03d4fff">Указывать все пути следует относительно запуска pytest - то есть либо корень, если запуск через терминал или ИДЕ, либо жестко привязывать через pathlib</mark>
```python
"""Модуль хранения всех фикстур"""  
import pytest  
from sqlalchemy.orm import Session  
from sqlalchemy import text  
  
from config import test_engine  
  
from alembic import command  
from alembic.config import Config  
  
  
#Выполняет проверку имени базы данных - должна быть корректная тестовая.  
# Получает engine тестовой бд и применяет к ней миграции алембик  
#Отдает проверенный пул соединений с мигрированной тестовой базой данных  
@pytest.fixture(scope='session')  --- Фикстура проверяет правильность БД и применяет миграции ОДИН РАЗ ЗА СЕССИЮ
def migrated_db():  
    with test_engine.connect() as c:  
        result = c.execute(text('SELECT current_database();'))  
        assert result.scalar() == 'webhook_test'  
  
    cfg = Config('alembic.ini')  
	#Config("../alembic.ini") ВЫЗОВЕТ ОШИБКУ!!! Путь не относительно файла, а относительно запуска пайтест. обычно это корень
	# то есть консоль или ИДЕ, но следует жестко привязать путь к корню через pathlib
    cfg.attributes['test_engine'] = test_engine  
    command.upgrade(cfg, 'head')  
    return test_engine  
  

- фикстура, выдающая соединения может получить прерванную транзакцию, операции которой попадут в другую тестовую функцию
- Поэтому нельзя давать scope больше, чем стандартный. В то же время она
1. должна быть зависима от правильности БД - если бд не та, мы не выдаем соединения
2. При этом не вызывать фикстуру с проверкой БД каждый раз - даем отдельной фикстуре скоуп шире, на единожды выбранный url это не повлияет
@pytest.fixture()
def db_session(migrated_db):  
    with Session(migrated_db) as session:  
        yield session
```
###  <mark style="color:#b48ead">monkeypatch</mark> - встроенная фикстура, позволяющая подменять любые объекты приложения на период теста и автоматически возвращающая все в исходное состояние
Как и любая обычная фикстура, чтобы быть использованной, нужно объявить в тестовой функции

%% col-start %%

%% col-break:b:secondary %%

<mark style="color:#a3be8c">Работает</mark>
```python
def test_function(monkeypatch):
    monkeypatch.setitem(...)

```

%% col-break:b:secondary %%

<mark style="color:#f03d4fff">Не работает</mark>
```python
def test_function(no_fixture, fixture2, ...):
    monkeypatch.setitem(...)

```

%% col-end %%
#### Основные методы monkeypatch
- <mark style="color:#e1d123ff">setitem</mark>(mapping, name, value) - подмена элементов в словарях на время теста.
Если ключа не было - создает ключ со значением. Если был - временно присваивает ему значение.
<mark style="color:#d08770">Ловушка (патчить там, где используют)</mark>: Если в коде во время импорта модуля словарь был скопирован в другую переменную (например, local_settings = SETTINGS), то monkeypatch.setitem(SETTINGS, ...) изменит только оригинал, поскольку local_settings уже будет хранить свою версию в памяти
```python
# Исходный словарь настроек в приложении (например, config.py)
SETTINGS = {
    "DEBUG": False,
    "TIMEOUT": 30,
}

# Тест с использованием monkeypatch.setitem
def test_feature_flag(monkeypatch):
    # Временно включаем режим отладки и меняем таймаут
    monkeypatch.setitem(SETTINGS, "DEBUG", True)
    monkeypatch.setitem(SETTINGS, "TIMEOUT", 10)

    assert SETTINGS["DEBUG"] is True
    assert SETTINGS["TIMEOUT"] == 10

# После завершения теста SETTINGS автоматически вернется к {"DEBUG": False, "TIMEOUT": 30}
```
- <mark style="color:#e1d123ff">setattr</mark> - подмена атрибутов и функций

- <mark style="color:#e1d123ff">setitem</mark> подмена элементов в словарях

- <mark style="color:#e1d123ff">setenv</mark> / <mark style="color:#e1d123ff">delenv</mark> управление переменными окружения

- <mark style="color:#e1d123ff">delattr</mark> - удаление объекта на время теста и <mark style="color:#e1d123ff">syspath_prepend</mark> - добавление пути в sys.path
#### Нюансы monkeypatch и различного scope
- Поскольку фикстура `monkeypatch` имеет `scope="function"`, её **нельзя** напрямую запросить внутри фикстуры с более широким scope
- Фикстуры, которые содержат только monkeypatch достаточно просто передать в тестовую функцию, без дальнейшего вызова. Переданная фикстура выполнится и ее изменения применятся к тесту
```python
# обход ограничения через создание объекта класса на примере сетенв
from pytest import MonkeyPatch

@pytest.fixture(scope="session")
def session_patch():
    mp = MonkeyPatch()
    mp.setenv("ENV", "test")
    yield mp
    mp.undo()  # ручной вызов отката

# НЕ обязан быть широкий скоуп, поскольку фикстура не может быть зависима от более узкой, 
@pytest.fixture#(scope="session") но может быть зависима от боле широкой
def app_mode(session_patch): # чтобы подмена сработала - нужно просто передать фикстуру, она сработает в момент вызова
	# session_patch() -- !! НЕЛЬЗЯ вызывать, monkeypatch не вызываемый
    return os.getenv("APP_MODE")

def test_app_mode(app_mode):
    assert app_mode == "test"

```
- Патчить нужно <mark style="color:#a3be8c">там, где используют</mark>, а не там, где объявлено
```python
from services import send_email  # <-- в пространстве имён routers создана СВОЯ ссылка на объект функции!

@app.post("/register")
def register():
    send_email("user@example.com")

Неправильно: monkeypatch.setattr("services.send_email", fake_send)
Подменил ссылку только внутри модуля services. В модуле routers имя send_email всё ещё ссылается на старую оригинальную функцию в памяти.

Правильно: monkeypatch.setattr("routers.send_email", fake_send)
Подменяешь имя непосредственно в пространстве имён того модуля, который её вызывает.
```
#### monkeypatch поверх другого monkeypatch и хронология выполнения фикстур
Если фикстура отдает объект, к которому применен monkeypatch, но в одном из тестов нужно <mark style="color:#d08770">еще раз изменить</mark> ее с помощью monkeypatch - следует помнить, что фикстура выполняется в момент <mark style="color:#d08770">передачи в функцию, а не в момент вызова объекта</mark>
Это значит, что можно смело применять monkeypatch к  фикстуре внутри теста, не опасаясь, что фикстура перезапишет свой monkeypatch обратно
```python
# фикстура client
# monkeypatch.setitem(зависимости сессии для клиента)

def test_client(client, monkeypatch, ...)
	monkeypatch.setitem(...) #заново меняем зависимости для клиента 
	client.post(...) #клиент не применяет свой патч, он уже готов на момент передачи в тест
```
### <mark style="color:#d08770">Обход  минимального scope</mark> - вариативность фикстуры внутри одной функции. <mark style="color:#e1d123ff">Фабрика внутри фикстуры</mark>
В pytest любая фикстура вычисляется <mark style="color:#ff80a6ff">один раз перед запуском теста</mark>. Если внутри тестовой функции обратиться к фикстуре несколько раз - это будет тот же результат функции, а не новый вызов. При этом, если обернуть фикстуру с yield, то внутренняя функция уже не будет восприниматься как фикстура
```python
как НЕ работает
@pytest.fixture()  
def db_session(migrated_db):  
    def make_session():  # Внутри теперь не фикстура, а обычная генераторная функция представляющая объект-генератор
        with Session(migrated_db) as session:  
            yield session  # При этом если заменить здесь на return, то сессия не выйдет наружу
    return make_session()
```
<mark style="color:#b48ead">Если фикстура отдает</mark> <mark style="color:#f03d4fff">результат работы</mark> - <mark style="color:#b48ead">foo(), obj и пр</mark>, то он <mark style="color:#d08770">в ЛЮБОМ случае закешируется в памяти ровно на указанный scope</mark>

%% col-start %%

%% col-break:46,b:secondary %%

<mark style="color:#a3be8c">РАБОТАЕТ - результат не кешируется, выходит наружу</mark>
```python
@pytest.fixture()  
def db_session(migrated_db):  
    sessions = []  
    def make_session():  
        session = Session(migrated_db)  
        sessions.append(session)  
        return session  
  
    yield make_session <- функция, ее можно отдать 
  
    for s in sessions:  
        s.close()
```

%% col-break:54,b:secondary %%

<mark style="color:#f03d4fff">НЕ РАБОТАЕТ - РЕЗУЛЬТАТ КЕШИРУЕТСЯ</mark>
```python
@pytest.fixture()  
def db_session(migrated_db):  
    sessions = []  
    def make_session():  
        session = Session(migrated_db)  
        sessions.append(session)  
        return session  
  
    yield make_session() <--- результат, будет кеширован  
  
    for s in sessions:  
        s.close()
```

%% col-end %%

Чтобы сделать из фикстуры отдающей на одну функцию только одно соединение -> фикстуру отдающую новое соединение каждый раз, можно пойти несколькими путями из различных оберток, например
- Сложное решение - Написать прокси-класс, вызывая его вместо Сессии, чтобы при вызове любого метода создавалась одноразовая сессия и сразу закрывалась
#### Простое решение - <mark style="color:#e1d123ff">Возвращать вызываемые функции</mark>
<mark style="color:#f03d4fff">Минус подхода</mark> - нельзя отдавать результат.
Конкретно здесь - создавать сессии, добавляя их в список, а затем закрывая все сразу после yield.
```python
import pytest
from sqlalchemy.orm import sessionmaker

@pytest.fixture()
def db_session(migrated_db):
    SessionLocal = sessionmaker(bind=migrated_db, expire_on_commit=False)
    sessions = []

    def make_session():
        session = SessionLocal()
        sessions.append(session)
        return session

    yield make_session # Нельзя вернуть make_sesion() 

    for s in sessions:
        s.close()

```
Это становится плюсом, поскольку <mark style="color:#d08770">позже в любом случае пришлось бы оборачивать результат работы функции обратно в вызываемую функцию</mark>, чтобы быть совместимым с Depends(...)

%% col-start %%

%% col-break:b:secondary %%

<mark style="color:#f03d4fff">РАНЬШЕ</mark> - нужна функция для передачи в Depends
```python
def test_event_create(db_session, monkeypatch, client, event):  
    def _test_db_session():  <---
        return db_session  
  
    monkeypatch.setitem(app.dependency_overrides, app_db_session, _test_db_session)
```

%% col-break:b:secondary %%

<mark style="color:#a3be8c">ТЕПЕРЬ</mark> - передаем как есть, уже совместимо
```python
def test_event_create(db_session, monkeypatch, client, event):  
   
    monkeypatch.setitem(app.dependency_overrides, app_db_session, db_session) <- теперь не нужна обертка
```

<mark style="color:#a3be8c">ОДНАКО ТАКЖЕ ТЕПЕРЬ</mark>
```python
response_out = db_session().get(Event, event_id)
 вместо

 db_session.get(...)
```

%% col-end %%

## <mark style="color:#ff80a6ff">assert</mark> условие `==`/is <mark style="color:#a3be8c">результат</mark> - встроенная функция для тестирования
```python
assert parse_params("a=1") == {"a": "1"}
assert foo('poo') is None

текст при ошибке - опционально
condition = False
assert condition, 'текст при ошибке'
# AssertionError: текст при ошибке
```
Если выражение истинно - выполнение продолжается без вывода.
Если ложно - возникает <mark style="color:#f03d4fff">AssertionError</mark>
При запуске python с -O инструкции assert отключаются

<mark style="color:#e1d123ff">Если нужно поймать ошибку</mark>, можно сделать конструкцию <mark style="color:#ff80a6ff">try-except</mark>
```python
test_stock = {41: 0}  
error_raised = False  
  
try:  
    reserve_remains(41, 1, storage=test_stock)  
except AmountError:  
    error_raised = True  
  
assert error_raised, "Ожидался AmountError"
```

## <mark style="color:#b48ead">scripts/</mark> и создание  песочницы для экспериментов <mark style="color:#b48ead">sandbox/</mark>
<mark style="color:#a3be8c">sandbox/</mark> - удобное имя для папки, в которой можно хранить различные эксперименты, когда нужно написать код и сразу посмотреть результат. 
Можно подготовить файлы с нужными импортами для экспериментов в разных частях программы
Или создавать под-папки с большим экспериментальным модулем
## <mark style="color:#e1d123ff">Логирование</mark> - запись событий работы приложения (<mark style="color:#e1d123ff">logging</mark> стандартная библиотека)
### Из чего состоит, импорт и базовая информация
импорт стандартного модуля <mark style="color:#ff80a6ff">import logging</mark>
У uvicorn есть своя конфигурация логирования

В Python распространён следующий подход:
- Общая конфигурация (<mark style="color:#d08770">корневого логгера</mark>) настраивается в модуле, который по цепочке импортируется всем приложением (<mark style="color:#d08770">config</mark> либо main )
- Каждый модуль получает логгер через `logging.getLogger(__name__)`
- Модули пишут сообщения через свои логгеры
- При необходимости <mark style="color:#81a1c1">настроить</mark> запись (вид, поведение и тд) используются <mark style="color:#81a1c1">handler</mark>/<mark style="color:#81a1c1">formatter</mark>/<mark style="color:#81a1c1">filter</mark> для отдельных логгерав 
#### <mark style="color:#d08770">F-строки вызывают вычисление объекта даже если лог его не выводит</mark>
<mark style="color:#f03d4fff">ЛОВУШКА</mark> - при logger.<mark style="color:#81a1c1">любойуровень</mark>(<mark style="color:#a3be8c">f'{<mark style="color:#e1d123ff">object</mark>}'</mark>) если уровень логирования будет не пропускать этот лог, то <mark style="color:#f03d4fff">такая запись ВСЕ РАВНО ВЫЗОВЕТ ВЫЧИСЛЕНИЕ ОБЪЕКТА</mark> 
Поэтому рекомендуемая запись через оператор <mark style="color:#a3be8c">%</mark> который преобразует объект в строку и подставляет значения. При <mark style="color:#a3be8c">такой записи отключенные логи не будут вычисляться</mark> 
Это стандартный оператор python, здесь используется так
```python
logger.info('%s', object) - подставит на место заглушки
logger.info('obj1 - %s, obj2 - %s', object1, object2) - и тому подобное. можно передавать несколько значений, подставляются слева направо
```
### .<mark style="color:#e1d123ff">basicConfig</mark>(...) - настройка корневого логгера - их получает каждый логгер, связанный цепочкой импортов
#### Вид и использование, базовая настройка
При импортах python выполняет весь код. Если хоть где-то была настроена базовая конфигурация, она будет храниться в оперативной памяти, пока процесс активен.
Каждый созданный логгер будет принимать базовую конфигурацию процесса, если она настроена.
```python
logging.basicConfig(
    filename="../app.log", # здесь - файл уровнем выше
    level="INFO", # либо logging.INFO или другой необходимый
    format="%(asctime)s | %(levelname)s | %(message)s", # плейсхолдеры формата вывода
    datefmt="%Y-%m-%d %H:%M:%S", # плейсхолдеры формата времени
    encoding="utf-8"
)
```
<mark style="color:#d08770">Если файл с логгером не запускается изолированно от остального приложения, настраивать в нем конфиг незачем</mark> - его корневой логгер и так живет в памяти, если где-то по цепочке импортов он настраивался

Это необязательный файл, но он нужен для настройки вывода в файл.
Минимальная настройка - имя файла и его кодировка (для кириллицы в сообщениях)
уровень логирования по умолчанию - WARNING, поэтому <mark style="color:#d08770">без указания, info выводиться не будут</mark>
#### Настройка записи в файл для корневого логгера
```python
logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    encoding="utf-8"
)
```
#### Отслеживание логов из файла в реальном времени через консоль
```python
Powershell:
Get-Content .\app.log -Tail 20      #показать 20 строк лога из файла в консоль
Get-Content .\app.log -Tail 20 -Wait # показывать новые по мере их появления

bash:
# tail выводит 10 последних строк. -n с числом указывает количество строк, сокращается до -20
tail -n 20 -f app.log # -f = follow, продолжает выводить новые записи в файле

сокращенная запись -n 20 -f -> -20 -f  -> -20f
tail -20f app.log # выводить 20 последних строк
tail -f app.log  # выводить 10 последних строк

cat app.log - показать весь файл
```
<mark style="color:#ff80a6ff">tail -20f app.log</mark> - самая универсальная команда(любое число вместо 20, если нет - по умолчанию 10).
### Использование в приложении
config.py
```python
...
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO').upper() # страхуем через upper() чтобы info или warning передались корректно - WARNING\INFO и тд
```
main.py или config.py
```python
import logging
from config import LOG_LEVEL# допустим, LOG_LEVEL=info

logging.basicConfig(  
    filename='app.log', # имя файла для записи
    level=LOG_LEVEL,  #минимальный уровень важности сообщений для логирования
    encoding='utf-8' # кодировка
) 

```
service.py или любой модуль с логгером
```python
import logging

logger = logging.getLogger("inventory") #создание объекта логгера. можно без него напрямую через logging.info но так можно создать разные логгеры.
# На практике это добавит приписку inventory: ... к сообщению
logging.basicConfig(filename='../app.log', level='INFO', encoding='utf-8') - для изолированного логирования. 
Если предполагается импортирование - конфиг делается в основном файле, куда импортируют модуль.

logger.info("Приложение запущено") # cоздаёт информационное сообщение
... # какой-то код где возможна проблема
logger.warning("Обнаружена проблема")#создаёт предупреждение
Данное сообщение попадет в лог при соответствующем событии во премя выполнения программы. например

def reserving(item_id, quantity):
	...
	logger.info(f"Запрос резервирования: товар={item_id}, количество={quantity}")
	#сообщение попадет в лог при каждом запуске 
```
### Уровни логирования
logging.basicConfig(level=logging.<mark style="color:#b48ead">INFO</mark>) - разрешен вывод сообщений уровня <mark style="color:#b48ead">INFO</mark> и выше

| Уровень    | Когда используется                        |                                                                                                                                                |
| ---------- | ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `DEBUG`    | Подробности для отладки                   | logging.debug()                                                                                                                                |
| `INFO`     | Нормальные события программы              | logging.info("сообщение с информацией")                                                                                                        |
| `WARNING`  | Необычная ситуация, не обязательно ошибка | logging.warning("сообщение о проблеме")                                                                                                        |
| `ERROR`    | Операция завершилась ошибкой              | logging.error()<br>logging.exception() дополнительно прикладывает traceback. Равнозначно<br>logging.error("Ошибка подключения", exc_info=True) |
| `CRITICAL` | Критический сбой                          | logging.critical()                                                                                                                             |
При warning - только warning,error, critical, то есть уровни выше

### <mark style="color:#e1d123ff">logger</mark> и его методы
- Создать логгер - возвращает логгер с именем текущего модуля
```python
logger = logging.getLogger(__name__)
```
Логгер не выбирает уровень или куда выводить. Он пропускает или отбрасывает запись и передает её обработчикам.

.<mark style="color:#e1d123ff">setLevel</mark>(level) задает порог логгеру, записи <mark style="color:#b48ead">ниже порога отбрасываются</mark>. По умолчанию у нового логгера NOTSET - он наследует у родителя (<mark style="color:#d08770">по умолчанию warning</mark>)<mark style="color:#b48ead"></mark>
```python
logger.setLevel(logging.INFO) #какой уровень логгер передаст (инфо)

handler.setLevel(logging.WARNING) # какой уровень хэндлер запишет\выведет в консоль
```

.<mark style="color:#e1d123ff">info</mark>(<mark style="color:#a3be8c">'сообщение'</mark>) - методы отправки сообщений соответствующего уровня
```python
logger.debug("Подробности отладки")
logger.info("Обычное событие")
logger.warning("Предупреждение")
logger.error("Ошибка")
```

.<mark style="color:#e1d123ff">addHandler</mark>(хэндлер)  - прикрепить хэндлер к логгеру

.<mark style="color:#e1d123ff">propagate</mark> - 
### <mark style="color:#e1d123ff">handler</mark> - настройка места записи для отдельного логгера
Можно настроить отдельный логгер на запись <mark style="color:#b48ead">в консоль или в файл</mark> вопреки настройке корневого логгера.
Через setLevel можно настроить<mark style="color:#b48ead"> уровень событий для логирования</mark>.
%% col-start %%

%% col-break:43,b:secondary %%

<mark style="color:#e1d123ff">StreamHandler()</mark> -> В консоль
_____________
```python
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.WARNING)

logger.addHandler(console_handler)
```

%% col-break:57,b:secondary %%

<mark style="color:#a3be8c">FileHandler("file.log", encoding="utf-8")</mark> -> В файл
____________________
```python
file_handler = logging.FileHandler("app.log", encoding="utf-8")
file_handler.setLevel(logging.INFO)

logger.addHandler(file_handler)
```

%% col-end %%

Ключевая особенность - можно подключить <mark style="color:#e1d123ff">несколько разных хэндлеров к одному логгеру.</mark>
- Хэндлер 1 - выводит <mark style="color:#d08770">ВАЖНЫЕ</mark> события в консоль
- Хэндлер 2 - записывает <mark style="color:#a3be8c">ВСЕ</mark> события файл
```python
logger = logging.getLogger(__name__) # создали логгер
logger.setLevel(logging.DEBUG) # ставим другой уровень, чтобы расширить стандартный или настроенный корню

file_handler = logging.FileHandler('app.log', encoding='utf_8') # Создали хэндлер
file_handler.setLevel(logging.INFO) # хэндлер записывает события ИНФО и выше в файл

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.WARNING) # в консоли только warning и выше

logger.addHandler(file_handler)
logger.addHandler(console_handler) # добавили оба хэндлера
```

### <mark style="color:#b48ead">propagate</mark> - передача записи родительским обработчикам и <mark style="color:#81a1c1">система родительских логеров</mark>
#### Иерархия уровней логеров - по точке в имени
- Имена логеров образуют единое глобальное пространство имен в одном запущенном процессе. 
-  Точка <mark style="color:#ff80a6ff">.</mark> в имени разделяет уровни от общего к частному (app потомок root, app.db потомок app)
-  python автоматически подставляет в <mark style="color:#81a1c1">__name__</mark> полный импортный путь, поэтому иерархия логгеров начинает повторять структуру пакетов
-  У точки входа <mark style="color:#f03d4fff">__name__ == __main__</mark> поэтому <mark style="color:#d08770">логгер точки получает имя явно</mark>
```python
# __name__ == __main__
logging = logging.getLogger('app')

# shop/orders/query --> __name__ == shop.orders.query
logging = logging.getLogger(__name__)

# явно задать иерархию
logging = logger.getLogger('app.tests') # теперь не важно где он находится, он будет дочерним к app и передавать свои события
```

%% col-start %%

%% col-break:b:secondary %%

Уровень логирования <mark style="color:#e1d123ff">setLevel</mark>
_________
- <mark style="color:#81a1c1">Наследуется вниз</mark> - если уровень app.db.queries не задан, он смотрит на уровень app.db

%% col-break:b:secondary %%

Обработка\Запись (<mark style="color:#e1d123ff">handlers</mark>)
____________
(при <mark style="color:#b48ead">propagate</mark> == True (по умолчанию))
- <mark style="color:#a3be8c">Всплывает наверх</mark> - app.db обрабатывает и выводит в консоль - передает сообщение в app




%% col-end %%
#### <mark style="color:#b48ead">propagate</mark> - флаг разрешить\отключить передачу родительским логгерам
По умолчанию propagate <mark style="color:#a3be8c">== True</mark> 
- Логгер проверяет свой уровень и фильтры. Если сообщение не прошло - наверх ничего не  идет
- Если сообщение прошло = <mark style="color:#d08770">логгер прогоняет сообщение через handler</mark> (если его нет - оно не запишется и пойдет дальше)
- Затем отдает запись родителю, а тот своим handler, и тд до корня

При logger.propagate <mark style="color:#d08770">= False</mark>
- Сообщение обрабатывается только хэндлерами текущего логгера
- Если у самого логгера нет ни одного хэндлера и propagate == False, то лог никуда не попадет

Таким образом можно изолировать лог модуля
```python
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

handler = logging.FileHandler('test.log', encoding='utf-8') # StreamHandler() для консоли
#здесь можно создать второй хэндлер и настроить обоим разные уровни логирования и прикрепить к одному логгеру

logger.addHandler(handler)
logger.propagate=False
```
При этом baseConfig может записывать лог всего приложения в другой файл. Можно не настраивать basConfig, но в таком случае одного источника логов для всех хэндлеров не будет.
#### <mark style="color:#81a1c1">Formatter</mark> - шаблон строки <mark style="color:#d08770">для обработчика (Handler)</mark>
Превращает объект события в готовый текст для вывода через обработчик. Если не задан явно, форматтер по умолчанию выводит только сообщение
<mark style="color:#f03d4fff">Форматтер всегда прикрепляется к Handler</mark>
%% col-start %%

%% col-break:b:secondary %%

#### Частые плейсхолдеры (`%`-стиль)
<mark style="color:#a3be8c">%(asctime)s</mark> — дата и время записи (по умолчанию в формате YYYY-MM-DD HH:MM:SS,mmm).
<mark style="color:#a3be8c">%(levelname)s</mark> — уровень (DEBUG, INFO, WARNING, ERROR, CRITICAL).
<mark style="color:#a3be8c">%(name)s</mark> — имя логгера (например, shop.orders.payment).
<mark style="color:#a3be8c">%(message)s</mark> — сам текст сообщения (уже отформатированный аргументами вроде logger.info("User %s", user_id)).
<mark style="color:#a3be8c">%(filename)s </mark>/ <mark style="color:#a3be8c">%(lineno)d</mark> — имя файла и номер строки, откуда вызван лог (<mark style="color:#d08770">опасно для продакшена</mark>)
<mark style="color:#a3be8c">%-8s</mark> / <mark style="color:#a3be8c">%8s</mark> - дополнить пробелами до количества символов, минус - добавить пробелы справа, без минуса - слева

%% col-end %%
```python
formatter = logging.Formatter(
fmt='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s', datefmt='%Y-%m-%d %H:%M:%S',
)
handler = StreamHandler()
handler.setFormatter(formatter)
```
# 8. Дополнительные темы самостоятельного изучения ( переместить в раздел по необходимости)
## Асинхронность - asyncio

### Когда подходит асинхронность
Программа часто ждёт ответ от сервера или базы данных.
<mark style="color:#a3be8c">Event loop</mark> может использовать это время ожидания, чтобы дать поработать другой задаче.

%% col-start %%

%% col-break:b:secondary %%

<mark style="color:#d08770">CPU-bound</mark> — задачи, где основное время занимают вычисления

- обработка фото и видео;
- математические вычисления;
- шифрование и сжатие.

Для таких задач используют несколько процессов, если нужна параллельная работа на нескольких ядрах.

%% col-break:b:secondary %%

<mark style="color:#81a1c1">I/O-bound</mark> — задачи, где программа ждёт ввод-вывод или ответ другого устройства

- запрос к API или базе данных;
- сетевое взаимодействие;
- синхронная операция с файлом, если её вынести в поток. (асинхронная функция работает в одном потоке, другая)

Пока одна задача ждёт, event loop может выполнять другую.

%% col-end %%

- Для асинхронного переключения библиотека или драйвер должны поддерживать `asyncio` и возвращать awaitable-объекты.
- Сам по себе удалённый сервер этого не обеспечивает: синхронный драйвер всё равно заблокирует поток.

### <mark style="color:#e1d123ff">Сущности</mark> asyncio -  Корутина, задача, цикл событий, awaitable и др
%% col-start %%

%% col-break:b:green-soft %%

<mark style="color:#a3be8c">Корутина</mark> (Сопрограмма)

Особый вид функции или блока кода, который умеет ставить себя на паузу и возобновлять работу с того же места, сохраняя своё состояние.
Запуск (вызов) <mark style="color:#ff80a6ff">Асинхронных функций</mark> (<mark style="color:#ff80a6ff">async def</mark>, они же корутинные функции) <mark data-notes-background="1" style="background-color:#f03d4fff;color:#171717;border-radius:4px;padding:0 3px">не выполняет их сразу</mark> - вызов возвращает <mark data-notes-background="1" style="background-color:#a3be8c;color:#171717;border-radius:4px;padding:0 3px">объект-сопрограмму</mark> (<mark style="color:#a3be8c">корутину</mark>)

<mark style="color:#f03d4fff">В отличие от обычных функций, асинхронные не выполняются при вызове</mark>, <mark style="color:#ff80a6ff">они отдают корутины</mark>.
```python
coro = work()
Тело функции ещё не выполнено. coro содержит состояние, необходимое для её выполнения, приостановки и продолжения.
```

%% col-break:b:secondary %%

<mark style="color:#ff80a6ff">Корутинная функция</mark> (асинхронная функция)

Функция объявленная через <mark style="color:#ff80a6ff">async def</mark> - описание\макет работы
- `async def` определяет функцию-корутину (coroutine function);
- вызов `func()` не запускает код сразу, а создаёт объект-сопрограмму (coroutine object).
```python
async def work():
    return 42

work — объект корутинной функции.
```

%% col-end %%
%% col-start:b:alt,sb:0 %%

%% col-break:50,b:yellow-soft,bc:muted %%

<mark style="color:#e1d123ff">Event loop</mark> (Цикл событий)
Механизм, который управляет выполнением задач, ожиданием событий и возобновлением приостановленных тасков.
Своеобразная умная очередь, <mark style="color:#a3be8c">последовательно выполняющая таски, переключаясь между ними в</mark> <mark style="color:#ff80a6ff">точках await</mark>

- <mark style="color:#a3be8c">Event loop</mark> выполняет одну задачу за раз.
- Дойдя до  <mark style="color:#ff80a6ff">await </mark>(ожидания), <mark style="color:#f03d4fff">если необходимо</mark> ожидание - задача приостанавливается, и цикл событий может переключиться на другую. Если ожидание не нужно, то выполнение не останавливается.
- Когда ожидание заканчивается, задача продолжает работу.

%% col-break:50,b:blue-soft %%

<mark style="color:#81a1c1">Task</mark>

Задача, которая ставит корутину на выполнение в event loop.
Создаётся через asyncio.<mark style="color:#e1d123ff">create_task</mark> или внутри <mark style="color:#a3be8c">TaskGroup</mark>.
<mark data-notes-background="1" style="background-color:#a3be8c;color:#171717;border-radius:4px;padding:0 3px">Ставится в конец текущей очереди в момент создания</mark>
<mark data-notes-background="1" style="background-color:#d08770;color:#171717;border-radius:4px;padding:0 3px">Event Loop может переключаться только между Task</mark> (кроме организационной работы)
<mark data-notes-background="1" style="background-color:#f03d4fff;color:#171717;border-radius:4px;padding:0 3px">Корутины будут выполняться последовательно внутри своих</mark> Task
```python
task = asyncio.create_task(coro)
```

<mark style="color:#f03d4fff">Задача выполняется один раз; повторный `await` не запускает её заново.</mark>

%% col-end %%
%% col-start:sb:0 %%

%% col-break:b:secondary %%

<mark style="color:#b48ead">Awaitable</mark> -Любой объект, который можно передать в `await`: <mark style="color:#a3be8c">корутина</mark>, <mark style="color:#81a1c1">Task</mark> или <mark style="color:#b48ead">Future</mark>
Такие объекты могут сообщить, когда закончили свое выполнение, не блокируя поток

<mark style="color:#ff80a6ff">Await</mark> — получает результат <mark style="color:#b48ead">awaitable</mark>. Если результат нужно ждать, текущий <mark style="color:#81a1c1">таск</mark> приостанавливается и отдаёт управление циклу событий. Когда результат готов, таск продолжает выполнение с <mark style="color:#ff80a6ff">await</mark>.
```python
async def work():
    return 42

async def main():
    coro = work()
    result = await coro
    print(result)

asyncio.run(main())
```
 await work() создаст и запустит корутину в текущей задаче; отдельная `Task` при этом не создаётся. Чтобы запланировать её отдельно, используют <mark style="color:#e1d123ff">create_task</mark>.
<mark style="color:#f03d4fff">Если корутина приостанавливается в ожидании результата, текущая задача тоже приостанавливается.</mark>

%% col-break:b:cyan-soft,bc:accent,sb:1 %%

<mark style="color:#ff80a6ff">Конкурентность и Асинхронная работа</mark>

<mark style="color:#f03d4fff">Последовательное выполнение</mark>
```python
async def main():
    await work() # допустим внутри асинхронное ожидание 2 сек
    await work()

Одна задача - две последовательные корутины, выполнение 4 секунды
Task: main { work №1, work №2}
```

Конкурентное выполнение - <mark style="color:#a3be8c">асинхронно</mark>
```python
async def main():
    task1 = asyncio.create_task(work())
    task2 = asyncio.create_task(work())

    await task1
    await task2

Task: main { 
             Task 1 : {work №1},
			 Task 2 : {work №2}
        }
```

%% col-end %%

### GIL - только один поток, <mark style="color:#e1d123ff">выполняющий байт-код</mark> python (<mark style="color:#e1d123ff">принадлежащий одному процессу</mark>) <mark style="color:#f03d4fff">за раз</mark>
#### Общая база - процессор и процессы
##### Процессор → физические ядра → аппаратные потоки (логические ядра\логические процессоры)
%% col-start:b:blue-soft %%

%% col-break:b:transparent %%

<mark style="color:#81a1c1">Один кристалл процессора</mark> · 4 ядра / 8 аппаратных потоков

<mark style="color:#a3be8c">CPU 0–7</mark> — логические процессоры, которые видит ОС. Работают почти как отдельные ядра, но с некоторыми ограничениями

%% col-start %%

%% col-break:b:secondary %%

<mark style="color:#81a1c1">Ядро 1</mark>

<mark style="color:#a3be8c">CPU 0</mark><br><mark style="color:#a3be8c">CPU 1</mark>

Общие ресурсы ядра

%% col-break:b:secondary %%

<mark style="color:#81a1c1">Ядро 2</mark>

<mark style="color:#a3be8c">CPU 2</mark><br><mark style="color:#a3be8c">CPU 3</mark>

Общие ресурсы ядра

%% col-break:b:secondary %%

<mark style="color:#81a1c1">Ядро 3</mark>

<mark style="color:#a3be8c">CPU 4</mark><br><mark style="color:#a3be8c">CPU 5</mark>

Общие ресурсы ядра

%% col-break:b:secondary %%

<mark style="color:#81a1c1">Ядро 4</mark>

<mark style="color:#a3be8c">CPU 6</mark><br><mark style="color:#a3be8c">CPU 7</mark>

Общие ресурсы ядра

%% col-end %%

%% col-end %%
##### Процессы и программные потоки
<mark style="color:#b48ead">Процесс</mark> живет в памяти - он может не нагружать процессор
<mark style="color:#a3be8c">Поток</mark> (программный) - Принадлежит определенному процессу и обрабатывается одним из процессоров (потоком ядра, т.е. логическим процессором). 
<mark style="color:#d08770">Поток не привязан к  ядру, разные ядра могут перехватывать поток со временем</mark>
- В один момент времени один логический процессор выполняет один программный поток, а планировщик ОС обеспечивает конкурентное выполнение множества потоков, переключаясь между ними.
- Он может взять в очередь сколько угодно потоков, но скорость будет зависеть  от отношения скорости процессора и нагрузки потока. (если один поток требует 10 тактов вычислений, то процессор на 100 тактов в сек способен полностью обрабатывать максимум 10 таких потоков в секунду)

%% col-start:b:secondary %%

%% col-break:b:transparent %%

%% col-start %%

%% col-break:50,b:blue-soft %%

<mark style="color:#b48ead">Процесс 1</mark> · Python

Общая память потоков 1 и 2

%% col-start %%

%% col-break:b:secondary %%

<mark style="color:#a3be8c">Поток 1</mark> · event loop

%% col-break:b:secondary %%

<mark style="color:#81a1c1">Поток 2</mark> · рабочий поток

В этом примере ждёт I/O.

%% col-end %%

%% col-break:50,b:yellow-soft %%

<mark style="color:#e1d123ff">Процесс 2</mark> · другая программа

Своя память процесса

%% col-start %%

%% col-break:b:secondary %%

<mark style="color:#ff80a6ff">Поток 3</mark>

%% col-end %%

%% col-end %%

↓ <mark style="color:#81a1c1">Планировщик ОС</mark> назначает готовые потоки на логические процессоры.

**Процессор · какие потоки сейчас выполняются**

| Где выполняется                                   | Момент 1                                     | Момент 2                                     |
| ------------------------------------------------- | -------------------------------------------- | -------------------------------------------- |
| <mark style="color:#88c0d0">Ядро 1</mark> · CPU 0 | <mark style="color:#a3be8c">Поток 1</mark>   | <mark style="color:#ff80a6ff">Поток 3</mark> |
| <mark style="color:#d08770">Ядро 2</mark> · CPU 2 | <mark style="color:#ff80a6ff">Поток 3</mark> | <mark style="color:#a3be8c">Поток 1</mark>   |

%% col-end %%

#### GIL — кто его держит и кто отпускает
<mark style="color:#b48ead">Один интерпретатор CPython с GIL</mark> → <mark style="color:#e1d123ff">Python-байткод</mark> исполняет один поток за раз. У отдельного процесса Python свой GIL.

- При исполнении <mark style="color:#e1d123ff">Python-байткода</mark> <mark style="color:#b48ead">ждущий поток запрашивает GIL</mark>, а владелец замечает запрос при исполнении кода и <mark style="color:#b48ead">отпускает GIL</mark>.
- CPython <mark style="color:#b48ead">отпускает GIL</mark> вокруг системных вызовов <mark style="color:#e1d123ff">open</mark>(), <mark style="color:#e1d123ff">read</mark>() и <mark style="color:#e1d123ff">close</mark>(). Вызов идёт в том же потоке.
- Код на C может <mark style="color:#b48ead">отпустить GIL</mark> на время вычисления. Например, hashlib.<mark style="color:#e1d123ff">sha256</mark>(<mark style="color:#b48ead">data</mark>) при передаче от <mark style="color:#b48ead">2048 байт</mark> за вызов. Пока нативная функция держит GIL, другой поток ждёт, чтобы выполнить Python-код.

#### A и B в одном потоке, в двух потоках и в event loop
<mark style="color:#81a1c1">A</mark> ждёт данные 100 мс. <mark style="color:#a3be8c">B</mark> выполняет 30 мс Python-кода. Время условное. <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark> отмечает поток, который держит блокировку в этот момент.

%% col-start %%

%% col-break:31,b:red-soft %%

**Синхронно · один поток**

| Время ↓         | Поток 1                                                                                                                                                |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Старт           | <mark style="color:#81a1c1">A</mark> начинает <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark>          |
| 0–30 мс         | <mark style="color:#81a1c1">A</mark> ждёт I/O                                                                                                          |
| 30–100 мс       | <mark style="color:#81a1c1">A</mark> ждёт I/O                                                                                                          |
| 100 мс          | <mark style="color:#81a1c1">A</mark> возвращает данные <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark> |
| 100–130 мс      | <mark style="color:#a3be8c">B</mark> выполняется <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark>       |
| **Общее время** | <mark style="color:#e1d123ff">≈130 мс</mark>                                                                                                           |

%% col-break:36,b:blue-soft %%

**Синхронно · два потока**

| Время ↓   | Поток 1                                                                                                                                                | Поток 2                                                                                                                                          |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| Старт     | <mark style="color:#81a1c1">A</mark> начинает <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark>          | <mark style="color:#a3be8c">B</mark> готова                                                                                                      |
| 0–30 мс   | <mark style="color:#81a1c1">A</mark> ждёт I/O                                                                                                          | <mark style="color:#a3be8c">B</mark> выполняется <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark> |
| 30–100 мс | <mark style="color:#81a1c1">A</mark> ждёт I/O                                                                                                          | <mark style="color:#a3be8c">B</mark> закончила                                                                                                   |
| 100 мс    | <mark style="color:#81a1c1">A</mark> возвращает данные <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark> | —                                                                                                                                                |
| **Общее время** | <mark style="color:#e1d123ff">≈100 мс</mark> | |

%% col-break:33,b:green-soft %%

**Два таска · event loop**

| Время ↓ | Один поток event loop |
| --- | --- |
| Старт | <mark style="color:#81a1c1">A</mark> начинает <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark> |
| 0–30 мс | <mark style="color:#81a1c1">A</mark> на await<br><mark style="color:#a3be8c">B</mark> выполняется <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark> |
| 30–100 мс | <mark style="color:#81a1c1">A</mark> на await<br><mark style="color:#a3be8c">B</mark> закончила |
| 100 мс | <mark style="color:#81a1c1">A</mark> возобновляется <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark> |
| **Общее время** | <mark style="color:#e1d123ff">≈100 мс</mark> |

%% col-end %%
 
 Асинхронность позволяет <mark style="color:#d08770">объединять владельцев GIL которые занимают разные потоки в один поток</mark>. Поскольку они <mark style="color:#f03d4fff">и так не могут работать в нескольких потоках одновременно, владеть несколькими потоками им незачем</mark>.
<mark style="color:#a3be8c">Когда поток не выполняет код - он не занимает ресурсы процессора</mark>
#### asyncio.<mark style="color:#e1d123ff">to_thread</mark>(<mark style="color:#b48ead">func, /, &#42;args, &#42;&#42;kwargs</mark>) — вынести синхронную функцию, <mark data-notes-background="1" style="background-color:#d08770;color:#171717;border-radius:4px;padding:0 3px">которая не занимает GIL</mark> в отдельный поток
<mark style="color:#81a1c1">A</mark> и <mark style="color:#a3be8c">B</mark> — таски в event loop. Синхронная работа <mark style="color:#81a1c1">A</mark> — расчёт хеша через hashlib.<mark style="color:#e1d123ff">sha256</mark>(<mark style="color:#b48ead">data</mark>) за 100 мс. <mark style="color:#a3be8c">B</mark> обрабатывает другой запрос за 30 мс.
На <mark style="color:#d08770">время расчёта хеша GIL отпущен</mark> (<mark style="color:#f03d4fff">из-за конкретной реализации</mark> библиотеки на C). Время условное, для рабочего потока доступно второе ядро.
%% col-start %%

%% col-break:29,b:secondary %%

**Синхронный вызов в event loop**

| Время ↓         | Поток event loop                                                                                                                                                                        |
| --------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0–100 мс        | Работа <mark style="color:#81a1c1">A</mark> · <mark style="color:#e1d123ff">sha256</mark>(<mark style="color:#b48ead">data</mark>) без GIL<br><mark style="color:#a3be8c">B</mark> ждёт |
| 100–130 мс      | <mark style="color:#a3be8c">B</mark> выполняется <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark>                                        |
| **Общее время** | <mark style="color:#e1d123ff">≈130 мс</mark>                                                                                                                                            |
<mark style="color:#a3be8c">GIL не мешает параллельно обрабатывать хэш</mark>
<mark style="color:#f03d4fff">Но пока <mark style="color:#81a1c1">A </mark>находится в этом же потоке - он не даст запустить <mark style="color:#a3be8c">B </mark>в этом же потоке</mark>
<mark style="color:#81a1c1"></mark>

%% col-break:35,b:blue-soft %%

**<mark style="color:#81a1c1">A</mark> вызывает <mark style="color:#e1d123ff">to_thread</mark>(<mark style="color:#b48ead">hashlib.sha256, data</mark>)**

| Время ↓         | Поток event loop                                                                                                                                                                                           | Рабочий поток to_thread                                                                                                                                                                                                                                            |
| --------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 0–30 мс         | Таск <mark style="color:#81a1c1">A</mark> ждёт хеш<br><mark style="color:#a3be8c">B</mark> выполняется <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark> | Работа <mark style="color:#81a1c1">A</mark> · <mark style="color:#e1d123ff">sha256</mark>(<mark style="color:#b48ead">data</mark>) <mark data-notes-background="1" style="background-color:#f03d4fff;color:#171717;border-radius:4px;padding:0 3px">без GIL</mark> |
| 30–100 мс       | <mark style="color:#a3be8c">B</mark> закончила<br><mark style="color:#81a1c1">A</mark> ещё ждёт                                                                                                            | Работа <mark style="color:#81a1c1">A</mark> продолжается                                                                                                                                                                                                           |
| 100 мс          | Таск <mark style="color:#81a1c1">A</mark> получает хеш <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark>                                                 | Возвращает хеш для <mark style="color:#81a1c1">A</mark>                                                                                                                                                                                                            |
| **Общее время** | <mark style="color:#e1d123ff">≈100 мс</mark>                                                                                                                                                               |                                                                                                                                                                                                                                                                    |

%% col-break:36,b:red-soft %%

<mark style="color:#81a1c1">A</mark> через <mark style="color:#e1d123ff">to_thread</mark>(), но <mark style="color:#f03d4fff">если</mark> <mark style="color:#81a1c1">A</mark>  <mark style="color:#f03d4fff">это функция, которая не отпускает GIL</mark>
Допустим, это функция <mark style="color:#b48ead">hold_gil</mark>

| Время ↓         | Поток event loop                                                                                                                                                                                                                      | Рабочий поток to_thread                                                                                                                                                                     |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0–100 мс        | Таск <mark style="color:#81a1c1">A</mark> ждёт результат<br><mark style="color:#a3be8c">B</mark> <mark data-notes-background="1" style="background-color:#f03d4fff;color:#171717;border-radius:4px;padding:0 3px">ждёт GIL</mark> | Работа <mark style="color:#81a1c1">A</mark> · <mark style="color:#b48ead">hold_gil</mark>() <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark> |
| 100–130 мс      | <mark style="color:#a3be8c">B</mark> выполняется <mark style="background-color:#b48ead;color:#201725;border-radius:4px;padding:0 3px">GIL</mark>                                                                                      | Работа <mark style="color:#81a1c1">A</mark> завершилась                                                                                                                                     |
| **Общее время** | <mark style="color:#e1d123ff">≈130 мс</mark>                                                                                                                                                                                          |                                                                                                                                                                                             |
Обычные функции CPython не обязательно держат GIL непрерывно, пример условный

%% col-end %%
#### PostgreSQL — выполнение SQL в отдельном процессе
Поскольку запрос к БД выполняется другим процессом, можно либо <mark data-notes-background="1" style="background-color:#81a1c1;color:#171717;border-radius:4px;padding:0 3px">создать второй поток</mark>, чтобы при отпущенном GIL <mark style="color:#81a1c1">не блокировался поток</mark>, в котором работает Python-код (поскольку иначе второй <mark style="color:#d08770">поток</mark> <mark style="color:#d08770">не создастся автоматически</mark> и единственный <mark style="color:#d08770">будет заблокирован</mark>);
Либо использовать <mark data-notes-background="1" style="background-color:#a3be8c;color:#171717;border-radius:4px;padding:0 3px">асинхронный драйвер</mark>, который позволит <mark style="color:#a3be8c">не занимать поток на время без GIL</mark>

| <mark style="color:#b48ead">Процесс Python</mark> | Сокет | <mark style="color:#e1d123ff">Процесс PostgreSQL</mark> |
| --- | :---: | --- |
| Отправляет запрос | → | Получает SQL |
| Ждёт ответ | | Выполняет <mark style="color:#e1d123ff">SELECT</mark> |
| Получает строки | ← | Отправляет строки |

%% col-start %%

%% col-break:50,b:green-soft %%

**<mark style="color:#e1d123ff">AsyncEngine</mark> + асинхронный драйвер**

<mark style="color:#81a1c1">Таск A</mark> — на await, пока драйвер ждёт ответ по сокету.

<mark style="color:#a3be8c">Event loop</mark> выполняет другие таски.

%% col-break:50,b:blue-soft %%

**Синхронный драйвер · asyncio.<mark style="color:#e1d123ff">to_thread</mark>()**

<mark style="color:#81a1c1">Таск A</mark> — на await, пока ждёт результат рабочего потока.

<mark style="color:#d08770">Рабочий поток Python</mark> выполняет синхронный вызов и ждёт ответ по сокету.

<mark style="color:#a3be8c">Event loop</mark> выполняет другие таски.

%% col-end %%
### Пауза и блокирующие функции

#### asyncio.<mark style="color:#e1d123ff">sleep</mark>(<mark style="color:#b48ead">delay, result=None</mark>) -> <mark style="color:#a3be8c">Any</mark>
- Приостанавливает текущий таск на `delay` секунд и отдаёт управление event loop.
- Если передан `result`, он вернётся после ожидания.
- `await asyncio.sleep(0)` позволяет сразу передать управление другим задачам.

#### time.<mark style="color:#e1d123ff">sleep</mark>(<mark style="color:#b48ead">secs</mark>)
- Останавливает текущий поток.
- Если вызвать её внутри корутины, event loop тоже застынет на это время.
- <mark style="color:#f03d4fff">Нельзя применять к ней `await`:</mark> функция не возвращает awaitable.
- `time.sleep` блокирует поток, но не является CPU-bound вычислением.

#### asyncio.<mark style="color:#e1d123ff">to_thread</mark>(<mark style="color:#b48ead">function, /, &#42;args, &#42;&#42;kwargs</mark>) -> <mark style="color:#a3be8c">Coroutine</mark>
- Запускает синхронную функцию в отдельном потоке и передаёт ей аргументы.
- После `await` получается результат функции. Обычно так выносят блокирующий ввод-вывод, чтобы он не задерживал event loop.
- Это другой поток, не обязательно другое ядро. Чистые Python-вычисления обычно не ускоряются из-за GIL.

###  <mark data-notes-background="1" style="background-color:#a3be8c;color:#171717;border-radius:4px;padding:0 3px">Точка входа</mark>, Запуск корутины и задач
#### asyncio.<mark style="color:#e1d123ff">run</mark>(<mark style="color:#b48ead">coro</mark>) -> <mark style="color:#a3be8c">Any</mark> - создание и запуск главной задачи( к<mark style="color:#e1d123ff">орневой корутины async def main</mark>) - точка входа асинхронной программы
- Запускает корневую корутину в event loop и возвращает её результат.
- Создаёт и закрывает цикл событий; обычно вызывается один раз в точке входа программы.
Шаблон точки входа любой асинхронной пограммы
```python
import asyncio

# ------------- Блок асинхронных функций
async def foo(): ...
################

async def main():
# ----- блок создания задач и их вызов
	...
################

asyncio.run(main()) # - запуск главной задачи

```
#### asyncio.<mark style="color:#e1d123ff">create_task</mark>(<mark style="color:#b48ead">coro, &#42;, name=None, context=None</mark>) -> <mark style="color:#a3be8c">Task</mark> - Создание и запуск задач, отличие от запуска корутин из-под главной задачи
- Создание задачи сразу ставит ее в очередь и возвращает объект задачи, 
- Задача начнёт выполняться, когда event loop передаст ей управление.
- С задачей не обязательно взаимодействовать - она будет запущена, если ее очередь наступит до окончания главной задачи и ход будет передан
%% col-start %%

%% col-break:b:secondary %%

await <mark style="color:#a3be8c">task</mark> <mark data-notes-background="1" style="background-color:#d08770;color:#171717;border-radius:4px;padding:0 3px">в главной задаче</mark> - главная на паузе <mark style="color:#a3be8c">пока вся очередь не дойдет до нужной таски</mark> и та выполнится
```python
import asyncio  
  
async def first():          #4 первая задача в лупе запускается
    print("вошёл в first")  
    await asyncio.sleep(4)  #5 отдал ход
    print("вышел из first")  
    return 42               #8 вернул результат в result
  
async def second(task):  #6 вторая задача в лупе запускается - 
    print('запуск')  
    result = await task   #7 отдал ход до завершения таск1
    print(result)        #9 принт и возвращение хода в главную
  
async def main():  
    task1 = asyncio.create_task(first()) # 1. добавляет в луп 
    task2 = asyncio.create_task(second(task1))  #2. добавляет в луп
    await task2  #3. ждет таск2 - он уже в лупе на втором месте   
  #10 в главной ничего нет - завершение лупа
asyncio.run(main())
```
вошёл в first
<mark data-notes-background="1" style="background-color:#f03d4fff;color:#171717;border-radius:4px;padding:0 3px">запуск</mark>
вышел из first
42

%% col-break:b:secondary %%

await <mark style="color:#f03d4fff">coro</mark> - задача не ставится автоматически. Главная задача на паузе, пока эта конкретная задача не выполнится. то есть очередь начинается с выполнения этой корутины, а та в свою очередь может 
```python
import asyncio  
     
async def first():          # 3. принимает ход
    print("вошёл в first") 
	# 4. передает ход в луп. 5. в лупе пусто - мейн должен завершить луп
    await asyncio.sleep(4) # 6. мейн на паузе, все ждут
    print("вышел из first")# 7. первым выходит таск 1 и делает принт  
    return 42  
  
async def third(task):  
    print('запуск')  
    result = await task  # 2. передает ход в луп
    print(result) # главная задача получает ход и делает принт
  
async def main():  
    task1 = asyncio.create_task(first())  # 0. добавляется в очередь 
  
    await third(task1)  # 1. запуск корутины
  #9 луп окончен - мейн завершает его
asyncio.run(main())
```
<mark data-notes-background="1" style="background-color:#a3be8c;color:#171717;border-radius:4px;padding:0 3px">запуск</mark>
вошёл в first
вышел из first
42

%% col-end %%

%% col-start %%

%% col-break:b:secondary %%

```python
import asyncio  
  
async def first():  
    print("вошёл в first")    # 3
    await asyncio.sleep(4)   # 3.1  передача
    print("вышел из first")  # 5 
    return 42                # 5.1 значение возвращается в ожидающую главную задачу
  
async def untouchable():                    
    print("Эту задачу никто не запускал")  # 2
    await asyncio.sleep(4)                  # 2.2 - передача в луп
    print("незапущенная задача окончена")   # 4
    return 42  
  
async def third(task):  
    print('запуск')  
    result = await task    #1.1 - ход переходит к задачам из лупа
    print(result)           # 6 эта корутина запущена из главной задачи - она и выводит принт, затем луп пуст - луп закрывается
  
  
async def main():  
    task0 = asyncio.create_task(untouchable())  #  0       добавление
    task1 = asyncio.create_task(first())        #  0.1     добавление
    await third(task1)    # 1   --> ход в ивент луп { task1 , task 2 }
  
asyncio.run(main())
```
1. <mark data-notes-background="1" style="background-color:#d08770;color:#171717;border-radius:4px;padding:0 3px">запуск</mark> (потому что это не задача  - эта корутина запускается из главной задачи, которая первая в списке - но дальше сразу отдает ход в луп, ожидая таск)
2. *Эту задачу никто не запускал*         -  задача стоит первой в списке, не считая главную задачу
3. вошёл в first                                         - был передан ход в луп
4. *незапущенная задача окончена*  - была запущена первой и первой окончилась при том же ожидании
5. вышел из first
6. 42                                                            - главная задача получила ход обратно

%% col-end %%
### Координация нескольких задач
#### asyncio.<mark style="color:#e1d123ff">gather</mark>(<mark style="color:#b48ead">&#42;aws, return_exceptions=False</mark>) -> <mark style="color:#a3be8c">Future[list]</mark>
- Запускает переданные awaitable-объекты вместе. Корутины можно передавать напрямую: они будут запланированы автоматически.
- После `await gather(...)` возвращается список результатов в порядке переданных объектов.

```python
import asyncio

async def load_profile():
    return "профиль"

async def load_orders():
    return "заказы"

async def main():
    results = await asyncio.gather(load_profile(), load_orders())
    print(results)

asyncio.run(main())
```

- `gather` ждёт завершения всех переданных задач.
- Для обработки по мере готовности см. <mark style="color:#e1d123ff">as_completed</mark>.

#### asyncio.<mark style="color:#e1d123ff">wait</mark>(<mark style="color:#b48ead">aws, &#42;, timeout=None, return_when=ALL_COMPLETED</mark>) -> <mark style="color:#a3be8c">tuple[set[Task], set[Task]]</mark>
Возвращает два набора задач: `done` и `pending`.
Обычно передают `Task`, созданные через `create_task`.

- `timeout` — сколько секунд ждать. Незавершённые задачи остаются в `pending` и не отменяются.
- `return_when` задаёт, когда вернуть управление:
  - `ALL_COMPLETED` — когда завершатся все задачи; значение по умолчанию;
  - `FIRST_COMPLETED` — когда завершится хотя бы одна;
  - `FIRST_EXCEPTION` — когда одна завершится ошибкой; без ошибок ждёт завершения всех.
- Сама `wait` не выбрасывает ошибку задачи.
- task.<mark style="color:#e1d123ff">result</mark>() -> <mark style="color:#a3be8c">Any</mark> возвращает результат задачи или повторно выбрасывает сохранённую ошибку.

```python
import asyncio

async def work():
    return "готово"

async def main():
    tasks = [asyncio.create_task(work()), asyncio.create_task(work())]
    done, pending = await asyncio.wait(tasks, return_when=asyncio.ALL_COMPLETED)
    for task in done:
        print(task.result())

asyncio.run(main())
```

#### asyncio.<mark style="color:#e1d123ff">TaskGroup</mark>() -> <mark style="color:#a3be8c">TaskGroup</mark>
Асинхронный контекстный менеджер, который ждёт все задачи группы перед выходом из `async with`.

- group.<mark style="color:#e1d123ff">create_task</mark>(<mark style="color:#b48ead">coro</mark>) -> <mark style="color:#a3be8c">Task</mark> — добавляет корутину в группу.
- Если задача завершается ошибкой, остальные задачи отменяются.
- При выходе из блока ошибки группы выбрасываются вместе как `ExceptionGroup`; их можно обработать через `except*`.
- Код внутри `async with` выполняется сразу после постановки задач. Код после блока — когда задачи завершились.

```python
import asyncio

async def load_profile():
    return "профиль"

async def load_orders():
    return "заказы"

async def main():
    async with asyncio.TaskGroup() as group:
        profile_task = group.create_task(load_profile())
        orders_task = group.create_task(load_orders())
        print("обе задачи поставлены в event loop")

    profile = profile_task.result()
    orders = orders_task.result()

asyncio.run(main())
```

#### asyncio.<mark style="color:#e1d123ff">as_completed</mark>(<mark style="color:#b48ead">aws, &#42;, timeout=None</mark>) -> <mark style="color:#a3be8c">Iterator[Awaitable]</mark>
- Результаты выдаются в порядке завершения задач, поэтому не нужно ждать самую медленную.
- Каждую awaitable-обёртку нужно `await`, чтобы получить её результат.

```python
import asyncio

async def load(name, delay):
    print(f"вход: {name}")
    await asyncio.sleep(delay)
    return f"{name}: готово"

async def main():
    tasks = [
        asyncio.create_task(load("медленная", 3)),
        asyncio.create_task(load("быстрая", 1)),
        asyncio.create_task(load("средняя", 2)),
    ]

    counter = 0
    for next_result in asyncio.as_completed(tasks):
        counter += 1
        print(counter)  # выполняется до ожидания результата
        result = await next_result
        print(result, counter)

asyncio.run(main())
```

- До цикла все три задачи созданы и поставлены в event loop.
- Первая итерация увеличивает счётчик и печатает `1` до первого `await`. Затем event loop запускает задачи.
- Результаты приходят по готовности: быстрая, средняя, медленная. Перед каждым следующим ожиданием счётчик увеличивается.

## Конфигурация - .env, .env.example и config.py
Работа с dotenv и настройками переменных окружения - [[Web и Backend#12. Настройки, окружение и логирование]]]

Стандартная схема:
%% col-start %%

%% col-break:b:orange-soft %%

<mark style="color:#d08770">.env</mark> - секреты и переменные. обязательно добавить в <mark style="color:#f03d4fff">.gitignore</mark>
_________
локальные настройки приложения
MAX_PER_RESERVATION=1  

настройка логирования
LOG_LEVEL=info

ключ подключения
DATABASE_URL=`postgresql+psycopg://webhook:demo_password@127.0.0.1:5432/webhook`

%% col-end %%
%% col-start %%

%% col-break:b:green-soft %%

<mark style="color:#a3be8c">.env.example</mark> - те же переменные, но с шаблонами или описанием вместо значений, чтобы передать необходимые переменные, но не передавать значения этих переменных в репозиторий
______
DATABASE_URL=`postgresql+psycopg://webhook:YOUR_DB_PASSWORD@127.0.0.1:5432/webhook`

%% col-end %%
%% col-start %%

%% col-break:b:blue-soft %%

<mark style="color:#e1d123ff">config.py</mark> - файл приложения, импортирующий переменные окружения через библиотеку dotenv. 

- <mark style="color:#81a1c1">dotenv</mark> загружает переменные из .env в систему 
- config переприсваивает их одноименным переменным
- файлы импортируют необходимые переменные отдельно из config 
os.getenv('KEY', default) -> str | None  - стандартный способ. Обертка над os.environ.get('KEY', default)

os.environ['KEY']
________
pip install dotenv

<mark style="color:#ff80a6ff">import</mark> os
from dotenv <mark style="color:#ff80a6ff">import</mark> load_dotenv

load_dotenv()

`# ПЕРЕМЕННАЯ = os.getenv("ПЕРЕМЕННАЯ_ОКР", знач_по_умолч)`
LOG_LEVEL = <mark style="color:#e1d123ff">os.getenv</mark>('LOG_LEVEL', 'INFO').upper()

DATABASE_URL = <mark style="color:#e1d123ff">os.getenv</mark>('DATABASE_URL')

%% col-end %%