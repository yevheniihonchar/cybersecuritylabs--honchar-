# Невидимі дані у власних файлах

Відкрийте термінал у корені репозиторію. Якщо [залежності](../requirements.txt) уже встановлено, виконайте лише другу команду.

```powershell
python -m pip install -r requirements.txt
python run.py 3 --view
```

[source.png](source.png) містить вихідне зображення, [hidden.png](hidden.png) містить прихований рядок, а [diff.png](diff.png) показує збільшений фрагмент різниці.

Щоб записати власний текст, виконайте першу команду та введіть коротку фразу. Друга команда читає її з нового PNG.

```powershell
python lab03/main.py --hide lab03/source.png lab03/local-message.png
python lab03/main.py --read lab03/local-message.png
```

Виберіть нову назву для вихідного файла. Перетворення на JPEG може змінити біти з повідомленням.

Повідомлення складається з ПІБ і дати з `student.py`. Оригінал [photo.jpg](photo.jpg) та PNG мають однакові значення RGB після декодування. Запустіть `python lab03/photos.py lab03/photo.jpg` для перегляду EXIF і гістограм. Щоб записати нову копію без метаданих, додайте `--clean lab03/clean.png`.

Змінився 161 піксель із 1 228 800 (0,01310 %). За каналами R, G та B змінилось відповідно 94, 90 і 82 значення. [Звіт Img2Go](img2go-compare.png) показує окрему метрику Butteraugli 0,44. На [карті відмінностей](img2go-map.png) можна порівняти весь кадр зі збільшеним фрагментом у diff.png.

![Результат запуску ЛР3](result.png)

Для звіту використано Pillow 13.0.0. Інші версії можуть стискати PNG інакше. Програма повторно створює контейнер у тимчасовій папці. Якщо всі значення RGB збігаються, вона зберігає наявний PNG без повторного стиснення.

Посилання на репозиторій: [https://github.com/yevheniihonchar/cybersecuritylabs--honchar-](https://github.com/yevheniihonchar/cybersecuritylabs--honchar-)
