from datetime import date

import streamlit as st
from sqlalchemy.exc import IntegrityError

from db import get_prodi_by_tahun, simpan_skripsi
from ocr import foto_ke_teks
from terjemah import id_ke_en

st.set_page_config(page_title="Input Skripsi", page_icon="📝")

FIELD = ("judul", "judul_en", "nama", "nim", "abstrak")
for k in FIELD:
    st.session_state.setdefault(k, "")
st.session_state.setdefault("uploader_ver", 0)


def notif(jenis: str, teks: str):
    st.session_state["pesan"] = (jenis, teks)
    st.toast(teks)


def terjemahkan():
    s = st.session_state
    if not s.judul.strip():
        notif("warning", "Isi judul Bahasa Indonesia dulu.")
        return
    try:
        s.judul_en = id_ke_en(s.judul.strip())
        notif("success", "Terjemahan terisi. Periksa dan edit bila perlu.")
    except Exception as e:
        notif("error", f"Terjemahan gagal ({type(e).__name__}). Coba lagi atau isi manual.")


def jalankan_ocr():
    s = st.session_state
    files = s.get(f"foto_{s.uploader_ver}")
    if not files:
        notif("warning", "Upload foto abstrak dulu.")
        return
    try:
        hasil = [foto_ke_teks(f) for f in files]
        s.abstrak = "\n\n".join(h for h in hasil if h)
        notif("success", "Teks terbaca. Periksa dan koreksi sebelum disimpan.")
    except Exception as e:
        notif("error", f"OCR gagal ({type(e).__name__}).")


def simpan():
    s = st.session_state
    if not (s.judul.strip() and s.nama.strip() and s.nim.strip()):
        notif("error", "Judul, nama, dan NIM wajib diisi.")
        return
    try:
        simpan_skripsi({
            "judul": s.judul.strip(),
            "judul_en": s.judul_en.strip() or None,
            "nama": s.nama.strip(),
            "nim": s.nim.strip(),
            "prodi_id": s.prodi["id"],
            "tahun": s.tahun,
            "abstrak": s.abstrak.strip() or None,
        })
    except IntegrityError:
        notif("error", "NIM sudah terdaftar.")
        return
    except Exception as e:
        notif("error", f"Gagal menyimpan ({type(e).__name__}).")
        return
    for k in FIELD:
        s[k] = ""
    s.uploader_ver += 1  # kosongkan kolom upload foto
    notif("success", "Data berhasil disimpan.")


st.title("📝 Input Skripsi")

if "pesan" in st.session_state:
    jenis, teks = st.session_state.pop("pesan")
    getattr(st, jenis)(teks)

tahun = st.selectbox("Tahun", list(range(date.today().year, 1989, -1)), key="tahun")

prodi_list = get_prodi_by_tahun(tahun)
if not prodi_list:
    st.warning(f"Belum ada data program studi yang berlaku di tahun {tahun}.")
    st.stop()

prodi = st.selectbox(
    "Program Studi", prodi_list, format_func=lambda p: p["nama_prodi"], key="prodi"
)
st.caption(
    f"Jurusan: {prodi['jurusan'] or '-'}  |  "
    f"Fakultas: {prodi['fakultas'] or '-'}  |  "
    f"Universitas: {prodi['universitas']}"
)

st.text_area("Judul (Bahasa Indonesia)", key="judul")
st.text_area("Judul (Bahasa Inggris)", key="judul_en")
st.button("🌐 Terjemahkan judul ke Inggris", on_click=terjemahkan)

st.text_input("Nama", key="nama")
st.text_input("NIM", key="nim")

st.subheader("Abstrak")
st.file_uploader(
    "Foto abstrak (boleh lebih dari satu halaman)",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True,
    key=f"foto_{st.session_state.uploader_ver}",
)
st.button("🔍 Baca teks dari foto", on_click=jalankan_ocr)
st.text_area("Teks abstrak (bisa diedit)", key="abstrak", height=300)

st.button("💾 Simpan", type="primary", on_click=simpan)
