"""Menebak judul, judul Inggris, nama, dan NIM dari teks hasil OCR sampul skripsi."""
import re

KATA_EN = {
    "the", "of", "and", "in", "on", "for", "with", "by", "to", "at", "from",
    "using", "based", "its", "is", "are", "as", "between", "towards", "through",
    "effect", "effects", "analysis", "study", "case", "method", "approach",
    "application", "prediction", "classification", "comparison", "development",
    "implementation", "evaluation", "design", "performance", "optimization",
}
KATA_ID = {
    "dan", "di", "ke", "dari", "pada", "untuk", "dengan", "yang", "terhadap",
    "dalam", "oleh", "sebagai", "atau", "antara", "melalui", "menggunakan",
    "analisis", "penerapan", "metode", "pengaruh", "perbandingan", "pemodelan",
    "studi", "kasus", "berdasarkan", "tentang", "serta", "sistem", "peramalan",
    "pengelompokan", "kota", "kabupaten", "provinsi", "penentuan", "rancang",
}
KECIL = {
    "dan", "di", "ke", "dari", "pada", "untuk", "dengan", "yang", "terhadap",
    "dalam", "atau", "oleh", "serta", "of", "the", "and", "in", "on", "for",
    "with", "by", "to", "a", "an", "at", "from", "its", "as", "is", "are",
}

PENANDA_JUDUL_SELESAI = re.compile(
    r"^(skripsi|tesis|tugas akhir|proposal|diajukan|disusun|dibuat|untuk memenuhi|"
    r"sebagai salah|oleh)\b", re.I)
PENANDA_AKHIR = re.compile(r"^(program studi|jurusan|fakultas|universitas|nim)\b", re.I)


def _jumlah_huruf(s: str) -> int:
    return sum(c.isalpha() for c in s)


def _skor(baris: str):
    kata = re.findall(r"[a-zA-Z]+", baris.lower())
    return sum(k in KATA_EN for k in kata), sum(k in KATA_ID for k in kata)


def _judul_case(t: str) -> str:
    huruf = [c for c in t if c.isalpha()]
    if not huruf or sum(c.isupper() for c in huruf) / len(huruf) < 0.7:
        return t
    hasil = []
    for i, k in enumerate(t.lower().split()):
        if i > 0 and k in KECIL:
            hasil.append(k)
        else:
            hasil.append(re.sub(r"(^|[-/(])([a-z])",
                                lambda m: m.group(1) + m.group(2).upper(), k))
    return " ".join(hasil)


def _nama_case(t: str) -> str:
    huruf = [c for c in t if c.isalpha()]
    if huruf and sum(c.isupper() for c in huruf) / len(huruf) >= 0.7:
        return t.title()
    return t


def _cari_nim(baris):
    """Kembalikan (nim, indeks_baris) atau ("", None)."""
    for i, b in enumerate(baris):
        m = re.search(r"\bnim\b\W*([0-9OolI][0-9OolI\s]{6,16})", b, re.I)
        if m:
            digit = re.sub(r"\s", "", m.group(1)).translate(
                str.maketrans("OolI", "0011"))
            if digit.isdigit() and 8 <= len(digit) <= 12:
                return digit, i
    for i, b in enumerate(baris):
        m = re.search(r"(?<!\d)(\d{8,12})(?!\d)", b)
        if m:
            return m.group(1), i
    return "", None


def _cari_nama(baris, idx_nim):
    stop = re.compile(r"program|studi|fakultas|universitas|jurusan|nim|\d{6,}", re.I)
    # "Oleh: NAMA" satu baris
    for i, b in enumerate(baris):
        m = re.match(r"^(disusun\s+)?oleh\s*[:.]\s*(.+)$", b, re.I)
        if m and _jumlah_huruf(m.group(2)) >= 3:
            return m.group(2), i
    # "Oleh:" lalu nama di baris berikutnya
    for i, b in enumerate(baris):
        if re.match(r"^(disusun\s+)?oleh\s*:?\s*$", b, re.I):
            kandidat = []
            for j in range(i + 1, len(baris)):
                if stop.search(baris[j]):
                    break
                kandidat.append(baris[j])
                if len(kandidat) == 2:
                    break
            if kandidat:
                return " ".join(kandidat), i
    # "Nama : XXX"
    for i, b in enumerate(baris):
        m = re.match(r"^nama\s*[:.]\s*(.+)$", b, re.I)
        if m:
            return m.group(1), i
    # baris tepat di atas NIM
    if idx_nim is not None and idx_nim > 0:
        b = baris[idx_nim - 1]
        if not stop.search(b) and not PENANDA_JUDUL_SELESAI.match(b):
            return b, idx_nim - 1
    return "", None


def _pisah_judul(baris_judul):
    """Pisahkan blok Indonesia dan Inggris. Kembalikan (judul_id, judul_en)."""
    if not baris_judul:
        return "", ""
    label = []
    for b in baris_judul:
        en, idn = _skor(b)
        label.append("en" if (en > idn and en >= 1) else "id" if idn > en else "?")
    # baris netral ikut baris sebelumnya (atau sesudahnya jika di awal)
    for i, l in enumerate(label):
        if l == "?":
            prev = next((label[j] for j in range(i - 1, -1, -1) if label[j] != "?"), None)
            nxt = next((label[j] for j in range(i + 1, len(label)) if label[j] != "?"), None)
            label[i] = prev or nxt or "id"
    total_en = sum(_skor(b)[0] for b, l in zip(baris_judul, label) if l == "en")
    if "en" in label and "id" in label and total_en >= 2:
        j_id = " ".join(b for b, l in zip(baris_judul, label) if l == "id")
        j_en = " ".join(b for b, l in zip(baris_judul, label) if l == "en")
        return j_id, j_en
    return " ".join(baris_judul), ""


KATA_INSTITUSI = {
    "universitas", "negeri", "makassar", "unm", "fakultas", "jurusan", "program",
    "studi", "kementerian", "pendidikan", "kebudayaan", "riset", "teknologi",
}


def _bukan_judul(b: str) -> bool:
    """Baris sampah dari logo / teks institusi (dipakai untuk membuang baris awal judul)."""
    kata = re.findall(r"[A-Za-z]{2,}", b)
    if len(kata) < 2:
        return True
    return sum(k.lower() in KATA_INSTITUSI for k in kata) / len(kata) >= 0.7


def parse_sampul(teks: str) -> dict:
    baris = [b.strip(" \t|_»«>") for b in teks.splitlines()]
    baris = [b for b in baris if sum(c.isalnum() for c in b) >= 3]
    while baris and re.fullmatch(r"(skripsi|tesis|tugas akhir)\W*", baris[0], re.I):
        baris.pop(0)

    nim, idx_nim = _cari_nim(baris)
    nama, idx_nama = _cari_nama(baris, idx_nim)

    # tahun: baris yang hanya berisi angka tahun (biasanya paling bawah)
    tahun = None
    for b in reversed(baris):
        if re.fullmatch(r"(19|20)\d{2}", b.strip()):
            tahun = int(b.strip())
            break

    batas = len(baris)
    for i, b in enumerate(baris):
        if PENANDA_JUDUL_SELESAI.match(b) or PENANDA_AKHIR.match(b):
            batas = i
            break
    for idx in (idx_nama, idx_nim):
        if idx is not None:
            batas = min(batas, idx)

    baris_judul = baris[:batas]
    while baris_judul and _bukan_judul(baris_judul[0]):
        baris_judul.pop(0)
    baris_judul = baris_judul[:8]

    j_id, j_en = _pisah_judul(baris_judul)
    rapi = lambda s: re.sub(r"\s+", " ", s).strip(" ,.:;-")
    return {
        "judul": _judul_case(rapi(j_id)),
        "judul_en": _judul_case(rapi(j_en)),
        "nama": _nama_case(rapi(nama)),
        "nim": nim,
        "tahun": tahun,
    }
