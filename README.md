# Smart-Notes 📝

Умные заметки — приложение для управления заметками с тегами, созданное на PyQt5. И скоро сделаю нормальную иконку!

## Возможности

- ✨ Создание, удаление и сохранение заметок
- 🏷️ Добавление тегов к заметкам
- 🔍 Поиск заметок по тегу
- 💾 Автосохранение при вводе текста
- 🎨 Красивый интерфейс

## Установка

### Способ 1: Portable (готовый exe)

1. Скачайте последнюю версию с [Releases](https://github.com/f0XSly3/Smart-Notes/releases)
2. Распакуйте папку `Smart-Notes`
3. Запустите `Smart-Notes.exe`

### Способ 2: Собрать установщик

1. Установите [Inno Setup](https://jrsoftware.org/isdl.php)
2. Запустите `build-installer.bat` в корне проекта
3. Готовый установщик появится в папке `installer/`

## Запуск из исходников

```bash
pip install PyQt5
python notes_app.py
```

## Сборка exe

```bash
pip install PyInstaller
cd temp_build
pyinstaller --windowed --name "Smart-Notes" --clean notes_app.py
```

## Автор

Сделано с любовью автора

## Лицензия

MIT
