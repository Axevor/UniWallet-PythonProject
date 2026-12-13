import os
import json
import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from datetime import date
DB_PATH = os.getenv("DB_PATH", "data.json")
TOKEN = os.environ["BOT_TOKEN"]
URL = "https://api.telegram.org/bot" + TOKEN + "/"

# Загрузка данных

try:
    with open(DB_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)
except FileNotFoundError:
    data = {}

waiting = {}

# Главное меню

keyboard = {
    "keyboard": [
        ["➕ Добавить расход", "💰 Установить лимит"],
        ["📋 История покупок", "📊 Статистика"],
        ["📅 Дневной бюджет", "🥧 Диаграмма"],
        ["❌ Отмена"]
    ],
    "resize_keyboard": True
}

# Меню категорий

category_keyboard = {
    "keyboard": [
        ["🍔 Еда", "🚌 Транспорт"],
        ["☕ Кафе и кофе", "🎓 Учёба"],
        ["👕 Одежда", "🎬 Развлечения"],
        ["🏠 Жильё", "💊 Здоровье"],
        ["💄 Красота", "🛍 Покупки"],
        ["📱 Подписки", "📦 Другое"],
        ["❌ Отмена"]
    ],
    "resize_keyboard": True
}

category_names = {
    "🍔 Еда": "еда",
    "🚌 Транспорт": "транспорт",
    "☕ Кафе и кофе": "кафе и кофе",
    "🎓 Учёба": "учёба",
    "👕 Одежда": "одежда",
    "🎬 Развлечения": "развлечения",
    "🏠 Жильё": "жильё",
    "💊 Здоровье": "здоровье",
    "💄 Красота": "красота",
    "🛍 Покупки": "покупки",
    "📱 Подписки": "подписки",
    "📦 Другое": "другое"
}


# Сохранение данных

def save_data():
    with open(DB_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


# Отправка сообщений

def send_message(chat_id, text, buttons=keyboard):
    requests.post(
        URL + "sendMessage",
        json={
            "chat_id": chat_id,
            "text": text,
            "reply_markup": buttons
        },
        timeout=30
    )


# Подсчёт расходов за месяц

def total_expenses(expenses, month):
    total = 0

    for purchase in expenses:
        if purchase["date"][:7] == month:
            total += purchase["amount"]

    return total


# Подсчёт расходов по категориям

def category_expenses(expenses, month):
    categories = {}

    for purchase in expenses:
        if purchase["date"][:7] == month:

            category = purchase["category"]
            amount = purchase["amount"]

            if category in categories:
                categories[category] += amount
            else:
                categories[category] = amount

    return categories


# Добавление и сохранение покупки

def add_expense(user_id, chat_id, amount, category):

    current_date = str(date.today())
    month = current_date[:7]

    expenses = data[user_id]["expenses"]
    limits = data[user_id]["limits"]

    purchase = {
        "amount": amount,
        "category": category,
        "date": current_date
    }

    expenses.append(purchase)

    save_data()

    total = total_expenses(expenses, month)

    result = "✅ Расход успешно добавлен!\n\n"

    result += "Дата: " + current_date + "\n"
    result += "Категория: " + category + "\n"
    result += "Сумма: " + str(amount) + " руб.\n"
    result += "Потрачено за месяц: " + str(total) + " руб.\n"

    if month in limits:

        remaining = limits[month] - total

        result += "Осталось: " + str(remaining) + " руб.\n"

        if remaining < 0:
            result += "⚠️ Месячный лимит превышен!\n"

    result += "\nМожете сразу отправить следующий расход."

    waiting.pop(user_id, None)

    send_message(chat_id, result)


# Обработка сообщений

def process(text, user_id, chat_id):

    text = text.strip()

    today = date.today()
    current_date = str(today)
    month = current_date[:7]

    if user_id not in data:
        data[user_id] = {"expenses": [], "limits": {}}

    expenses = data[user_id]["expenses"]
    limits = data[user_id]["limits"]

    # Главное меню

    if text == "/start" or text == "/menu":

        waiting.pop(user_id, None)

        send_message(
            chat_id,
            "💸 Добро пожаловать в UniWallet!\n\n"
            "Я помогу тебе контролировать расходы "
            "и планировать бюджет.\n\n"
            "Для добавления покупки просто отправь сумму "
            "или сумму и категорию.\n\n"
            "Например: 300 еда"
        )

    # Отмена

    elif text == "❌ Отмена":

        waiting.pop(user_id, None)
        send_message(chat_id, "Действие отменено")

    # Добавление расхода через кнопку

    elif text == "➕ Добавить расход":

        waiting[user_id] = {"step": "amount"}

        send_message(chat_id, "Введите сумму расхода:")

    # Установка лимита

    elif text == "💰 Установить лимит":

        waiting[user_id] = {"step": "limit_amount"}

        send_message(
            chat_id,
            "Введите лимит на текущий месяц:"
        )

    # История покупок

    elif text == "📋 История покупок":

        waiting.pop(user_id, None)

        if len(expenses) == 0:

            send_message(chat_id, "История покупок пока пуста")

        else:

            result = "📋 Последние покупки:\n\n"

            for purchase in expenses[-10:][::-1]:

                result += purchase["date"] + " | "
                result += purchase["category"] + " | "
                result += str(purchase["amount"]) + " руб.\n"

            send_message(chat_id, result)

    # Статистика

    elif text == "📊 Статистика":

        waiting.pop(user_id, None)

        total = total_expenses(expenses, month)
        categories = category_expenses(expenses, month)

        count = 0

        for purchase in expenses:

            if purchase["date"][:7] == month:
                count += 1

        result = "📊 Статистика за " + month + "\n\n"

        result += "Потрачено: " + str(total) + " руб.\n"
        result += "Количество покупок: " + str(count) + "\n"

        if month in limits:

            remaining = limits[month] - total

            result += "Лимит: " + str(limits[month]) + " руб.\n"
            result += "Осталось: " + str(remaining) + " руб.\n"

        else:

            result += "Лимит не установлен\n"

        result += "\nРасходы по категориям:\n"

        for category in categories:

            result += category + " — "
            result += str(categories[category]) + " руб.\n"

        send_message(chat_id, result)

    # Дневной бюджет

    elif text == "📅 Дневной бюджет":

        waiting.pop(user_id, None)

        if month not in limits:

            send_message(
                chat_id,
                "Сначала установите месячный лимит"
            )

        else:

            total = total_expenses(expenses, month)
            remaining = limits[month] - total

            if today.month == 12:

                next_month = date(today.year + 1, 1, 1)

            else:

                next_month = date(
                    today.year,
                    today.month + 1,
                    1
                )

            days = (next_month - today).days

            if remaining <= 0:

                result = "⚠️ Месячный лимит исчерпан\n"
                result += "Дневной бюджет: 0 руб."

            else:

                daily_budget = round(remaining / days, 2)

                result = "📅 Дневной бюджет\n\n"

                result += "Осталось денег: " + str(remaining) + " руб.\n"
                result += "Осталось дней: " + str(days) + "\n"
                result += "Бюджет на день: " + str(daily_budget) + " руб."

            send_message(chat_id, result)

    # Круговая диаграмма

    elif text == "🥧 Диаграмма":

        waiting.pop(user_id, None)

        categories = category_expenses(expenses, month)

        if len(categories) == 0:

            send_message(
                chat_id,
                "За текущий месяц расходов нет"
            )

        else:

            labels = list(categories.keys())
            values = list(categories.values())

            plt.figure(figsize=(7, 7))

            plt.pie(
                values,
                labels=labels,
                autopct="%1.1f%%"
            )

            plt.title("Расходы за " + month)
            plt.savefig("diagram.png")
            plt.close()

            with open("diagram.png", "rb") as photo:

                requests.post(
                    URL + "sendPhoto",
                    data={"chat_id": chat_id},
                    files={"photo": photo},
                    timeout=30
                )

    # Обработка ответов пользователя

    elif user_id in waiting:

        step = waiting[user_id]["step"]

        # Ввод суммы покупки

        if step == "amount":

            try:
                amount = int(text)
            except ValueError:
                send_message(chat_id, "Введите сумму числом")
                return

            if amount <= 0:

                send_message(chat_id, "Сумма должна быть больше нуля")
                return

            waiting[user_id]["amount"] = amount
            waiting[user_id]["step"] = "category"

            send_message(
                chat_id,
                "Выберите категорию расхода 👇",
                category_keyboard
            )

        # Выбор категории

        elif step == "category":

            if text not in category_names:

                send_message(
                    chat_id,
                    "Пожалуйста, выберите категорию из меню",
                    category_keyboard
                )

                return

            category = category_names[text]
            amount = waiting[user_id]["amount"]

            add_expense(
                user_id,
                chat_id,
                amount,
                category
            )

        # Ввод лимита

        elif step == "limit_amount":

            try:
                new_limit = int(text)
            except ValueError:
                send_message(chat_id, "Введите лимит числом")
                return

            if new_limit <= 0:

                send_message(chat_id, "Лимит должен быть больше нуля")
                return

            limits[month] = new_limit

            save_data()

            waiting.pop(user_id, None)

            send_message(
                chat_id,
                "✅ Лимит на " + month + " установлен: "
                + str(new_limit) + " руб."
            )

    # Быстрое добавление расходов

    else:

        parts = text.split()

        if len(parts) == 0:
            return

        try:
            amount = int(parts[0])
        except ValueError:

            send_message(
                chat_id,
                "Выберите действие в меню "
                "или отправьте расход.\n\n"
                "Например: 300 еда"
            )

            return

        if amount <= 0:

            send_message(chat_id, "Сумма должна быть больше нуля")
            return

        # Пользователь отправил только сумму

        if len(parts) == 1:

            waiting[user_id] = {
                "step": "category",
                "amount": amount
            }

            send_message(
                chat_id,
                "Выберите категорию расхода 👇",
                category_keyboard
            )

        # Пользователь отправил сумму и категорию

        else:

            category = " ".join(parts[1:]).lower()

            add_expense(
                user_id,
                chat_id,
                amount,
                category
            )


# Запуск Telegram-бота

print("UniWallet запущен!")

offset = 0

while True:

    response = requests.get(
        URL + "getUpdates",
        params={"offset": offset, "timeout": 30},
        timeout=40
    ).json()

    if not response["ok"]:

        print("Ошибка Telegram")
        print(response)

        break

    for update in response["result"]:

        offset = update["update_id"] + 1

        if "message" not in update:
            continue

        message = update["message"]

        if "text" not in message:
            continue

        if message["chat"]["type"] != "private":
            continue

        chat_id = message["chat"]["id"]
        user_id = str(message["from"]["id"])
        text = message["text"]

        process(text, user_id, chat_id)
