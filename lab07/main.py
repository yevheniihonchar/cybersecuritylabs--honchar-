"""Послідовний захист файлу. Запускайте з повної копії репозиторію."""
from pathlib import Path
from hashlib import sha256
from getpass import getpass
from cryptography.exceptions import InvalidTag
import argparse
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from lab03.main import hide_message, extract_message
from lab05.main import encrypt, decrypt

def protect(source, cover, dest, user, password):
    # Усі проміжні дані залишаються в пам'яті.
    packet = encrypt(Path(source).read_bytes(), user, password)
    hide_message(cover, packet, dest)
    return len(packet)

def restore(container, user, password):
    packet = extract_message(container)
    return decrypt(packet, user, password)

def demo():
    cover = ROOT.parent/'lab03'/'source.png'
    original = ROOT.parent/'lab04'/'plan.txt'
    dest = ROOT/'protected.png'
    user, phrase = 'recipient@example.invalid', 'demo-only-7'
    size = protect(original, cover, dest, user, phrase)
    restored = restore(dest, user, phrase)
    assert restored == original.read_bytes()
    print('Оригінал          ', len(restored), 'байт')
    print('Пакет у PNG       ', size, 'символів Base64')
    print('SHA-256           ', sha256(restored).hexdigest()[:30], '…')
    print('Відновлення        повний побайтовий збіг')
    for name, path, secret in [('Вихідне фото', cover, phrase), ('Хибна фраза', dest, 'wrong')]:
        try:
            restore(path, user, secret)
        except (ValueError, InvalidTag):
            print(f'{name:18} доступу немає')
        else:
            raise AssertionError(name)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    commands = parser.add_mutually_exclusive_group()
    commands.add_argument('--pack', nargs=3, metavar=('FILE', 'COVER', 'PNG'))
    commands.add_argument('--unpack', nargs=2, metavar=('PNG', 'FILE'))
    args = parser.parse_args()
    if not (args.pack or args.unpack):
        demo()
    else:
        output = Path((args.pack or args.unpack)[-1])
        if output.exists():
            sys.exit('Вкажіть нове ім’я для результату')
        user, phrase = input('Адреса: '), getpass('Спільна фраза: ')
        try:
            if args.pack:
                protect(*args.pack, user, phrase)
            else:
                data = restore(args.unpack[0], user, phrase)
                with output.open('xb') as stream:
                    stream.write(data)
            print('Готово', output)
        except (ValueError, InvalidTag):
            sys.exit('Перевірте місткість PNG, цілісність даних, адресу та фразу.')
