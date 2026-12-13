from telegram_api import send_message


def total_expenses(expenses, month):
    total = 0
    for purchase in expenses:
        if purchase['date'][:7] == month:
            total += purchase['amount']
    return total


def category_expenses(expenses, month):
    categories = {}
    for purchase in expenses:
        if purchase['date'][:7] == month:
            category = purchase['category']
            amount = purchase['amount']
            if category in categories:
                categories[category] += amount
            else:
                categories[category] = amount
    return categories


def show_statistics(chat_id, expenses, limits, month):
    total = total_expenses(expenses, month)
    categories = category_expenses(expenses, month)
    count = 0
    for purchase in expenses:
        if purchase['date'][:7] == month:
            count += 1
    result = '📊 Статистика за ' + month + '\n\n'
    result += 'Потрачено: ' + str(total) + ' руб.\n'
    result += 'Количество покупок: ' + str(count) + '\n'
    if month in limits:
        remaining = limits[month] - total
        result += 'Лимит: ' + str(limits[month]) + ' руб.\n'
        result += 'Осталось: ' + str(remaining) + ' руб.\n'
    else:
        result += 'Лимит не установлен\n'
    result += '\nРасходы по категориям:\n'
    for category in categories:
        result += category + ' — ' + str(categories[category]) + ' руб.\n'
    send_message(chat_id, result)
