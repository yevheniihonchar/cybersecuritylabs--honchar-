"""Локальний аналіз RGB та запис копії без метаданих."""
from pathlib import Path
from PIL import Image
import argparse

def inspect(path, output=None):
    with Image.open(path) as im:
        exif = im.getexif()
        print('Кількість тегів EXIF:', len(exif), 'GPS:', 34853 in exif)
        rgb = im.convert('RGB')
        for name, channel in zip('RGB',rgb.split()):
            hist = channel.histogram()
            print(name, 'мода', hist.index(max(hist)), 'частка одиниць LSB',
                  f'{sum(hist[1::2])/sum(hist):.2%}')
        if output:
            with Path(output).open('xb') as dest:
                Image.frombytes('RGB',rgb.size,rgb.tobytes()).save(dest, format='PNG')
            with Image.open(output) as clean:
                print('Тегів EXIF у копії:', len(clean.getexif()))

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('path')
    p.add_argument('--clean', metavar='NEW.png')
    args = p.parse_args()
    inspect(args.path, args.clean)
