from flask import Flask, render_template, jsonify
import requests
from datetime import datetime
import pytz
from dotenv import load_dotenv
import os

# Загружаем переменные окружения
load_dotenv()

app = Flask(__name__)

# Конфигурация
YANDEX_API_KEY = os.getenv('YANDEX_API_KEY')
YANDEX_WEATHER_URL = 'https://api.weather.yandex.ru/v2/forecast'

# Координаты городов
CITIES = {
    'Москва': {
        'lat': 55.7558,
        'lon': 37.6173,
        'timezone': 'Europe/Moscow'
    },
    'Тюмень': {
        'lat': 57.1522,
        'lon': 65.5272,
        'timezone': 'Asia/Yekaterinburg'
    }
}

def get_weather_data(city_name):
    """
    Получает данные о погоде для указанного города
    
    Параметры:
    - city_name: название города из словаря CITIES
    
    Возвращает:
    - Словарь с данными о погоде или None в случае ошибки
    """
    try:
        city_info = CITIES[city_name]
        
        # Параметры запроса к API Яндекс.Погоды
        headers = {
            'X-Yandex-API-Key': YANDEX_API_KEY
        }
        params = {
            'lat': city_info['lat'],
            'lon': city_info['lon'],
            'lang': 'ru_RU',
            'limit': 1,
            'hours': False,
            'extra': False
        }
        
        # Отправляем запрос
        response = requests.get(YANDEX_WEATHER_URL, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # Получаем текущее время в часовом поясе города
        timezone = pytz.timezone(city_info['timezone'])
        current_time = datetime.now(timezone)
        
        # Извлекаем нужные данные
        fact = data.get('fact', {})
        
        weather_info = {
            'city': city_name,
            'time': current_time.strftime('%H:%M:%S'),
            'date': current_time.strftime('%d.%m.%Y'),
            'temperature': fact.get('temp'),
            'feels_like': fact.get('feels_like'),
            'condition': translate_condition(fact.get('condition')),
            'wind_speed': fact.get('wind_speed'),
            'humidity': fact.get('humidity'),
            'pressure': fact.get('pressure_mm'),
            'icon': get_weather_icon(fact.get('condition'))
        }
        
        return weather_info
        
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе данных для {city_name}: {e}")
        return None
    except Exception as e:
        print(f"Неожиданная ошибка для {city_name}: {e}")
        return None

def translate_condition(condition):
    """
    Переводит код погодного условия на русский язык
    """
    conditions = {
        'clear': 'Ясно',
        'partly-cloudy': 'Малооблачно',
        'cloudy': 'Облачно с прояснениями',
        'overcast': 'Пасмурно',
        'drizzle': 'Морось',
        'light-rain': 'Небольшой дождь',
        'rain': 'Дождь',
        'moderate-rain': 'Умеренно сильный дождь',
        'heavy-rain': 'Сильный дождь',
        'continuous-heavy-rain': 'Длительный сильный дождь',
        'showers': 'Ливень',
        'wet-snow': 'Дождь со снегом',
        'light-snow': 'Небольшой снег',
        'snow': 'Снег',
        'snow-showers': 'Снегопад',
        'hail': 'Град',
        'thunderstorm': 'Гроза',
        'thunderstorm-with-rain': 'Дождь с грозой',
        'thunderstorm-with-hail': 'Гроза с градом'
    }
    return conditions.get(condition, 'Неизвестно')

def get_weather_icon(condition):
    """
    Возвращает эмодзи иконку для погодного условия
    """
    icons = {
        'clear': '☀️',
        'partly-cloudy': '⛅',
        'cloudy': '🌤️',
        'overcast': '☁️',
        'drizzle': '🌦️',
        'light-rain': '🌧️',
        'rain': '🌧️',
        'moderate-rain': '🌧️',
        'heavy-rain': '⛈️',
        'continuous-heavy-rain': '⛈️',
        'showers': '🌧️',
        'wet-snow': '🌨️',
        'light-snow': '🌨️',
        'snow': '❄️',
        'snow-showers': '❄️',
        'hail': '🌨️',
        'thunderstorm': '⛈️',
        'thunderstorm-with-rain': '⛈️',
        'thunderstorm-with-hail': '⛈️'
    }
    return icons.get(condition, '🌍')

@app.route('/')
def index():
    """
    Главная страница приложения
    """
    return render_template('index.html')

@app.route('/api/weather')
def get_weather():
    """
    API endpoint для получения данных о погоде в обоих городах
    Возвращает JSON с данными о погоде
    """
    moscow_weather = get_weather_data('Москва')
    tyumen_weather = get_weather_data('Тюмень')
    
    return jsonify({
        'moscow': moscow_weather,
        'tyumen': tyumen_weather,
        'success': moscow_weather is not None and tyumen_weather is not None
    })

@app.errorhandler(404)
def not_found(error):
    """Обработчик ошибки 404"""
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Обработчик ошибки 500"""
    return jsonify({'error': 'Внутренняя ошибка сервера'}), 500

if __name__ == '__main__':
    # Проверяем наличие API ключа
    if not YANDEX_API_KEY:
        print("⚠️  ВНИМАНИЕ: API ключ Яндекс.Погоды не найден!")
        print("Создайте файл .env и добавьте: YANDEX_API_KEY=ваш_ключ")
        print("Получить ключ можно на: https://yandex.ru/dev/weather/")
    else:
        print("✅ API ключ загружен успешно")
    
    # Запускаем приложение
    app.run(debug=True, host='0.0.0.0', port=5000)