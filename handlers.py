from datetime import date
from storage import data, waiting
from telegram_api import send_message
from expenses import enter_amount, choose_category, quick_expense
from limits import set_limit
from history import show_history
from expense_statistics import show_statistics
from daily_budget import show_daily_budget
from charts import show_chart


def process(text, user_id, chat_id):
    text = text.strip()
    today = date.today()
    month = str(today)[:7]
    if user_id not in data:
        data[user_id] = {'expenses': [], 'limits': {}}
    expenses = data[user_id]['expenses']
    limits = data[user_id]['limits']
    if text == '/start' or text == '/menu':
        waiting.pop(user_id, None)
        send_message(chat_id, '💸 Добро пожаловать в UniWallet!\n\nЯ помогу тебе контролировать расходы и планировать бюджет.\n\nДля добавления покупки просто отправь сумму или сумму и категорию.\n\nНапример: 300 еда')
    elif text == '❌ Отмена':
        waiting.pop(user_id, None)
        send_message(chat_id, 'Действие отменено')
    elif text == '➕ Добавить расход':
        waiting[user_id] = {'step': 'amount'}
        send_message(chat_id, 'Введите сумму расхода:')
    elif text == '💰 Установить лимит':
        waiting[user_id] = {'step': 'limit_amount'}
        send_message(chat_id, 'Введите лимит на текущий месяц:')
    elif text == '📋 История покупок':
        waiting.pop(user_id, None)
        show_history(chat_id, expenses)
    elif text == '📊 Статистика':
        waiting.pop(user_id, None)
        show_statistics(chat_id, expenses, limits, month)
    elif text == '📅 Дневной бюджет':
        waiting.pop(user_id, None)
        show_daily_budget(chat_id, expenses, limits, today, month)
    elif text == '🥧 Диаграмма':
        waiting.pop(user_id, None)
        show_chart(chat_id, expenses, month)
    elif user_id in waiting:
        step = waiting[user_id]['step']
        if step == 'amount':
            enter_amount(text, user_id, chat_id)
        elif step == 'category':
            choose_category(text, user_id, chat_id)
        elif step == 'limit_amount':
            set_limit(text, user_id, chat_id, month)
    else:
        quick_expense(text, user_id, chat_id)
