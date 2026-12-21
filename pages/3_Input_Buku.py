import streamlit as st

import db_buku as bk

st.set_page_config(page_title="Input Buku", page_icon="📖")

FIELD = ("b_pengarang", "b_judul", "b_penerbit", "b_keterangan")
for k in FIELD:
    st.session_state.setdefault(k, "")


def notif(jenis: str, teks: str):
    st.session_state["pesan_buku"] = (jenis, teks)
    st.toast(teks)


def simpan():
    s = st.session_state
    if not (s.b_pengarang.strip() and s.b_judul.strip() and s.b_penerbit.strip()):
        notif("error", "Pengarang, judul, dan penerbit wajib diisi.")
        return
    try:
        kode = bk.simpan_buku({
            "klasifikasi_id": s.b_klas["id"],
            "pengarang": s.b_pengarang.strip(),
            "judul": s.b_judul.strip(),
            "penerbit": s.b_penerbit.strip(),
            "keterangan": s.b_keterangan.strip() or None,
        })
    except Exception as e:
        notif("error", f"Gagal menyimpan ({type(e).__name__}).")
        return
    for k in FIELD:
        s[k] = ""
    notif("success", f"Buku tersimpan dengan kode {kode}.")


st.title("📖 Input Buku Perpustakaan")

if "pesan_buku" in st.session_state:
    jenis, teks = st.session_state.pop("pesan_buku")
    getattr(st, jenis)(teks)

try:
    klas = bk.daftar_klasifikasi()
except Exception:
    st.error("Tabel buku belum ada. Jalankan schema_buku.sql di SQL Editor Supabase dulu.")
    st.stop()
if not klas:
    st.warning("Data klasifikasi masih kosong. Jalankan schema_buku.sql di Supabase.")
    st.stop()

st.selectbox(
    "Klasifikasi", klas,
    format_func=lambda k: f"{k['nama']} ({k['kode']})",
    key="b_klas",
)
st.caption(f"Kode buku berikutnya: **{bk.kode_berikutnya(st.session_state.b_klas['id'])}**")

st.text_input("Pengarang", key="b_pengarang")
st.text_area("Judul", key="b_judul")
st.text_input("Penerbit", key="b_penerbit")
st.text_area("Keterangan (opsional)", key="b_keterangan")

st.button("💾 Simpan", type="primary", on_click=simpan)
