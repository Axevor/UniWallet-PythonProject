import requests
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from config import URL
from expense_statistics import category_expenses
from telegram_api import send_message


def show_chart(chat_id, expenses, month):
    categories = category_expenses(expenses, month)
    if len(categories) == 0:
        send_message(chat_id, 'За текущий месяц расходов нет')
    else:
        labels = list(categories.keys())
        values = list(categories.values())
        plt.figure(figsize=(7, 7))
        plt.pie(values, labels=labels, autopct='%1.1f%%')
        plt.title('Расходы за ' + month)
        plt.savefig('diagram.png')
        plt.close()
        with open('diagram.png', 'rb') as photo:
            requests.post(URL + 'sendPhoto', data={'chat_id': chat_id}, files={'photo': photo}, timeout=30)
