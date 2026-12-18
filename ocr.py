import re

import numpy as np
import pytesseract
from PIL import Image, ImageFilter, ImageOps


def _siapkan(img: Image.Image) -> Image.Image:
    img = ImageOps.exif_transpose(img)      # betulkan rotasi foto HP
    img = ImageOps.grayscale(img)
    # Samakan ukuran: foto HP terlalu besar (lambat), foto kecil kurang akurat
    if img.width > 2200:
        img = img.resize((2200, int(img.height * 2200 / img.width)))
    elif img.width < 1400:
        img = img.resize((1400, int(img.height * 1400 / img.width)))
    # Ratakan pencahayaan: bagi dengan latar yang diburamkan, supaya bayangan
    # di tepi halaman tidak terbaca sebagai huruf
    arr = np.asarray(img, dtype=np.float32)
    latar = np.asarray(
        img.filter(ImageFilter.GaussianBlur(radius=max(img.size) // 30)),
        dtype=np.float32,
    )
    rata = np.clip(arr / np.maximum(latar, 1.0) * 235.0, 0, 255).astype(np.uint8)
    return ImageOps.autocontrast(Image.fromarray(rata), cutoff=1)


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
