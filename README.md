# QRM Lab

Информационный сайт на Django о студенческом исследовании безопасности ИИ-ассистентов (Memory Poisoning): главная страница, описание проекта, авторы и публикация.

Авторы: Б. Прәлі, А. Ибрагим, А. Кусаинова (Satbayev University). Научный руководитель: М. Аристомбаева.

Что сделано и что осталось — [docs/zametka-29-sait-qrm-lab.md](docs/zametka-29-sait-qrm-lab.md) (копия заметки 29 из Obsidian).

## Авторы на сайте

Имена, роли, руководитель и название статьи хранятся в одном файле: `stend/team.py`. Оттуда они попадают на главную («Авторы исследования»), на страницу «О проекте», в подвал каждой страницы, в метатег `author` и в данные schema.org (JSON-LD), по которым Google понимает, кто авторы. Чтобы поменять имя или вписать полное, достаточно исправить `stend/team.py`.

## Локальный запуск в Windows

```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py runserver
```

Сайт: http://127.0.0.1:8000/. Остановка сервера в терминале: Ctrl+C.

## Страницы и редактирование

- `/` — главная: `templates/stend/home.html`.
- `/o-proekte/` — описание проекта, авторы и публикация: `templates/stend/about.html`.
- Общий шаблон: `templates/stend/base.html`.
- Стили: `static/stend/site.css`.
- `/robots.txt` и `/sitemap.xml` — индексация текущих страниц.
- `/admin/` — журнал визитов. Создать администратора: `venv\Scripts\python.exe manage.py createsuperuser`.

Настройки берутся из переменных окружения или `.env` (образец — `.env.example`). `SITE_URL` — публичный https-адрес сайта, из него строятся canonical, `sitemap.xml` и `robots.txt`; `ALLOW_INDEXING` управляет индексацией, `LOG_VISITS` — журналом посещений без сохранения IP-адресов, `GOOGLE_SITE_VERIFICATION` — кодом подтверждения Google Search Console.

## Проверка

```powershell
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py test
```

## Публикация

### 1. GitHub

Код лежит в закрытом репозитории https://github.com/dbeka479-afk/qrm-lab. Файлы `.env`, `db.sqlite3` и `venv/` туда не попадают.

### 2. PythonAnywhere (бесплатно, сайт не «засыпает»)

1. Зарегистрироваться на https://www.pythonanywhere.com (тариф Beginner). **Логин станет адресом сайта**: логин `qrmlab` → `https://qrmlab.pythonanywhere.com`. Лучше взять нейтральный логин по названию проекта, а не личное имя.
2. Вкладка **Files** → Upload a file → загрузить архив `qrm-lab.zip` (лежит рядом с папкой проекта на ноутбуке).
3. Вкладка **Web** → Add a new web app → Next → **Manual configuration** → **Python 3.12** → Next.
4. Вкладка **Consoles** → Bash, выполнить:
   ```bash
   unzip -o qrm-lab.zip
   bash ~/qrm-lab/deploy/pythonanywhere_setup.sh 3.12
   ```
   Скрипт ставит зависимости, сам создаёт `.env` с секретным ключом и адресом сайта, готовит базу и статику, записывает WSGI-файл.
5. Вкладка **Web**: вписать Virtualenv и Static files, включить Force HTTPS — точные значения скрипт печатает в конце. Нажать **Reload** и открыть сайт.
6. Бесплатный сайт нужно продлевать раз в 3 месяца кнопкой «Run until 3 months from today» на вкладке Web (придёт письмо-напоминание).

### 3. Google Search Console

1. https://search.google.com/search-console → Add property → **URL prefix** → `https://ЛОГИН.pythonanywhere.com/`.
2. Способ подтверждения **HTML tag**: скопировать только значение `content="…"`.
3. На PythonAnywhere: `nano ~/qrm-lab/.env` → `GOOGLE_SITE_VERIFICATION=скопированное значение` → сохранить (Ctrl+O, Enter, Ctrl+X) → **Reload** на вкладке Web → в Search Console нажать **Verify**.
4. **Sitemaps** → отправить `sitemap.xml`.
5. **URL Inspection** → вставить адрес главной → **Request indexing**; то же для `/o-proekte/`.
6. Записать дату и время запроса. Обычно Google показывает новый сайт через несколько дней; проверка: поиск `site:ЛОГИН.pythonanywhere.com`.

### Обновление сайта

Собрать новый архив на ноутбуке (`git archive --format=zip --prefix=qrm-lab/ -o ..\qrm-lab.zip HEAD`), загрузить его на вкладке Files с заменой, в консоли снова выполнить два шага из пункта 4 и нажать Reload. `.env` и журнал визитов при этом сохраняются.
