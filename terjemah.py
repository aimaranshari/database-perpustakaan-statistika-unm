import time

from deep_translator import GoogleTranslator, MyMemoryTranslator


def _pecah(teks: str, maks: int = 450):
    """MyMemory membatasi ~500 karakter per permintaan."""
    bagian, sekarang = [], ""
    for kata in teks.split():
        if len(sekarang) + len(kata) + 1 > maks:
            bagian.append(sekarang)
            sekarang = kata
        else:
            sekarang = f"{sekarang} {kata}".strip()
    if sekarang:
        bagian.append(sekarang)
    return bagian


def id_ke_en(teks: str) -> str:
    """Terjemahkan Indonesia -> Inggris. Coba Google (2x), lalu cadangan MyMemory."""
    teks = teks.strip()
    galat = None

    for percobaan in range(2):
        try:
            return GoogleTranslator(source="id", target="en").translate(teks)
        except Exception as e:
            galat = e
            time.sleep(1.5)

    try:
        mm = MyMemoryTranslator(source="id-ID", target="en-US")
        return " ".join(mm.translate(b) for b in _pecah(teks))
    except Exception as e:
        galat = e

    raise galat
