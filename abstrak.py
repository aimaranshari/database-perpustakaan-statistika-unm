"""Mengambil isi abstrak saja dari hasil OCR halaman abstrak skripsi.

Dibuang: judul "ABSTRAK", paragraf sitasi di atas (Nama, tahun, judul, skripsi,
prodi, universitas, pembimbing), dan bagian "Kata Kunci" ke bawah.
"""
import re

SITASI_AKHIR = re.compile(
    r"\(\s*(?:dibimbing|di\s*bimbing|dibimbin\w*|pembimbing)\b[^)]*\)\.?", re.I)
KATA_KUNCI = re.compile(r"\b(?:kata\s*[-]?\s*kunci|key\s*words?|keywords?)\b\s*[:;.]?", re.I)
JUNK_AWAL = re.compile(r"[a-z]{1,2}|[^\w\s]+")


def _buang_sitasi(teks: str) -> str:
    kepala = teks[:1500]
    m = SITASI_AKHIR.search(kepala)
    if m:
        return teks[m.end():]
    # cadangan: tidak ada "(dibimbing ...)", tapi jelas ada sitasi di awal
    kepala = teks[:1200]
    if re.search(r"skripsi|tesis", kepala, re.I):
        univ = list(re.finditer(r"universitas\s+\w+(?:\s+\w+)?", kepala, re.I))
        if univ:
            sisa = teks[univ[-1].end():]
            akhir = re.search(r"[.)]\s", sisa)
            if akhir:
                return sisa[akhir.end():]
    return teks


def ambil_isi_abstrak(teks: str) -> str:
    teks = re.sub(r"^\s*(?:abstrak|abstract)\b[\s:.\-]*", "", teks, flags=re.I)
    teks = _buang_sitasi(teks)

    m = KATA_KUNCI.search(teks)
    if m:
        teks = teks[:m.start()]

    # buang simbol sampah di tengah teks (biasanya dari bayangan tepi halaman)
    teks = re.sub(r"(?<=\s)[=|©—–~_•»«<>]+(?=\s)", "", teks)

    # buang token sampah di awal (mis. "ae a" sebelum kalimat pertama)
    token = teks.split()
    while token and JUNK_AWAL.fullmatch(token[0]):
        token.pop(0)
    return " ".join(token).strip()
