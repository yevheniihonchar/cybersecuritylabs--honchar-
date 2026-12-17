"""Локальне шифрування повідомлень. Для обох сторін потрібен спільний секрет."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from student import EMAIL
from os import urandom
from hashlib import pbkdf2_hmac
from base64 import b64encode, b64decode
from getpass import getpass
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

def key(address, secret, salt):
    if not secret or not address.strip():
        raise ValueError('Задайте адресу й фразу')
    # Адреса визначає контекст, але не замінює секрет.
    value = (address.strip().lower() + '\0' + secret).encode()
    return pbkdf2_hmac('sha256', value, salt, 600000, 32)

def encrypt(data, address, secret):
    salt, nonce = urandom(16), urandom(12)
    cipher = AESGCM(key(address, secret, salt))
    sealed = cipher.encrypt(nonce, data, b'lab05-v1')
    return b64encode(salt + nonce + sealed).decode('ascii')

def decrypt(token, address, secret):
    raw = b64decode(token, validate=True)
    if len(raw) < 44:
        raise ValueError('Неповний пакет')
    cipher = AESGCM(key(address, secret, raw[:16]))
    return cipher.decrypt(raw[16:28], raw[28:], b'lab05-v1')

def demo():
    user, phrase = EMAIL, 'demo-only'
    msg = 'Зустрінемось біля бібліотеки о 15:00.'.encode()
    token = encrypt(msg, user, phrase)
    restored = decrypt(token, user, phrase)
    assert restored == msg
    print('Адресат       ', user[0] + '***@' + user.split('@')[1])
    print('Пакет Base64  ', len(token), 'символів')
    print('Відновлено    ', restored.decode())
    changed = bytearray(b64decode(token))
    changed[-1] ^= 1
    second = encrypt(msg, user, phrase)
    assert second != token and decrypt(second, user, phrase) == msg
    print('Два пакети різні, обидва тексти збігаються')
    for title, test, password, address, error in [
        ('Інша фраза', token, 'wrong', user, InvalidTag),
        ('Зміна пакета', b64encode(changed), phrase, user, InvalidTag),
        ('Інша адреса', token, phrase, 'other@'+user.split('@')[1], InvalidTag),
        ('Обрізаний пакет', b64encode(changed[:20]), phrase, user, ValueError)]:
        try:
            decrypt(test, address, password)
        except error:
            print(f'{title:18} відхилено')
        else:
            raise AssertionError(title)

if __name__ == '__main__':
    if len(sys.argv) == 1:
        demo()
    elif sys.argv[1] in ('send', 'read'):
        user, phrase = input('Адреса отримувача: '), getpass('Спільна фраза: ')
        try:
            if sys.argv[1] == 'send':
                print(encrypt(input('Текст: ').encode(), user, phrase))
            else:
                print(decrypt(input('Пакет Base64: ').strip(), user, phrase).decode())
        except (InvalidTag, ValueError):
            sys.exit('Не вдалося обробити повідомлення. Перевірте дані.')
    else:
        sys.exit('Оберіть send або read')
