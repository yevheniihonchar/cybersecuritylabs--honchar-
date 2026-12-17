"""Послідовний захист файлу. Запускайте з повної копії репозиторію."""
from pathlib import Path
from hashlib import sha256
from base64 import b64decode, b64encode
from tempfile import TemporaryDirectory
from PIL import Image
from getpass import getpass
from cryptography.exceptions import InvalidTag
import argparse
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from student import EMAIL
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
    user, phrase = EMAIL, 'demo-only-7'
    size = protect(original, cover, dest, user, phrase)
    restored = restore(dest, user, phrase)
    assert restored == original.read_bytes()
    print('Оригінал          ', len(restored), 'байт')
    print('Пакет у PNG       ', size, 'символів Base64')
    print('SHA-256           ', sha256(restored).hexdigest()[:30], '…')
    print('Відновлення        повний побайтовий збіг')
    # Різні перевірки мають відмовити на різних етапах.
    def refused(label, path, address, secret, error):
        try:
            restore(path, address, secret)
        except error:
            print(f'{label:24} {error.__name__}')
        else:
            raise AssertionError(label)
    refused('Чистий PNG', cover, user, phrase, ValueError)
    refused('Хибна фраза', dest, user, 'wrong', InvalidTag)
    refused('Інша адреса', dest, 'other@hneu.net', phrase, InvalidTag)
    with TemporaryDirectory() as folder:
        changed = Path(folder)/'changed.png'
        with Image.open(dest) as image:
            # Перший біт після 11-байтового заголовка.
            x, channel = divmod(11*8, 3)
            pixel = list(image.getpixel((x, 0)))
            pixel[channel] ^= 1
            image.putpixel((x, 0), tuple(pixel))
            image.save(changed)
        refused('Зміна біта PNG (CRC32)', changed, user, phrase, ValueError)
        # Навіть із новою CRC32 підміна зашифрованого вмісту помітна.
        raw = bytearray(b64decode(extract_message(dest)))
        raw[28] ^= 1
        hide_message(cover, b64encode(raw).decode(), changed)
        refused('Підміна з новою CRC32', changed, user, phrase, InvalidTag)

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
