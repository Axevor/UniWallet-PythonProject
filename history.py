from telegram_api import send_message


def show_history(chat_id, expenses):
    if len(expenses) == 0:
        send_message(chat_id, 'История покупок пока пуста')
    else:
        result = '📋 Последние покупки:\n\n'
        for purchase in expenses[-10:][::-1]:
            result += purchase['date'] + ' | '
            result += purchase['category'] + ' | '
            result += str(purchase['amount']) + ' руб.\n'
        send_message(chat_id, result)
