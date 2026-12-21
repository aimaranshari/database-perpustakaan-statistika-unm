from datetime import date

import pandas as pd
import streamlit as st
from sqlalchemy.exc import IntegrityError

import db
from auth import form_admin, sudah_admin

st.set_page_config(page_title="Cari Data", page_icon="🔎")
st.title("🔎 Cari Data")

if "flash" in st.session_state:
    jenis, teks = st.session_state.pop("flash")
    getattr(st, jenis)(teks)

# ---------- Pencarian & filter ----------
kata = st.text_input("Cari (judul, nama, NIM, atau isi abstrak)")
tahun_pilih = st.multiselect("Tahun", db.daftar_tahun())
prodi_pilih = st.multiselect("Program Studi", db.daftar_prodi())

rows = db.cari_skripsi(kata, tahun_pilih, prodi_pilih)
st.caption(f"{len(rows)} data ditemukan" + (" (maksimal 500 ditampilkan)" if len(rows) >= 500 else ""))

if not rows:
    st.stop()

df = pd.DataFrame(rows).rename(columns={
    "nim": "NIM", "nama": "Nama", "judul": "Judul", "tahun": "Tahun",
    "nama_prodi": "Program Studi", "jurusan": "Jurusan",
})
df["Jurusan"] = df["Jurusan"].fillna("-")
st.dataframe(df[["Tahun", "NIM", "Nama", "Judul", "Program Studi", "Jurusan"]], hide_index=True)

# ---------- Detail ----------
st.subheader("Detail")
pilih = st.selectbox(
    "Pilih data",
    rows,
    format_func=lambda r: f"{r['nim']} — {r['nama']}",
)
d = db.get_skripsi(pilih["id"])
if d is None:
    st.warning("Data tidak ditemukan (mungkin sudah dihapus).")
    st.stop()

st.markdown(f"**{d['judul']}**")
if d["judul_en"]:
    st.markdown(f"*{d['judul_en']}*")
st.write(f"**Nama:** {d['nama']}  \n**NIM:** {d['nim']}  \n**Tahun:** {d['tahun']}")
st.write(
    f"**Program Studi:** {d['nama_prodi']}  \n"
    f"**Jurusan:** {d['jurusan'] or '-'}  \n"
    f"**Fakultas:** {d['fakultas'] or '-'}  \n"
    f"**Universitas:** {d['universitas']}"
)
with st.expander("Abstrak"):
    st.write(d["abstrak"] or "(kosong)")

# ---------- Edit & hapus (khusus admin) ----------
st.subheader("Edit / Hapus")
form_admin()

if sudah_admin():
    sid = d["id"]
    tahun_opsi = list(range(date.today().year, 1989, -1))

    tahun = st.selectbox(
        "Tahun", tahun_opsi,
        index=tahun_opsi.index(d["tahun"]) if d["tahun"] in tahun_opsi else 0,
        key=f"e_tahun_{sid}",
    )
    prodi_list = db.get_prodi_by_tahun(tahun)
    if not prodi_list:
        st.warning(f"Belum ada program studi yang berlaku di tahun {tahun}.")
        st.stop()
    ids = [p["id"] for p in prodi_list]
    prodi = st.selectbox(
        "Program Studi", prodi_list,
        index=ids.index(d["prodi_id"]) if d["prodi_id"] in ids else 0,
        format_func=lambda p: p["nama_prodi"],
        key=f"e_prodi_{sid}",
    )
    st.caption(
        f"Jurusan: {prodi['jurusan'] or '-'}  |  Fakultas: {prodi['fakultas'] or '-'}  |  "
        f"Universitas: {prodi['universitas']}"
    )

    with st.form(f"form_edit_{sid}"):
        judul = st.text_area("Judul (Bahasa Indonesia)", value=d["judul"])
        judul_en = st.text_area("Judul (Bahasa Inggris)", value=d["judul_en"] or "")
        nama = st.text_input("Nama", value=d["nama"])
        nim = st.text_input("NIM", value=d["nim"])
        abstrak = st.text_area("Abstrak", value=d["abstrak"] or "", height=300)
        simpan = st.form_submit_button("💾 Simpan perubahan")

    if simpan:
        if not (judul.strip() and nama.strip() and nim.strip()):
            st.error("Judul, nama, dan NIM wajib diisi.")
        else:
            try:
                db.update_skripsi(sid, {
                    "judul": judul.strip(),
                    "judul_en": judul_en.strip() or None,
                    "nama": nama.strip(),
                    "nim": nim.strip(),
                    "prodi_id": prodi["id"],
                    "tahun": tahun,
                    "abstrak": abstrak.strip() or None,
                })
                st.session_state["flash"] = ("success", "Perubahan disimpan.")
                st.rerun()
            except IntegrityError:
                st.error("NIM itu sudah dipakai data lain.")

    st.divider()
    yakin = st.checkbox("Saya yakin ingin menghapus data ini", key=f"hapus_ok_{sid}")
    if st.button("🗑️ Hapus data ini", disabled=not yakin, key=f"hapus_{sid}"):
        db.hapus_skripsi(sid)
        st.session_state["flash"] = ("success", f"Data {d['nim']} dihapus.")
        st.rerun()
