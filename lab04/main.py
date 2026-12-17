"""Навчальний RSA без доповнення. Не застосовувати для реальних підписів."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from student import DATE, NAME
from hashlib import sha256
from math import gcd
from getpass import getpass
import json
from sympy import nextprime

ROOT = Path(__file__).resolve().parent

def generate(name, date, word):
    # Детермінована пара потрібна тільки для відтворення досліду.
    seed = sha256((name + date + word).encode()).digest()
    e = 65537
    def prime(label):
        x = int.from_bytes(sha256(seed + label).digest(), 'big') | (1 << 255)
        p = int(nextprime(x))
        while gcd(p-1, e) != 1:
            p = int(nextprime(p))
        return p
    p, q = prime(b'P'), prime(b'Q')
    if p == q:
        raise ValueError('Оберіть інше слово')
    d = pow(e, -1, (p-1)*(q-1))
    return (p*q, d), (p*q, e)

def digest(data):
    return int.from_bytes(sha256(data).digest(), 'big')

def sign(data, private):
    n, d = private
    return pow(digest(data), d, n)

def verify(data, signature, public):
    n, e = public
    return 0 <= signature < n and pow(signature, e, n) == digest(data)

def run(path, folder, params):
    folder.mkdir(exist_ok=True)
    private, public = generate(*params)
    if folder.name == 'local':
        (folder/'private.json').write_text(json.dumps(private))
    (folder/'public.json').write_text(json.dumps(public))
    data = path.read_bytes()
    signature = sign(data, private)
    (folder/'signature.txt').write_text(str(signature))
    public = json.loads((folder/'public.json').read_text())
    saved = int((folder/'signature.txt').read_text())
    print('SHA-256      ', sha256(data).hexdigest()[:32], '…')
    for title, body, sig, expected in [
        ('Оригінал', data, saved, True),
        ('Додано один байт', data+b'!', saved, False),
        ('Змінено біт підпису', data, saved ^ 1, False),
        ('Замість підпису хеш', data, digest(data), False)]:
        valid = verify(body, sig, public)
        print(f'{title:25}', 'підпис дійсний' if valid else 'відхилено')
        assert valid == expected

if __name__ == '__main__':
    if len(sys.argv) > 1:
        run(Path(sys.argv[1]), ROOT/'local', (input("Ім’я: "), input('Дата: '), getpass('Тестове слово: ')))
    else:
        run(ROOT/'plan.txt', ROOT/'demo', (NAME, DATE, 'demo-only'))
