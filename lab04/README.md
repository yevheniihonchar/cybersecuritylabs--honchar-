# Особистий цифровий підпис

Відкрийте термінал у корені репозиторію. Якщо [залежності](../requirements.txt) уже встановлено, виконайте лише другу команду.

```powershell
python -m pip install -r requirements.txt
python run.py 4 --view
```

Програма створює навчальний підпис RSA для [plan.txt](plan.txt). У папці [demo](demo/) є відкритий ключ і підпис. Оригінал проходить перевірку. Зміна одного байта документа або одного біта підпису призводить до відмови.

Для іншого тестового документа вкажіть шлях після `python lab04/main.py`. Наприклад, команда `python lab04/main.py lab04/plan.txt` запропонує ввести ім’я, дату й тестове слово. Результати збережуться в `lab04/local/`. Приватний ключ залишайте локально. Навчальна реалізація RSA призначена лише для цього досліду.

Окремий приклад OpenPGP складається з документа `plan.txt`, підпису `plan.asc` і відкритого ключа `sender.asc`. Якщо встановлено GnuPG, виконайте перевірку в окремій папці ключів.

```powershell
New-Item -ItemType Directory -Force lab04/local
gpg --homedir lab04/local --import lab04/sender.asc
gpg --homedir lab04/local --verify lab04/plan.asc lab04/plan.txt
```

Для запуску без аргументів програма бере повне ім’я і дату з `student.py`. У папці `demo` вона зберігає лише відкритий ключ і підпис.

![Результат запуску ЛР4](result.png)

Посилання на репозиторій: [https://github.com/yevheniihonchar/cybersecuritylabs--honchar-](https://github.com/yevheniihonchar/cybersecuritylabs--honchar-)
