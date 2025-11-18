import json
import os
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import requests

# Константы (замените на свои!)
GROUP_ID = 'doctorvet20'  # Замените на ID вашей группы
ACCESS_TOKEN = 'aaQ13axAPQEcczQa'  # Замените на ключ доступа
CONFIRMATION_CODE = 'fa64380b'  # Замените на строку из настроек VK
VK_API_VERSION = '5.131'

# Временное хранилище состояний (для разработки)
user_states = {}

@csrf_exempt
@require_POST
def callback(request):
    data = json.loads(request.body)
    print("Получены данные:", data)  # Для отладки
    
    # Подтверждение сервера
    if data.get('type') == 'confirmation':
        print("Запрос подтверждения")
        return HttpResponse(CONFIRMATION_CODE)
    
    # Обработка входящих сообщений
    if data.get('type') == 'message_new':
        user_id = data['object']['message']['from_id']
        message_text = data['object']['message']['text'].lower()
        
        if message_text == '/start':
            user_states[user_id] = 'start'
            send_start_message(user_id)
        
        return HttpResponse('ok')
    
    # Обработка нажатий кнопок
    if data.get('type') == 'message_event':
        user_id = data['object']['user_id']
        payload = json.loads(data['object']['payload'])
        
        if payload.get('command') == 'agree':
            user_states[user_id] = 'agreed'
            send_next_message(user_id)
        elif payload.get('command') == 'final_confirm':
            send_final_message(user_id)
        
        return HttpResponse('ok')
    
    return HttpResponse('ok')

def send_message(user_id, message, keyboard=None):
    """Функция для отправки сообщения"""
    url = 'https://api.vk.com/method/messages.send'
    params = {
        'user_id': user_id,
        'message': message,
        'random_id': 0,
        'access_token': ACCESS_TOKEN,
        'v': VK_API_VERSION,
    }
    if keyboard:
        params['keyboard'] = json.dumps(keyboard, ensure_ascii=False)
    
    response = requests.post(url, params=params)
    print("Ответ от VK API:", response.json())  # Для отладки
    return response.json()

def send_start_message(user_id):
    """Первое сообщение с кнопкой согласия"""
    message = """
    Добро пожаловать! 
    Для использования бота вам необходимо согласиться с условиями.
    Нажмите кнопку ниже, чтобы продолжить.
    """
    
    keyboard = {
        "one_time": False,
        "inline": True,
        "buttons": [[
            {
                "action": {
                    "type": "text",
                    "payload": '{"command": "agree"}',
                    "label": "✅ Я согласен с условиями"
                },
                "color": "positive"
            }
        ]]
    }
    
    send_message(user_id, message, keyboard)

def send_next_message(user_id):
    """Второе сообщение после согласия"""
    message = """
    Отлично! Спасибо за согласие.
    
    Вот важная информация:
    • Пункт 1
    • Пункт 2  
    • Пункт 3
    
    Подтвердите, что вы все поняли.
    """
    
    keyboard = {
        "one_time": False,
        "inline": True,
        "buttons": [[
            {
                "action": {
                    "type": "text",
                    "payload": '{"command": "final_confirm"}',
                    "label": "Всё понятно!"
                },
                "color": "primary"
            }
        ]]
    }
    
    send_message(user_id, message, keyboard)

def send_final_message(user_id):
    """Финальное сообщение"""
    message = """
    Прекрасно! На этом все.
    Если потребуется, напишите /start чтобы начать заново.
    """
    send_message(user_id, message)