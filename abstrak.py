"""Mengambil isi abstrak saja dari hasil OCR halaman abstrak skripsi.

Dibuang: judul "ABSTRAK", paragraf sitasi di atas (Nama, tahun, judul, skripsi,
prodi, universitas, pembimbing), dan bagian "Kata Kunci" ke bawah.
"""
import re

SITASI_AKHIR = re.compile(
    r"\(\s*(?:dibimbing|di\s*bimbing|dibimbin\w*|pembimbing)\b[^)]*\)\.?", re.I)
KATA_KUNCI = re.compile(r"\b(?:kata\s*[-]?\s*kunci|key\s*words?|keywords?)\b\s*[:;.]?", re.I)
PENANDA_SITASI = re.compile(
    r"skripsi|tesis|disertasi|program\s*studi|fakult\w*|universitas|"
    r"dibimbing|pembimbing|tahun\s+(?:19|20)\d{2}\)", re.I)
JUNK_AWAL = re.compile(r"[a-z]{1,2}|[^\w\s]+")

AWAL_KALIMAT = re.compile(r"[A-Z][a-z]{2,}(?:[-/][A-Za-z]+)?")
KATA_NORMAL = re.compile(r"\(?[A-Za-z][A-Za-z\-/]*[,.;:)]*")


def _junk(tok: str) -> bool:
    return len(tok) <= 2 or bool(re.search(r"[^\w.,;:()\-/]", tok))


def _awal_isi(sisa: str):
    """Cari posisi token pertama yang tampak seperti awal kalimat isi abstrak."""
    token = sisa.split()
    for i, tok in enumerate(token):
        if not AWAL_KALIMAT.fullmatch(tok):
            continue
        if i == 0:
            continue  # token pertama masih lanjutan penanda (mis. nama universitas)
        if not (re.search(r"[.)!?]$", token[i - 1]) or _junk(token[i - 1])):
            continue
        berikut = token[i + 1:i + 5]
        normal = sum(bool(KATA_NORMAL.fullmatch(t)) and len(t) >= 2 for t in berikut)
        if len(berikut) >= 2 and normal >= max(2, len(berikut) - 1):
            return " ".join(token[i:])
    return None


def _buang_sitasi(teks: str) -> str:
    # 1) paling pasti: sitasi berakhir dengan "(dibimbing oleh ...)"
    m = SITASI_AKHIR.search(teks[:1500])
    if m:
        return teks[m.end():]

    # 2) bagian pembimbing rusak/hilang: cari penanda sitasi terakhir di awal teks,
    #    lalu lompat ke awal kalimat bersih berikutnya
    kepala = teks[:800]
    if re.search(r"skripsi|tesis|disertasi", kepala, re.I):
        penanda = list(PENANDA_SITASI.finditer(kepala))
        if penanda:
            hasil = _awal_isi(teks[penanda[-1].end():])
            if hasil:
                return hasil
    return teks


def ambil_isi_abstrak(teks: str) -> str:
    teks = re.sub(r"^\s*(?:abstrak|abstract)\b[\s:.\-]*", "", teks, flags=re.I)

    m = KATA_KUNCI.search(teks)
    if m:
        teks = teks[:m.start()]

    teks = _buang_sitasi(teks)

    # buang simbol sampah di tengah teks (biasanya dari bayangan tepi halaman)
    teks = re.sub(r"(?<=\s)[=|©—–~_•»«<>]+(?=\s)", "", teks)

    # buang token sampah di awal (mis. "ae a" sebelum kalimat pertama)
    token = teks.split()
    while token and JUNK_AWAL.fullmatch(token[0]):
        token.pop(0)
    return " ".join(token).strip()
