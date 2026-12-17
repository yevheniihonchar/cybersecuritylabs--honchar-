"""Побітовий запис тексту в RGB. Призначено для навчальних PNG."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from student import DATE, NAME
from zlib import crc32
import argparse
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent
HEADER = b'LR3'

def rgb(path):
    with Image.open(path) as im:
        return im.convert('RGB')

def hide_message(source, text, dest):
    """Маркер, довжина UTF-8, контрольна сума та повідомлення."""
    im = rgb(source)
    data = text.encode('utf-8')
    packet = HEADER + len(data).to_bytes(4, 'big') + crc32(data).to_bytes(4, 'big') + data
    pixels = bytearray(im.tobytes())
    if len(packet) * 8 > len(pixels):
        raise ValueError('Замало місця у контейнері')
    for i, byte in enumerate(packet):
        for j in range(8):
            bit = (byte >> (7 - j)) & 1
            index = i * 8 + j
            pixels[index] = (pixels[index] & 254) | bit
    if Path(source).resolve() == Path(dest).resolve() or Path(dest).suffix.lower() != '.png':
        raise ValueError('Потрібен окремий файл PNG')
    Image.frombytes('RGB', im.size, bytes(pixels)).save(dest)

def extract_message(source):
    pixels = rgb(source).tobytes()
    def read(start, length):
        # Один байт із восьми послідовних каналів.
        if (start + length) * 8 > len(pixels):
            raise ValueError('Помилка довжини')
        return bytes(sum((pixels[i*8+j] & 1) << (7-j) for j in range(8))
                     for i in range(start, start+length))
    if read(0, 3) != HEADER:
        raise ValueError('Маркер LR3 відсутній')
    size = int.from_bytes(read(3, 4), 'big')
    data = read(11, size)
    if crc32(data) != int.from_bytes(read(7, 4), 'big'):
        raise ValueError('Помилка CRC32')
    return data.decode('utf-8')

def compare(a, b, dest):
    before, after = rgb(a), rgb(b)
    delta = ImageChops.difference(before, after)
    counts = [sum(ch.histogram()[1:]) for ch in delta.split()]
    if hasattr(delta, 'get_flattened_data'):
        changed = sum(bool(r or g or b) for r,g,b in delta.get_flattened_data())
    else:
        # Для Pillow 11 використовуємо максимальну різницю серед каналів.
        red, green, blue = delta.split()
        mask = ImageChops.lighter(red, ImageChops.lighter(green, blue))
        changed = sum(mask.histogram()[1:])
    total = before.width * before.height
    print(f'Пікселі зі змінами    {changed} із {total} ({100*changed/total:.5f} %)')
    print('Канали R, G, B       ', *counts)
    print('Розміри у байтах     ', Path(a).stat().st_size, Path(b).stat().st_size)
    # Показуємо верхні рядки з ненульовою різницею.
    box = delta.getbbox()
    if box:
        crop = delta.crop((0,0,min(before.width, max(80, box[2])),min(before.height,box[3]+2)))
        crop.point(lambda x: min(x*255,255)).resize((crop.width*5,crop.height*16), Image.Resampling.NEAREST).save(dest)

def demo():
    source, dest = ROOT/'source.png', ROOT/'hidden.png'
    text = NAME + ' ' + DATE
    with Image.open(ROOT/'photo.jpg') as photo:
        print('EXIF у JPEG / PNG    ', len(photo.getexif()), '/', len(rgb(source).getexif()))
        assert photo.convert('RGB').tobytes() == rgb(source).tobytes()
    # Створюємо контейнер заново. Якщо RGB збігається, зберігаємо
    # попереднє стиснення PNG, яке може залежати від версії Pillow.
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as tmp:
        fresh = Path(tmp)/'hidden.png'
        hide_message(source, text, fresh)
        try:
            with Image.open(dest) as saved:
                same = (saved.format == 'PNG' and saved.mode == 'RGB'
                        and saved.size == rgb(source).size
                        and saved.tobytes() == rgb(fresh).tobytes())
        except OSError:
            same = False
        if not same:
            dest.write_bytes(fresh.read_bytes())
    restored = extract_message(dest)
    print('Повідомлення         ', restored)
    print('Байтів UTF-8         ', len(text.encode()))
    compare(source, dest, ROOT/'diff.png')
    assert restored == text
    print('Перевірка тексту      збіг')

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--hide', nargs=2, metavar=('INPUT', 'OUTPUT'))
    p.add_argument('--read')
    args = p.parse_args()
    if args.hide:
        hide_message(args.hide[0], input('Текст: '), args.hide[1])
    elif args.read:
        print(extract_message(args.read))
    else:
        demo()
