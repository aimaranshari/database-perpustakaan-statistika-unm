from datetime import date

import streamlit as st
from sqlalchemy.exc import IntegrityError

from abstrak import ambil_isi_abstrak
from db import get_prodi_by_tahun, simpan_skripsi
from ocr import baca_foto, foto_ke_teks
from sampul import parse_sampul
from terjemah import id_ke_en

st.set_page_config(page_title="Input Skripsi", page_icon="📝")

FIELD = ("judul", "judul_en", "nama", "nim", "abstrak")
for k in FIELD:
    st.session_state.setdefault(k, "")
st.session_state.setdefault("uploader_ver", 0)
st.session_state.setdefault("sampul_raw", "")
st.session_state.setdefault("abstrak_raw", "")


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


def baca_sampul():
    s = st.session_state
    f = s.get(f"sampul_{s.uploader_ver}")
    if not f:
        notif("warning", "Upload foto sampul dulu.")
        return
    try:
        mentah = baca_foto(f, psm=4, rapikan=False)
        h = parse_sampul(mentah)
    except Exception as e:
        notif("error", f"Gagal membaca sampul ({type(e).__name__}).")
        return
    s.sampul_raw = mentah

    for k in ("judul", "nama", "nim"):
        if h[k]:
            s[k] = h[k]

    catatan = ""
    if h["tahun"] and 1990 <= h["tahun"] <= date.today().year:
        s.tahun = h["tahun"]
        catatan += f" Tahun {h['tahun']} diambil dari sampul."
    if h["judul"]:
        if h["judul_en"]:
            s.judul_en = h["judul_en"]
        else:
            try:
                s.judul_en = id_ke_en(h["judul"])
                catatan += " Judul Inggris tidak ada di sampul, jadi diterjemahkan otomatis."
            except Exception:
                catatan += " Judul Inggris gagal diterjemahkan, isi manual."

    kosong = [n for n, k in (("judul", "judul"), ("nama", "nama"), ("NIM", "nim")) if not h[k]]
    if kosong:
        notif("warning", "Belum terbaca: " + ", ".join(kosong) + ". Isi manual." + catatan)
    else:
        notif("success", "Sampul terbaca. Periksa semua kolom sebelum disimpan." + catatan)


def jalankan_ocr():
    s = st.session_state
    files = s.get(f"foto_{s.uploader_ver}")
    if not files:
        notif("warning", "Upload foto abstrak dulu.")
        return
    try:
        hasil = [foto_ke_teks(f) for f in files]
        gabung = "\n\n".join(h for h in hasil if h)
        s.abstrak_raw = gabung
        if s.get("isi_saja", True):
            gabung = ambil_isi_abstrak(gabung)
        s.abstrak = gabung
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
    s.sampul_raw = ""
    s.abstrak_raw = ""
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

st.subheader("Sampul (opsional)")
st.file_uploader(
    "Foto sampul skripsi",
    type=["jpg", "jpeg", "png"],
    key=f"sampul_{st.session_state.uploader_ver}",
)
st.button("📷 Baca sampul", on_click=baca_sampul)
if st.session_state.sampul_raw:
    with st.expander("Lihat teks mentah hasil baca sampul"):
        st.text(st.session_state.sampul_raw)

st.subheader("Data skripsi")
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
st.checkbox(
    "Ambil isi abstrak saja (buang sitasi di atas dan Kata Kunci)",
    value=True,
    key="isi_saja",
)
st.button("🔍 Baca teks dari foto", on_click=jalankan_ocr)
if st.session_state.abstrak_raw:
    with st.expander("Lihat teks mentah hasil baca abstrak"):
        st.text(st.session_state.abstrak_raw)
st.text_area("Teks abstrak (bisa diedit)", key="abstrak", height=300)

st.button("💾 Simpan", type="primary", on_click=simpan)
