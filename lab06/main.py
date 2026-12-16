"""Ізольований дослід з трьома вигаданими записами. Жодних з'єднань з мережею."""
from pathlib import Path
from contextlib import closing
import sqlite3
import sys

# Фіксовані контрольні приклади для однієї таблиці у пам'яті.
CASES = ('Лада', "Лук'ян", 'Софія', "Лада' OR name='Марко")

def search(db, value):
    """Інтерактивний пошук завжди передає значення параметром."""
    return db.execute('SELECT name, note FROM demo WHERE name = ?', (value,)).fetchall()

def experiment(db, case_id):
    # Небезпечну побудову рядка обмежено фіксованими тестами.
    value = CASES[case_id]
    try:
        old = db.execute("SELECT name, note FROM demo WHERE name = '" + value + "'").fetchall()
    except sqlite3.OperationalError:
        old = None
    return old, search(db, value)

def show(rows):
    if rows is None:
        return 'помилка'
    return ', '.join(r[0] for r in rows) or 'немає'

if __name__ == '__main__':
    with closing(sqlite3.connect(':memory:')) as db:
        db.executescript(Path(__file__).with_name('data.sql').read_text(encoding='utf-8-sig'))
        db.execute('PRAGMA query_only = ON')
        print('Приклад            Підстановка          Параметр')
        for i, label in enumerate(('Лада', "Лук'ян", 'Софія', 'Зміна умови')):
            old, safe = experiment(db, i)
            print(f'{label:18} {show(old):20} {show(safe)}')
            assert len(safe) == (1, 1, 0, 0)[i]
        assert [r[0] for r in old] == ['Лада', 'Марко']
        print('У таблиці після досліду:', db.execute('SELECT COUNT(*) FROM demo').fetchone()[0])
        if '--search' in sys.argv:
            print(search(db, input("Ім’я для точного пошуку: ")))
