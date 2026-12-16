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

![Результат запуску ЛР3](result.png)
