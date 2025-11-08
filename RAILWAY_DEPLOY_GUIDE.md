# 🚂 Полное руководство по деплою на Railway

## 📋 Что вам понадобится

- ✅ Аккаунт GitHub
- ✅ Аккаунт Railway (регистрация через GitHub)
- ✅ Токен Discord бота
- ✅ ID сервера, канала и роли администратора

---

## 🎯 СПОСОБ 1: Через GitHub (Рекомендуется)

### Шаг 1: Загрузка проекта на GitHub

#### 1.1 Создайте репозиторий на GitHub

1. Зайдите на https://github.com
2. Нажмите кнопку **"New"** (или **"+"** → **"New repository"**)
3. Заполните форму:
   - **Repository name:** `minecraft-whitelist-bot` (или любое другое название)
   - **Description:** "Discord bot for Minecraft server whitelist"
   - **Visibility:** Private (рекомендуется) или Public
   - ❌ НЕ добавляйте README, .gitignore, license (они уже есть в проекте)
4. Нажмите **"Create repository"**

#### 1.2 Загрузите код в репозиторий

Откройте PowerShell/Terminal в папке `discord-whitelist-bot` и выполните:

```bash
# Инициализация git репозитория
git init

# Добавление всех файлов
git add .

# Первый коммит
git commit -m "Initial commit: Discord Whitelist Bot"

# Подключение к GitHub (замените YOUR_USERNAME и YOUR_REPO на свои)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git

# Отправка кода на GitHub
git branch -M main
git push -u origin main
```

**Пример:**
```bash
git remote add origin https://github.com/username/minecraft-whitelist-bot.git
git branch -M main
git push -u origin main
```

> **Примечание:** При первой отправке GitHub попросит авторизоваться

---

### Шаг 2: Регистрация на Railway

1. Зайдите на https://railway.app
2. Нажмите **"Login"** или **"Start a New Project"**
3. Выберите **"Login with GitHub"**
4. Авторизуйте Railway в GitHub
5. Подтвердите email (если потребуется)

✅ Вы получите **$5 бесплатных кредитов** в месяц!

---

### Шаг 3: Создание проекта на Railway

1. На главной странице Railway нажмите **"New Project"**
2. Выберите **"Deploy from GitHub repo"**
3. Если это первый раз:
   - Нажмите **"Configure GitHub App"**
   - Выберите репозитории, к которым Railway будет иметь доступ
   - Можно выбрать "All repositories" или только нужный
4. Выберите ваш репозиторий из списка (например, `minecraft-whitelist-bot`)
5. Railway автоматически начнет деплой

---

### Шаг 4: Настройка переменных окружения

Пока бот деплоится, настроим переменные:

1. В проекте Railway нажмите на **ваш сервис** (обычно называется по имени репозитория)
2. Перейдите на вкладку **"Variables"**
3. Нажмите **"New Variable"** и добавьте каждую переменную:

#### Обязательные переменные:

```
DISCORD_TOKEN = ваш_токен_бота
GUILD_ID = ID_вашего_Discord_сервера
APPLICATION_CHANNEL_ID = ID_канала_для_заявок
ADMIN_ROLE_ID = ID_роли_администраторов
WHITELIST_PATH = ./whitelist.json
DATABASE_PATH = ./applications.db
```

#### Как получить ID в Discord:

1. **Включите режим разработчика:**
   - Discord → Настройки пользователя → Расширенные → Режим разработчика ✅

2. **Получите GUILD_ID (ID сервера):**
   - Правый клик на значок сервера → "Копировать ID"

3. **Получите APPLICATION_CHANNEL_ID:**
   - Правый клик на канал для заявок → "Копировать ID"

4. **Получите ADMIN_ROLE_ID:**
   - Настройки сервера → Роли → Правый клик на роль админа → "Копировать ID"

#### Пример заполнения:

```
DISCORD_TOKEN = MTIzNDU2Nzg5MDEyMzQ1Njc4OQ.GhXyZ.AbCdEfGhIjKlMnOpQrStUvWxYz
GUILD_ID = 123456789012345678
APPLICATION_CHANNEL_ID = 987654321098765432
ADMIN_ROLE_ID = 111222333444555666
WHITELIST_PATH = ./whitelist.json
DATABASE_PATH = ./applications.db
```

4. Нажмите **"Add"** для каждой переменной

---

### Шаг 5: Проверка деплоя

1. Перейдите на вкладку **"Deployments"**
2. Дождитесь завершения деплоя (обычно 1-3 минуты)
3. Статус должен стать **"SUCCESS"** ✅

#### Просмотр логов:

1. Перейдите на вкладку **"Logs"**
2. Вы должны увидеть:
   ```
   ✅ Конфигурация успешно загружена
   ✅ База данных инициализирована
   ✅ Команды синхронизированы
   🤖 Бот запущен как YourBot#1234
   📊 Подключен к 1 серверу(ам)
   ```

---

### Шаг 6: Настройка в Discord

1. Зайдите на ваш Discord сервер
2. Убедитесь что бот онлайн (зеленый статус)
3. В канале для заявок выполните команду:
   ```
   /setup
   ```
4. Бот создаст сообщение с кнопкой для подачи заявок

✅ **Готово! Бот работает 24/7!**

---

## 🎯 СПОСОБ 2: Через Railway CLI (Альтернатива)

### Установка Railway CLI

**Windows (PowerShell):**
```powershell
iwr https://railway.app/install.ps1 | iex
```

**Linux/Mac:**
```bash
bash <(curl -fsSL https://railway.app/install.sh)
```

### Деплой через CLI

```bash
# Перейдите в папку проекта
cd discord-whitelist-bot

# Войдите в Railway
railway login

# Инициализируйте проект
railway init

# Добавьте переменные окружения
railway variables set DISCORD_TOKEN="ваш_токен"
railway variables set GUILD_ID="123456789"
railway variables set APPLICATION_CHANNEL_ID="987654321"
railway variables set ADMIN_ROLE_ID="111222333"
railway variables set WHITELIST_PATH="./whitelist.json"
railway variables set DATABASE_PATH="./applications.db"

# Задеплойте проект
railway up

# Откройте логи
railway logs
```

---

## 🎯 СПОСОБ 3: Прямая загрузка (без GitHub)

Если вы не хотите использовать GitHub:

1. На Railway нажмите **"New Project"**
2. Выберите **"Empty Project"**
3. Нажмите **"Add a Service"**
4. Выберите **"GitHub Repo"** и создайте новый репозиторий
5. Или используйте Railway CLI для загрузки файлов напрямую

---

## 🔧 Настройка после деплоя

### Проверка статуса

В Railway:
- **Settings** → проверьте что используется Python
- **Deployments** → последний деплой должен быть успешным
- **Logs** → проверьте логи на ошибки

### Если бот не запускается:

1. **Проверьте переменные окружения:**
   - Variables → убедитесь что все переменные добавлены
   - DISCORD_TOKEN не должен содержать лишних пробелов

2. **Проверьте логи:**
   ```
   Logs → смотрите на ошибки
   ```

3. **Перезапустите сервис:**
   - Settings → Restart

---

## 💾 Persistent Storage (Опционально)

Если хотите сохранять данные между перезапусками:

### Добавление Volume:

1. В проекте Railway нажмите **"+ New"**
2. Выберите **"Volume"**
3. Настройте Volume:
   - **Name:** `whitelist-storage`
   - **Mount Path:** `/app/data`
4. Обновите переменные окружения:
   ```
   WHITELIST_PATH=/app/data/whitelist.json
   DATABASE_PATH=/app/data/applications.db
   ```

---

## 🔄 Обновление бота

### Через GitHub:

1. Внесите изменения в код локально
2. Закоммитьте и отправьте на GitHub:
   ```bash
   git add .
   git commit -m "Update: описание изменений"
   git push
   ```
3. Railway автоматически задеплоит обновление!

### Через CLI:

```bash
railway up
```

---

## 📊 Мониторинг

### Просмотр логов в реальном времени:

**Через веб-интерфейс:**
- Logs → включите "Follow logs"

**Через CLI:**
```bash
railway logs -f
```

### Проверка использования ресурсов:

- **Metrics** → CPU, RAM, Network

### Проверка кредитов:

- **Account Settings** → Usage → смотрите остаток $5

---

## ⚠️ Важные моменты

### 1. Безопасность токена:
- ❌ Никогда не коммитьте .env файл с токеном!
- ✅ .env уже добавлен в .gitignore
- ✅ Используйте переменные окружения Railway

### 2. Лимиты бесплатного плана:
- 💰 $5 кредитов в месяц
- ⏱️ ≈500 часов работы (достаточно для 24/7)
- 📊 500MB RAM, 1GB Storage

### 3. Синхронизация whitelist.json:
- На Railway whitelist.json хранится локально в контейнере
- Для синхронизации с Minecraft сервером:
  - Используйте Volume для persistent storage
  - Или настройте FTP/SFTP синхронизацию
  - Или запустите бота на той же машине что и сервер

---

## 🐛 Решение проблем

### ❌ "Build failed"
**Причина:** Ошибка в коде или зависимостях
**Решение:** 
- Проверьте логи деплоя
- Убедитесь что requirements.txt корректен
- Проверьте Python версию

### ❌ "Application failed to start"
**Причина:** Ошибка конфигурации
**Решение:**
- Проверьте все переменные окружения
- Убедитесь что DISCORD_TOKEN правильный
- Проверьте логи запуска

### ❌ Бот онлайн, но команды не работают
**Причина:** Неправильный GUILD_ID или интенты не включены
**Решение:**
- Проверьте GUILD_ID
- Включите интенты в Discord Developer Portal
- Подождите 1-2 минуты после запуска

### ❌ "Out of credits"
**Причина:** Закончились бесплатные $5
**Решение:**
- Добавьте платежную карту для продолжения
- Или используйте другой бесплатный сервис (Render, Replit)

---

## ✅ Чеклист деплоя

- [ ] Код загружен на GitHub
- [ ] Зарегистрирован на Railway
- [ ] Проект создан на Railway
- [ ] Все переменные окружения добавлены
- [ ] Деплой завершен успешно
- [ ] Бот онлайн в Discord
- [ ] Команда /setup выполнена
- [ ] Заявка протестирована
- [ ] Логи проверены на ошибки

---

## 🎉 Поздравляю!

Ваш бот теперь работает 24/7 на Railway!

**Полезные ссылки:**
- Dashboard: https://railway.app/dashboard
- Docs: https://docs.railway.app/
- Support: https://help.railway.app/

---

**Удачи с вашим сервером! 🎮✨**

