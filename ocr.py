import re

import pytesseract
from PIL import Image, ImageOps


def _siapkan(img: Image.Image) -> Image.Image:
    img = ImageOps.exif_transpose(img)      # betulkan rotasi foto HP
    img = ImageOps.grayscale(img)
    img = ImageOps.autocontrast(img)
    # Samakan ukuran: foto HP terlalu besar (lambat), foto kecil kurang akurat
    if img.width > 2200:
        r = 2200 / img.width
        img = img.resize((2200, int(img.height * r)))
    elif img.width < 1400:
        r = 1400 / img.width
        img = img.resize((1400, int(img.height * r)))
    return img


def _rapikan(teks: str) -> str:
    teks = re.sub(r"-\n(\w)", r"\1", teks)             # sambung kata terpotong
    teks = re.sub(r"(?<!\n)\n(?!\n)", " ", teks)       # gabung baris dalam paragraf
    teks = re.sub(r"[ \t]+", " ", teks)
    teks = re.sub(r"\n{3,}", "\n\n", teks)
    return teks.strip()


def baca_foto(file, psm: int = 6, rapikan: bool = True) -> str:
    """psm 6 = blok teks (abstrak); psm 4 = kolom dengan ukuran huruf beragam (sampul)."""
    img = _siapkan(Image.open(file))
    mentah = pytesseract.image_to_string(img, lang="ind+eng", config=f"--psm {psm}")
    return _rapikan(mentah) if rapikan else mentah


def foto_ke_teks(file) -> str:
    return baca_foto(file)
