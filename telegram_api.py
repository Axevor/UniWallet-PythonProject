import requests
from config import URL
from menu import keyboard


def send_message(chat_id, text, buttons=keyboard):
    requests.post(URL + 'sendMessage', json={
        'chat_id': chat_id, 'text': text, 'reply_markup': buttons
    }, timeout=30)
