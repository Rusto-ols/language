# 🌍 Language Detector (Streamlit)

Простое веб-приложение на **Streamlit**, которое определяет язык введённого текста с помощью библиотеки **lingua-language-detector**.

## ✨ Возможности
- Определение языка по введённому тексту
- Показ топ-N вариантов (если включено в интерфейсе)
- Порог уверенности и проверка минимальной длины текста

## 🚀 Запуск локально (без Docker)
1. Создай и активируй виртуальное окружение:
   - Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\activate
     ```
2. Установи зависимости:
   ```powershell
   pip install -r requirements.txt
3. Запусти приложение:
```powershell
   pip install -r requirements.txt 
   ```
## 🐳 Запуск через Docker

Собери образ:
```
docker build -t language-app .
```

Запусти контейнер:
```
docker run -p 8501:8501 language-app
```

Открой в браузере: http://localhost:8501

## 📦 Структура проекта

- main.py — Streamlit приложение

- requirements.txt — зависимости Python

- Dockerfile — сборка Docker-образа

- README.md — описание проекта

