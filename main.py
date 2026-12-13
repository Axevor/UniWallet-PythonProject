import requests
from config import URL
from handlers import process


def main():
    print('UniWallet запущен!')
    offset = 0
    while True:
        response = requests.get(URL + 'getUpdates', params={'offset': offset, 'timeout': 30}, timeout=40).json()
        if not response['ok']:
            print('Ошибка Telegram')
            print(response)
            break
        for update in response['result']:
            offset = update['update_id'] + 1
            if 'message' not in update:
                continue
            message = update['message']
            if 'text' not in message:
                continue
            if message['chat']['type'] != 'private':
                continue
            chat_id = message['chat']['id']
            user_id = str(message['from']['id'])
            text = message['text']
            process(text, user_id, chat_id)


if __name__ == '__main__':
    main()
