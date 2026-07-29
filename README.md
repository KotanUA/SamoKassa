
# SamoKassa by Hetman

Проект-ядро для касс самообслуживания


[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Monobank API](https://img.shields.io/badge/API-Monobank-red.svg?style=for-the-badge)](https://api.monobank.ua/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)


## Features

- Работа с тестовым API от MonoBank, возможность быстрой замены токена на реальный
- Оформление подписки 'SamoKassa PREMIUM' через тестовый API
- Предоставление ссылки для фейковой оплаты в виде QR-code
- Telegram-based Two-factor authentication (2FA)
- Отправка одноразовых кодов для регистрации/сброса пароля на почту юзера
- Полноценная система бонусов за покупки 
- Плюшки для PREMIUM-юзеров: +20% к бонусам, случайная скидка (от 5% до 15%) на весь чек
- Применение ПДВ (20%)
- Возможность привязать Telegram к учетной записи
- Отправка чеков на почту юзера
- Возможность покупки товаров через Telegram-бота
- Скан штрих-кодов и QR-кодов через вебкамеру


## Tech Stack

**Used API:** MonoBank Test API

**DataBase:** Suberbase(PostgreSQL)

**Email sender:** SMTP Server


## Installation

Установка и запуск
```bash
  git clone https://github.com/KotanUA/SamoKassa.git
  
  cd SamoKassa

  pip install -r requirements.txt

  python main.py
```


## Environment Variables

Для запуска проекта вам понадобится создать файл `.env` в корневой директории и добавить следующие переменные:

`MONO_API`=ваш_токен_монобанка

`BOT_TOKEN`=токен_телеграм_бота

`SENDER_EMAIL`=почта_для_рассылки_чеков

`APP_PASSWORD`=пароль_приложения_почты

`SUPERBASE_URL`=Ссылка на БД

`SUPERBASE_API`=Ключ от БД
## Roadmap

В планах на реализацию:
- Разработка и внедрение полноценного GUI

- Добавить функционал сканер QR-кодов и штрих-кодов

- Фиксы багов


## Authors

- [@Hetman](https://github.com/KotanUA)

