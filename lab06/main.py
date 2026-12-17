"""Ізольований дослід з трьома вигаданими записами. Жодних з'єднань з мережею."""
from pathlib import Path
from contextlib import closing
import sqlite3
import sys

# Контрольні рядки для автоматичного порівняння.
CASES = ('Лада', "Лук'ян", 'Софія', "Лада' OR name='Марко")

def search(db, value):
    """Захищений пошук передає ім’я окремим параметром."""
    return db.execute('SELECT name, section, email, birth FROM demo WHERE name = ?', (value,)).fetchall()

def experiment(db, value):
    # Тільки локальна таблиця у пам’яті. Обмежуємо читання і час запиту.
    allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ}
    def authorize(action, table, column, schema, trigger):
        if action in allowed and (action != sqlite3.SQLITE_READ or table == 'demo'):
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY
    db.set_authorizer(authorize)
    db.set_progress_handler(lambda: 1, 5000)
    try:
        old = db.execute("SELECT name, section, email, birth FROM demo WHERE name = '" + value + "'").fetchall()
    except sqlite3.Error:
        old = None
    finally:
        db.set_progress_handler(None, 0)
        db.set_authorizer(None)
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
            old, safe = experiment(db, CASES[i])
            print(f'{label:18} {show(old):20} {show(safe)}')
            assert len(safe) == (1, 1, 0, 0)[i]
        assert [r[0] for r in old] == ['Лада', 'Марко']
        print('Додаткові дані першої версії:')
        for row in old:
            print('  ', *row)
        print('У таблиці після досліду:', db.execute('SELECT COUNT(*) FROM demo').fetchone()[0])
        if '--search' in sys.argv:
            value = input("Ім’я для обох версій: ")
            if not value or len(value) > 60 or '\x00' in value:
                sys.exit('Введіть від 1 до 60 символів без нульового байта.')
            print(f'\nВведене ім’я: {value}')
            for label, rows in zip(('Підстановка', 'Параметр'), experiment(db, value)):
                print(label, show(rows))
                for row in rows or []:
                    print('  ', *row)
