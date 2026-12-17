"""Лише тестові приклади. Введені дані залишаються у пам'яті."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from student import DATE, FIRST
from getpass import getpass
from datetime import datetime

WORDS = ('password', 'qwerty', 'admin', 'welcome', 'пароль', '123456', 'letmein')
day, month, year = DATE.split('.')
SAMPLES = [FIRST+month, FIRST+year, FIRST+'!'+day+month,
           day+FIRST+'_'+month+'!'+year, FIRST+'#'+year+'password']

def assess(password, name, date):
    """Навчальна шкала. Зв'язок з особою знижує оцінку."""
    day = datetime.strptime(date, '%d.%m.%Y')
    lowered = password.casefold()
    digits = ''.join(c for c in password if c.isdigit())
    types = sum(any(check(c) for c in password) for check in
                (str.isupper, str.islower, str.isdigit, lambda c: not c.isalnum()))
    score = min(len(password) // 3, 6) + types
    tips = []
    if any(part in lowered for part in name.casefold().split() if len(part) >= 2):
        score -= 3
        tips.append("прибрати ім’я")
    if day.strftime('%Y') in digits or day.strftime('%d%m') in digits:
        score -= 2
        tips.append('прибрати дату')
    if any(word in lowered for word in WORDS):
        score -= 3
        tips.append('замінити слово')
    if len(password) < 15:
        tips.append('подовжити')
    if len(set(lowered)) < 5:
        score = min(2, score)
        tips.append('уникати повторів')
    return max(1, score), tips or ['перевірити унікальність']

if __name__ == '__main__':
    if '--check' in sys.argv:
        who = input("Ім’я або транслітерація з прикладу: ")
        date = input('Дата ДД.ММ.РРРР: ')
        print(assess(getpass('Лише вигаданий приклад: '), who, date))
    else:
        print('Тест     Довжина    Бал     Рекомендації')
        for i, value in enumerate(SAMPLES, 1):
            score, tips = assess(value, FIRST, DATE)
            print(f'{i:>2}       {len(value):>5}      {score:>2}/10   {", ".join(tips)}')
