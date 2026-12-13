from storage import data, waiting, save_data
from telegram_api import send_message


def set_limit(text, user_id, chat_id, month):
    try:
        new_limit = int(text)
    except ValueError:
        send_message(chat_id, 'Введите лимит числом')
        return
    if new_limit <= 0:
        send_message(chat_id, 'Лимит должен быть больше нуля')
        return
    data[user_id]['limits'][month] = new_limit
    save_data()
    waiting.pop(user_id, None)
    send_message(chat_id, '✅ Лимит на ' + month + ' установлен: ' + str(new_limit) + ' руб.')
