from datetime import date

import streamlit as st
from sqlalchemy.exc import IntegrityError

from db import get_prodi_by_tahun, simpan_skripsi

st.set_page_config(page_title="Input Skripsi", page_icon="📝")
st.title("📝 Input Skripsi")

# Tahun & prodi di luar form, supaya pilihan prodi ikut berubah saat tahun diganti
tahun = st.selectbox(
    "Tahun",
    list(range(date.today().year, 1989, -1)),
)

prodi_list = get_prodi_by_tahun(tahun)
if not prodi_list:
    st.warning(f"Belum ada data program studi yang berlaku di tahun {tahun}.")
    st.stop()

prodi = st.selectbox(
    "Program Studi",
    prodi_list,
    format_func=lambda p: p["nama_prodi"],
)

st.caption(
    f"Jurusan: {prodi['jurusan'] or '-'}  |  "
    f"Fakultas: {prodi['fakultas'] or '-'}  |  "
    f"Universitas: {prodi['universitas']}"
)

with st.form("form_skripsi", clear_on_submit=True):
    judul = st.text_area("Judul (Bahasa Indonesia)")
    judul_en = st.text_area("Judul (Bahasa Inggris)")
    nama = st.text_input("Nama")
    nim = st.text_input("NIM")
    abstrak = st.text_area("Abstrak", height=250)
    kirim = st.form_submit_button("Simpan")

if kirim:
    if not (judul.strip() and nama.strip() and nim.strip()):
        st.error("Judul, nama, dan NIM wajib diisi.")
    else:
        try:
            simpan_skripsi({
                "judul": judul.strip(),
                "judul_en": judul_en.strip() or None,
                "nama": nama.strip(),
                "nim": nim.strip(),
                "prodi_id": prodi["id"],
                "tahun": tahun,
                "abstrak": abstrak.strip() or None,
            })
            st.success("Data berhasil disimpan.")
        except IntegrityError:
            st.error("NIM sudah terdaftar.")
