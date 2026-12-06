#!/usr/bin/env bash
# Настройка QRM Lab на PythonAnywhere (бесплатный аккаунт).
#
# Запуск в Bash-консоли PythonAnywhere, после того как на вкладке Web
# создано веб-приложение «Manual configuration» с Python 3.12:
#
#     bash ~/qrm-lab/deploy/pythonanywhere_setup.sh 3.12
#
# Скрипт можно запускать повторно (например, после обновления кода):
# существующий .env и виртуальное окружение он не пересоздаёт.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PA_USER="$(whoami)"
DOMAIN="$(printf "%s" "$PA_USER" | tr "[:upper:]" "[:lower:]").pythonanywhere.com"
VENV="${VENV:-$HOME/.virtualenvs/qrm-lab}"
WSGI_FILE="${WSGI_FILE:-/var/www/${DOMAIN//./_}_wsgi.py}"

# Версия Python: из аргумента или самая новая из установленных.
PY=""
if [ "${1:-}" != "" ]; then
    PY="python$1"
else
    for v in 3.13 3.12 3.11 3.10; do
        if command -v "python$v" >/dev/null 2>&1; then PY="python$v"; break; fi
    done
fi
if ! command -v "$PY" >/dev/null 2>&1; then
    echo "Не найден ${PY:-Python 3.10+}. Укажите версию, например: bash $0 3.12" >&2
    exit 1
fi
echo "== Python: $PY"
echo "== Папка проекта: $PROJECT_DIR"

cd "$PROJECT_DIR"

if [ ! -x "$VENV/bin/python" ]; then
    echo "== Создаю виртуальное окружение $VENV"
    "$PY" -m venv "$VENV"
fi
echo "== Ставлю зависимости"
"$VENV/bin/pip" install --quiet --upgrade pip
"$VENV/bin/pip" install --quiet -r requirements.txt

if [ ! -f .env ]; then
    SECRET="$("$VENV/bin/python" -c 'import secrets; print(secrets.token_urlsafe(50))')"
    cat > .env <<ENV
DJANGO_SECRET_KEY=$SECRET
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=$DOMAIN
DJANGO_CSRF_TRUSTED_ORIGINS=https://$DOMAIN
SITE_URL=https://$DOMAIN
ALLOW_INDEXING=True
GOOGLE_SITE_VERIFICATION=
BING_SITE_VERIFICATION=
LOG_VISITS=True
ENV
    chmod 600 .env
    echo "== Создан .env для $DOMAIN (секретный ключ сгенерирован)"
else
    echo "== .env уже есть, не меняю его"
fi

echo "== База данных и статические файлы"
"$VENV/bin/python" manage.py migrate --noinput
"$VENV/bin/python" manage.py collectstatic --noinput
"$VENV/bin/python" manage.py check

if [ -f "$WSGI_FILE" ]; then
    [ -f "$WSGI_FILE.orig" ] || cp "$WSGI_FILE" "$WSGI_FILE.orig"
    cat > "$WSGI_FILE" <<PYEOF
# QRM Lab — WSGI для PythonAnywhere (записан deploy/pythonanywhere_setup.sh)
import os
import sys

path = "$PROJECT_DIR"
if path not in sys.path:
    sys.path.insert(0, path)

os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
PYEOF
    echo "== WSGI-файл записан: $WSGI_FILE"
else
    echo "!! Нет файла $WSGI_FILE."
    echo "!! Сначала создайте веб-приложение на вкладке Web (Manual configuration), затем запустите скрипт ещё раз."
fi

cat <<DONE

Готово. Осталось на вкладке Web (https://www.pythonanywhere.com/user/$PA_USER/webapps/):
  Virtualenv:    $VENV
  Static files:  URL /static/   ->   Directory $PROJECT_DIR/staticfiles
  Force HTTPS:   Enabled
Затем зелёная кнопка «Reload» и проверка: https://$DOMAIN/
DONE
