from datetime import date
from storage import data, waiting, save_data
from expense_statistics import total_expenses
from telegram_api import send_message
from menu import category_keyboard, category_names


def add_expense(user_id, chat_id, amount, category):
    current_date = str(date.today())
    month = current_date[:7]
    expenses = data[user_id]['expenses']
    limits = data[user_id]['limits']
    purchase = {'amount': amount, 'category': category, 'date': current_date}
    expenses.append(purchase)
    save_data()
    total = total_expenses(expenses, month)
    result = '✅ Расход успешно добавлен!\n\n'
    result += 'Дата: ' + current_date + '\n'
    result += 'Категория: ' + category + '\n'
    result += 'Сумма: ' + str(amount) + ' руб.\n'
    result += 'Потрачено за месяц: ' + str(total) + ' руб.\n'
    if month in limits:
        remaining = limits[month] - total
        result += 'Осталось: ' + str(remaining) + ' руб.\n'
        if remaining < 0:
            result += '⚠️ Месячный лимит превышен!\n'
    result += '\nМожете сразу отправить следующий расход.'
    waiting.pop(user_id, None)
    send_message(chat_id, result)


def enter_amount(text, user_id, chat_id):
    try:
        amount = int(text)
    except ValueError:
        send_message(chat_id, 'Введите сумму числом')
        return
    if amount <= 0:
        send_message(chat_id, 'Сумма должна быть больше нуля')
        return
    waiting[user_id]['amount'] = amount
    waiting[user_id]['step'] = 'category'
    send_message(chat_id, 'Выберите категорию расхода 👇', category_keyboard)


def choose_category(text, user_id, chat_id):
    if text not in category_names:
        send_message(chat_id, 'Пожалуйста, выберите категорию из меню', category_keyboard)
        return
    add_expense(user_id, chat_id, waiting[user_id]['amount'], category_names[text])


def quick_expense(text, user_id, chat_id):
    parts = text.split()
    if len(parts) == 0:
        return
    try:
        amount = int(parts[0])
    except ValueError:
        send_message(chat_id, 'Выберите действие в меню или отправьте расход.\n\nНапример: 300 еда')
        return
    if amount <= 0:
        send_message(chat_id, 'Сумма должна быть больше нуля')
        return
    if len(parts) == 1:
        waiting[user_id] = {'step': 'category', 'amount': amount}
        send_message(chat_id, 'Выберите категорию расхода 👇', category_keyboard)
    else:
        category = ' '.join(parts[1:]).lower()
        add_expense(user_id, chat_id, amount, category)
