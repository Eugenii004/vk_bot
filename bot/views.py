import json
import os
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import requests

# === ВАШИ ДАННЫЕ ===
GROUP_ID = 'doctorvet20'
ACCESS_TOKEN = 'vk1.a.gd417GXvq-UmGIxro4U3nuopl11Ud10IvaO903wN88hgTJiUQKQ0L91ykK-YL4Pw0FCF9P-lbn-wesPqC6oiUft5EmeAlGNJZdt57IISFobb491HPkB2ScFBYENLpfM5s57Mlby_Zr5pUHD2Zm6a0LV10OgzC5qq85dqTTPp6UTo8nz5Ds4ExPq9_VgQYqc_tSB3uHtEpUJqtDMPTDecxQ'  # ЗАМЕНИТЕ НА РЕАЛЬНЫЙ ТОКЕН!
CONFIRMATION_CODE = 'e8a5c199'
# ===================

VK_API_VERSION = '5.131'
user_states = {}

@csrf_exempt
@require_POST
def callback(request):
    try:
        data = json.loads(request.body)
        print("=== ПОЛУЧЕН ЗАПРОС ОТ VK ===")
        print(f"Тип события: {data.get('type')}")
        print(f"Полные данные: {json.dumps(data, indent=2, ensure_ascii=False)}")
        
        # Подтверждение сервера
        if data.get('type') == 'confirmation':
            print(f"ОТПРАВЛЯЕМ КОД ПОДТВЕРЖДЕНИЯ: {CONFIRMATION_CODE}")
            return HttpResponse(CONFIRMATION_CODE)
        
        # Обработка входящих сообщений
        if data.get('type') == 'message_new':
            user_id = data['object']['message']['from_id']
            message_text = data['object']['message']['text']
            print(f"Сообщение от пользователя {user_id}: {message_text}")
            
            if message_text.lower() == '/start':
                print(f"ОБРАБАТЫВАЕМ /start для пользователя {user_id}")
                user_states[user_id] = 'start'
                send_start_message(user_id)
            
            return HttpResponse('ok')
        
        # Обработка нажатий кнопок
        if data.get('type') == 'message_event':
            user_id = data['object']['user_id']
            payload = data['object']['payload']
            print(f"Нажатие кнопки пользователем {user_id}: {payload}")
            
            if isinstance(payload, str):
                payload = json.loads(payload)
            
            if payload.get('command') == 'agree':
                print(f"Пользователь {user_id} согласился с условиями")
                user_states[user_id] = 'agreed'
                send_next_message(user_id)
            elif payload.get('command') == 'final_confirm':
                print(f"Пользователь {user_id} подтвердил финальный шаг")
                send_final_message(user_id)
            
            return HttpResponse('ok')
        
        print("Неизвестный тип события")
        return HttpResponse('ok')
        
    except Exception as e:
        print(f"!!! ОШИБКА В CALLBACK: {str(e)}")
        return HttpResponse('ok')

def send_message(user_id, message, keyboard=None):
    """Функция для отправки сообщения с логированием"""
    try:
        print(f"ОТПРАВКА СООБЩЕНИЯ пользователю {user_id}")
        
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
            print(f"Добавляем клавиатуру: {keyboard}")
        
        print(f"Параметры запроса к VK API: {params}")
        response = requests.post(url, params=params)
        result = response.json()
        print(f"ОТВЕТ ОТ VK API: {result}")
        
        return result
        
    except Exception as e:
        print(f"!!! ОШИБКА ПРИ ОТПРАВКЕ СООБЩЕНИЯ: {str(e)}")
        return None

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
    • Пункт  
    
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