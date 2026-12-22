from PIL import Image, ImageDraw, ImageFont

# Создаём иконку 256x256
img = Image.new('RGBA', (256, 256), (76, 175, 80, 255))  # зелёный фон
draw = ImageDraw.Draw(img)

# Рисуем скруглённый прямоугольник (заметка)
draw.rounded_rectangle([40, 30, 216, 226], radius=20, fill=(255, 255, 255, 255))

# Рисуем линии текста
for i in range(5):
    y = 70 + i * 28
    width = 140 if i < 4 else 80
    draw.rounded_rectangle([70, y, 70 + width, y + 16], radius=4, fill=(200, 200, 200, 255))

# Рисуем карандаш/галочку в углу
draw.polygon([180, 160, 200, 160, 210, 170, 210, 190, 190, 190, 180, 200], fill=(76, 175, 80, 255))

# Сохраняем как PNG
img.save(r'C:\Users\Натали\notes_app\Smart_Notes.png')

# Конвертируем в ICO для Windows
img.save(r'C:\Users\Натали\notes_app\Smart_Notes.ico', format='ICO', sizes=[(256, 256)])

print("Иконка создана!")
