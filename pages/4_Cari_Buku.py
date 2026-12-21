import pandas as pd
import streamlit as st
from sqlalchemy.exc import IntegrityError

import db_buku as bk
from auth import form_admin, sudah_admin

st.set_page_config(page_title="Cari Buku", page_icon="📚")
st.title("📚 Cari Buku")

if "flash_buku" in st.session_state:
    jenis, teks = st.session_state.pop("flash_buku")
    getattr(st, jenis)(teks)

try:
    klas = bk.daftar_klasifikasi()
except Exception:
    st.error("Tabel buku belum ada. Jalankan schema_buku.sql di SQL Editor Supabase dulu.")
    st.stop()

# ---------- Pencarian & filter ----------
kata = st.text_input("Cari (kode, pengarang, judul, penerbit, keterangan)")
klas_pilih = st.multiselect(
    "Klasifikasi", klas, format_func=lambda k: f"{k['nama']} ({k['kode']})"
)

rows = bk.cari_buku(kata, [k["id"] for k in klas_pilih])
st.caption(f"{len(rows)} buku ditemukan" + (" (maksimal 500 ditampilkan)" if len(rows) >= 500 else ""))
if not rows:
    st.stop()

df = pd.DataFrame(rows).rename(columns={
    "kode": "Kode", "klasifikasi": "Klasifikasi", "pengarang": "Pengarang",
    "judul": "Judul", "penerbit": "Penerbit", "keterangan": "Keterangan",
})
df["Keterangan"] = df["Keterangan"].fillna("")
st.dataframe(df[["Kode", "Klasifikasi", "Pengarang", "Judul", "Penerbit", "Keterangan"]], hide_index=True)

# ---------- Detail ----------
st.subheader("Detail")
pilih = st.selectbox("Pilih buku", rows, format_func=lambda r: f"{r['kode']} — {r['judul']}")
d = bk.get_buku(pilih["id"])
if d is None:
    st.warning("Data tidak ditemukan (mungkin sudah dihapus).")
    st.stop()

st.markdown(f"**{d['judul']}**")
st.write(
    f"**Kode:** {d['kode']}  \n**Klasifikasi:** {d['klasifikasi']}  \n"
    f"**Pengarang:** {d['pengarang']}  \n**Penerbit:** {d['penerbit']}  \n"
    f"**Keterangan:** {d['keterangan'] or '-'}"
)

# ---------- Edit & hapus (khusus admin) ----------
st.subheader("Edit / Hapus")
form_admin()

if sudah_admin():
    bid = d["id"]
    ids = [k["id"] for k in klas]
    kl = st.selectbox(
        "Klasifikasi", klas,
        index=ids.index(d["klasifikasi_id"]) if d["klasifikasi_id"] in ids else 0,
        format_func=lambda k: f"{k['nama']} ({k['kode']})",
        key=f"eb_klas_{bid}",
    )
    if kl["id"] != d["klasifikasi_id"]:
        st.warning(f"Klasifikasi berubah, jadi kode buku akan diganti otomatis (sekarang {d['kode']}).")

    with st.form(f"form_edit_buku_{bid}"):
        pengarang = st.text_input("Pengarang", value=d["pengarang"])
        judul = st.text_area("Judul", value=d["judul"])
        penerbit = st.text_input("Penerbit", value=d["penerbit"])
        keterangan = st.text_area("Keterangan (opsional)", value=d["keterangan"] or "")
        simpan = st.form_submit_button("💾 Simpan perubahan")

    if simpan:
        if not (pengarang.strip() and judul.strip() and penerbit.strip()):
            st.error("Pengarang, judul, dan penerbit wajib diisi.")
        else:
            try:
                bk.update_buku(bid, {
                    "klasifikasi_id": kl["id"],
                    "pengarang": pengarang.strip(),
                    "judul": judul.strip(),
                    "penerbit": penerbit.strip(),
                    "keterangan": keterangan.strip() or None,
                })
                st.session_state["flash_buku"] = ("success", "Perubahan disimpan.")
                st.rerun()
            except IntegrityError:
                st.error("Gagal menyimpan karena bentrok nomor. Coba lagi.")

    st.divider()
    yakin = st.checkbox("Saya yakin ingin menghapus buku ini", key=f"hapus_buku_ok_{bid}")
    if st.button("🗑️ Hapus buku ini", disabled=not yakin, key=f"hapus_buku_{bid}"):
        bk.hapus_buku(bid)
        st.session_state["flash_buku"] = ("success", f"Buku {d['kode']} dihapus.")
        st.rerun()
