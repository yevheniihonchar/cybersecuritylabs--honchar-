"""Збирає вивід демонстраційної програми в локальну HTML-сторінку."""
import argparse
import subprocess
import sys
import webbrowser
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent
NAMES = ['Перевірка паролів', 'Класичні шифри', 'Прихований текст',
         'Перевірка підпису', 'Шифрування листа', 'Пошук у SQLite', 'Відновлення файлу']

def page(title, text):
    return f'''<!doctype html><html lang="uk"><meta charset="utf-8"><title>{escape(title)}</title>
    <style>
    body{{margin:0;background:#102c39;color:#fcfcf3;font:20px "Segoe UI",sans-serif}}
    main{{padding:34px 42px}}h1{{margin:0 0 22px;font-size:32px;color:#83ebcd}}
    pre{{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;font:21px/1.65 Consolas,monospace}}
    </style><main><h1>{escape(title)}</h1><pre>{escape(text.strip())}</pre></main></html>'''

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('number', type=int, choices=range(1, 8))
    p.add_argument('--view', action='store_true')
    args = p.parse_args()
    folder = ROOT/f'lab{args.number:02}'
    data = subprocess.check_output([sys.executable, '-X', 'utf8', str(folder/'main.py')], encoding='utf8')
    print(data)
    if args.view:
        report = folder/'result.html'
        report.write_text(page(NAMES[args.number-1],data), encoding='utf8')
        webbrowser.open(report.as_uri())
