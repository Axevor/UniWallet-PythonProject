from datetime import date
from expense_statistics import total_expenses
from telegram_api import send_message


def show_daily_budget(chat_id, expenses, limits, today, month):
    if month not in limits:
        send_message(chat_id, 'Сначала установите месячный лимит')
    else:
        total = total_expenses(expenses, month)
        remaining = limits[month] - total
        if today.month == 12:
            next_month = date(today.year + 1, 1, 1)
        else:
            next_month = date(today.year, today.month + 1, 1)
        days = (next_month - today).days
        if remaining <= 0:
            result = '⚠️ Месячный лимит исчерпан\nДневной бюджет: 0 руб.'
        else:
            daily_budget = round(remaining / days, 2)
            result = '📅 Дневной бюджет\n\n'
            result += 'Осталось денег: ' + str(remaining) + ' руб.\n'
            result += 'Осталось дней: ' + str(days) + '\n'
            result += 'Бюджет на день: ' + str(daily_budget) + ' руб.'
        send_message(chat_id, result)
