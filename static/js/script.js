// Функция для обновления данных о погоде
async function updateWeather() {
    try {
        // Показываем индикатор загрузки
        document.querySelectorAll('.loading').forEach(el => {
            el.textContent = 'Обновление...';
            el.style.color = '#667eea';
        });

        // Отправляем запрос к API
        const response = await fetch('/api/weather');
        const data = await response.json();

        if (data.success) {
            // Обновляем данные для Москвы
            if (data.moscow) {
                updateCityWeather('moscow', data.moscow);
            }

            // Обновляем данные для Тюмени
            if (data.tyumen) {
                updateCityWeather('tyumen', data.tyumen);
            }

            // Обновляем время последнего обновления
            const now = new Date();
            document.getElementById('last-update').textContent = 
                now.toLocaleTimeString('ru-RU');

            // Скрываем индикатор загрузки
            document.querySelectorAll('.loading').forEach(el => {
                el.textContent = '✓ Обновлено';
                el.style.color = '#4ecdc4';
            });

        } else {
            throw new Error('Не удалось получить данные');
        }

    } catch (error) {
        console.error('Ошибка при обновлении погоды:', error);
        
        // Показываем ошибку
        document.querySelectorAll('.loading').forEach(el => {
            el.textContent = '⚠ Ошибка';
            el.style.color = '#ff6b6b';
        });
    }
}

// Функция для обновления данных конкретного города
function updateCityWeather(cityPrefix, weatherData) {
    // Обновляем иконку
    document.getElementById(`${cityPrefix}-icon`).textContent = weatherData.icon;

    // Обновляем время и дату
    document.getElementById(`${cityPrefix}-time`).textContent = weatherData.time;
    document.getElementById(`${cityPrefix}-date`).textContent = weatherData.date;

    // Обновляем температуру
    document.getElementById(`${cityPrefix}-temp`).textContent = 
        `${weatherData.temperature > 0 ? '+' : ''}${weatherData.temperature}°C`;

    // Обновляем ощущаемую температуру
    document.getElementById(`${cityPrefix}-feels`).textContent = 
        `${weatherData.feels_like > 0 ? '+' : ''}${weatherData.feels_like}°C`;

    // Обновляем условия
    document.getElementById(`${cityPrefix}-condition`).textContent = weatherData.condition;

    // Обновляем дополнительную информацию
    document.getElementById(`${cityPrefix}-wind`).textContent = `${weatherData.wind_speed} м/с`;
    document.getElementById(`${cityPrefix}-humidity`).textContent = `${weatherData.humidity}%`;
    document.getElementById(`${cityPrefix}-pressure`).textContent = `${weatherData.pressure} мм`;

    // Добавляем анимацию обновления
    const card = document.getElementById(`${cityPrefix}-card`);
    card.style.animation = 'none';
    setTimeout(() => {
        card.style.animation = 'fadeInUp 0.5s ease';
    }, 10);
}

// Обработчик кнопки обновления
document.getElementById('refresh-btn').addEventListener('click', () => {
    updateWeather();
    
    // Анимация кнопки
    const btn = document.getElementById('refresh-btn');
    btn.style.transform = 'rotate(360deg)';
    setTimeout(() => {
        btn.style.transform = 'rotate(0deg)';
    }, 600);
});

// Первоначальная загрузка данных
updateWeather();

// Автоматическое обновление каждые 60 секунд
setInterval(updateWeather, 60000);

// Обновление времени каждую секунду (локально, без запроса к серверу)
setInterval(() => {
    const moscowTime = new Date().toLocaleTimeString('ru-RU', {
        timeZone: 'Europe/Moscow',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
    
    const tyumenTime = new Date().toLocaleTimeString('ru-RU', {
        timeZone: 'Asia/Yekaterinburg',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
    
    document.getElementById('moscow-time').textContent = moscowTime;
    document.getElementById('tyumen-time').textContent = tyumenTime;
}, 1000);