"""Ambil seluruh data (untuk tabel & unduhan) dan buat file Excel."""
import io

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from sqlalchemy import text

KOLOM_SKRIPSI = [
    "Judul", "Judul (Inggris)", "Nama", "NIM", "Program Studi",
    "Jurusan", "Fakultas", "Universitas", "Tahun", "Abstrak",
]
KOLOM_BUKU = ["Kode", "Klasifikasi", "Pengarang", "Judul", "Penerbit", "Keterangan"]

LEBAR_MAKS = {"Judul": 60, "Judul (Inggris)": 60, "Abstrak": 90, "Keterangan": 40}


def _ke_df(rows, kolom):
    df = pd.DataFrame(rows, columns=kolom)
    return df.fillna("")


def ambil_skripsi() -> pd.DataFrame:
    from db import get_engine
    q = text("""
        select s.judul, s.judul_en, s.nama, s.nim, p.nama_prodi, p.jurusan,
               p.fakultas, p.universitas, s.tahun, s.abstrak
        from skripsi s join program_studi p on p.id = s.prodi_id
        order by s.tahun desc, s.nama
    """)
    with get_engine().connect() as conn:
        rows = [tuple(r) for r in conn.execute(q).all()]
    return _ke_df(rows, KOLOM_SKRIPSI)


def ambil_buku() -> pd.DataFrame:
    from db import get_engine
    q = text("""
        select b.kode, k.nama, b.pengarang, b.judul, b.penerbit, b.keterangan
        from buku b join klasifikasi_buku k on k.id = b.klasifikasi_id
        order by k.id, b.nomor
    """)
    with get_engine().connect() as conn:
        rows = [tuple(r) for r in conn.execute(q).all()]
    return _ke_df(rows, KOLOM_BUKU)


def ke_excel(sheets: dict) -> bytes:
    """sheets: {nama_sheet: DataFrame}. Kembalikan isi file .xlsx."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        for nama, df in sheets.items():
            df.to_excel(w, sheet_name=nama, index=False)
            ws = w.sheets[nama]
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for i, kol in enumerate(df.columns, 1):
                huruf = get_column_letter(i)
                contoh = [len(str(v)) for v in df[kol].head(200)]
                panjang = max([len(str(kol))] + contoh)
                ws.column_dimensions[huruf].width = min(max(panjang + 2, 10), LEBAR_MAKS.get(kol, 35))
                for sel in ws[huruf]:
                    sel.alignment = Alignment(wrap_text=True, vertical="top")
            for sel in ws[1]:
                sel.font = Font(bold=True)
                sel.fill = PatternFill("solid", fgColor="D9E1F2")
    return buf.getvalue()


def ke_csv(df: pd.DataFrame) -> bytes:
    # utf-8-sig supaya huruf dan tanda baca terbaca benar saat dibuka di Excel
    return df.to_csv(index=False).encode("utf-8-sig")
