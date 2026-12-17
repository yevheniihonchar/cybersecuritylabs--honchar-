"""Три класичні шифри для латиниці A-Z."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from student import DATE, SURNAME
from datetime import datetime
from math import gcd

def keys(date, surname):
    d = datetime.strptime(date, '%d.%m.%Y')
    if not (surname.isascii() and surname.isalpha()):
        raise ValueError('Введіть прізвище латиницею')
    shift = sum(int(x) for x in date if x.isdigit()) % 26 or 1
    a = d.month
    while gcd(a, 26) != 1:
        a += 1
    return {'Цезар': (1, [shift]), 'Віженер': (1, [ord(c)-97 for c in surname.lower()]),
            'Афінний': (a, [d.day % 26])}

def cipher(text, a, shifts, decrypt=False):
    # Для Цезаря та Віженера множник дорівнює 1.
    result = []
    index = 0
    for ch in text:
        if not ch.isascii() or not ch.isalpha():
            result.append(ch)
            continue
        base = 65 if ch.isupper() else 97
        x = ord(ch) - base
        b = shifts[index % len(shifts)]
        y = (x-b) * pow(a, -1, 26) if decrypt else a*x+b
        result.append(chr(base + y % 26))
        index += 1
    return ''.join(result)

if __name__ == '__main__':
    s = 'Meet me near the blue bridge at noon.'
    surname, date = SURNAME, DATE
    if '--input' in sys.argv:
        s, surname, date = input('Текст A-Z: '), input('Прізвище A-Z: '), input('ДД.ММ.РРРР: ')
    params = keys(date, surname)
    print('Текст       ', s)
    for method, key in params.items():
        coded = cipher(s, *key)
        assert cipher(coded, *key, decrypt=True) == s
        print(f'{method:<12} {coded}   ({len(coded)})')
    own = cipher(s, *params['Цезар'])
    rows = [cipher(own, 1, [k], True) for k in range(1,26)]
    print('Збіг для зсуву', rows.index(s)+1)
    print('Три зворотні перетворення успішні')
    if '--input' in sys.argv:
        print(*enumerate(rows, 1), sep='\n')
    else:
        Path(__file__).with_name('shifts.txt').write_text(
            '\n'.join(f'{k:2}  {line}' for k,line in enumerate(rows,1)), encoding='utf8', newline='\n')
