"""Перевірки запускаються без мережі."""
import random
from student import DATE, NAME, EMAIL, TICKET
from hashlib import sha256
from tempfile import TemporaryDirectory
from pathlib import Path
import sqlite3
from contextlib import closing
from cryptography.exceptions import InvalidTag
from PIL import Image
from lab01.main import assess
from lab02.main import keys, cipher
from lab03.main import hide_message, extract_message
from lab04.main import generate, sign, verify
from lab05.main import encrypt, decrypt
from lab06.main import experiment, search, CASES
from lab07.main import protect, restore

ROOT = Path(__file__).resolve().parent


def rejects(error, call, *args):
    try:
        call(*args)
    except error:
        return
    raise AssertionError(call.__name__)

def check(folder):
    user = EMAIL
    # Номер студентського квитка задає seed для відтворення даних.
    rng = random.Random(TICKET)
    assert assess('','',DATE)[0] == 1
    assert assess('Yevhenii2005','Yevhenii',DATE)[0] == 2
    print('01  Порожній рядок і збіг імені з роком')
    for a,b in keys(DATE,'Honchar').values():
        for line in ('Ab-Z', '123?', 'Привіт! A', ''):
            assert cipher(cipher(line, a,b),a,b,True)==line
    p = keys(DATE,'Honchar')
    assert p['Цезар'] == (1,[16]) and p['Афінний'] == (15,[24])
    assert cipher('Meet me near the blue bridge at noon.', *p['Віженер']).endswith('uofu.')
    print('02  Три шифри, по чотири перевірки')
    cover, dest = folder/'a.png', folder/'b.png'
    Image.new('RGB',(8,8)).save(cover)
    hide_message(cover, 'a'*13, dest)
    assert extract_message(dest)=='a'*13
    rejects(ValueError, hide_message, cover, 'a'*14, dest)
    rejects(ValueError, extract_message, cover)
    print('03  Межа місткості 13 байтів, переповнення і чистий PNG')
    priv,pub=generate(NAME,DATE,'for-test')
    data=rng.randbytes(128)
    print('Номер студентського квитка', TICKET)
    print('SHA-256 для 128 байтів', sha256(data).hexdigest()[:16])
    sig=sign(data,priv)
    assert verify(data,sig,pub) and not verify(data+b'.',sig,pub)
    assert not verify(data,sig+pub[0],pub)
    print('04  Оригінал, змінений файл і підпис поза діапазоном')
    t=encrypt(data,user,'demo')
    assert t!=encrypt(data,user,'demo') and decrypt(t,user,'demo')==data
    rejects(InvalidTag,decrypt,t,'other@hneu.net','demo')
    rejects(ValueError,decrypt,'AA==',user,'demo')
    print('05  Випадкова сіль і nonce, інша адреса, обрізаний пакет')
    with closing(sqlite3.connect(':memory:')) as db:
        db.executescript((ROOT/'lab06/data.sql').read_text(encoding='utf-8-sig'))
        db.execute('PRAGMA query_only=ON')
        assert len(search(db,"Лук'ян"))==1
        old,new=experiment(db,CASES[3])
        assert len(old)==2 and not new
        for v in ('',' ','Лада ','Лада','Лук’ян',"Лук'ян"):
            print(f'06  {v!r:16} записів у точному пошуку  {len(search(db,v))}')
    path=folder/'random.bin'
    path.write_bytes(data)
    protect(path,ROOT/'lab03/source.png',dest,user,'demo')
    assert restore(dest,user,'demo')==data
    rejects(InvalidTag,restore,dest,user,'wrong')
    print('07  Відновлено 128 випадкових байтів, іншу фразу відхилено')

if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        check(Path(tmp))
    print('Усі перевірки пройдено.')
