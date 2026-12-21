import re
from datetime import date

import streamlit as st

import ekspor

st.set_page_config(page_title="Data & Unduh", page_icon="📊")
st.title("📊 Data & Unduh")

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
tgl = date.today().strftime("%Y%m%d")


@st.cache_data(ttl=60)
def df_skripsi():
    return ekspor.ambil_skripsi()


@st.cache_data(ttl=60)
def df_buku():
    return ekspor.ambil_buku()


@st.cache_data(ttl=60)
def buat_xlsx(nama_sheet, df):
    return ekspor.ke_excel({nama_sheet: df})


@st.cache_data(ttl=60)
def xlsx_semua():
    return ekspor.ke_excel({"Skripsi": df_skripsi(), "Buku": df_buku()})


def akhiran(pilihan: dict) -> str:
    """Bagian nama file dari filter yang dipakai, mis. _2025-2026_Statistika."""
    bagian = []
    for nilai in pilihan.values():
        if not nilai:
            continue
        if len(nilai) > 3:
            bagian.append(f"{len(nilai)}pilihan")
        else:
            bagian.append("-".join(re.sub(r"[^A-Za-z0-9.]+", "-", str(v))[:20] for v in sorted(nilai)))
    return "".join(f"_{b}" for b in bagian)


def panel(df, nama, kolom_semua, kolom_filter, prefix):
    """Tabel + filter + pilih kolom + tombol unduh untuk satu dataset."""
    pilihan = {}
    for kol in kolom_filter:
        opsi = sorted(df[kol].dropna().unique().tolist(), reverse=(kol == "Tahun"))
        pilihan[kol] = st.multiselect(
            f"{kol} (kosongkan = semua)", opsi, key=f"{prefix}_f_{kol}"
        )
    kolom_pilih = st.multiselect(
        "Kolom yang disertakan", kolom_semua, default=kolom_semua, key=f"{prefix}_kolom"
    )

    hasil = df
    for kol, nilai in pilihan.items():
        if nilai:
            hasil = hasil[hasil[kol].isin(nilai)]
    kolom = [c for c in kolom_semua if c in kolom_pilih]

    st.write(f"**{len(hasil)}** dari {len(df)} {nama.lower()} dipilih")
    if not kolom:
        st.warning("Pilih minimal satu kolom.")
        return
    if hasil.empty:
        st.info("Tidak ada data yang cocok dengan filter.")
        return

    tampil = hasil[kolom]
    st.dataframe(tampil, hide_index=True)

    nama_file = f"{nama.lower()}{akhiran(pilihan)}_{tgl}"
    c1, c2 = st.columns(2)
    c1.download_button(
        "⬇️ Excel", data=buat_xlsx(nama, tampil),
        file_name=f"{nama_file}.xlsx", mime=XLSX, key=f"{prefix}_dl_x",
    )
    c2.download_button(
        "⬇️ CSV", data=ekspor.ke_csv(tampil),
        file_name=f"{nama_file}.csv", mime="text/csv", key=f"{prefix}_dl_c",
    )


st.caption("Data disegarkan otomatis tiap 1 menit. Setelah menambah atau mengubah data, tekan tombol di bawah.")
st.button("🔄 Muat ulang data", on_click=st.cache_data.clear)

try:
    skripsi = df_skripsi()
except Exception:
    skripsi = None
try:
    buku = df_buku()
except Exception:
    buku = None

if skripsi is not None and buku is not None:
    st.download_button(
        "⬇️ Unduh semua (Excel, 2 sheet: Skripsi dan Buku)",
        data=xlsx_semua(),
        file_name=f"database_lengkap_{tgl}.xlsx",
        mime=XLSX,
    )

tab_s, tab_b = st.tabs(["🎓 Skripsi", "📖 Buku"])

with tab_s:
    if skripsi is None:
        st.error("Data skripsi tidak bisa dimuat.")
    else:
        panel(skripsi, "Skripsi", ekspor.KOLOM_SKRIPSI, ["Tahun", "Program Studi"], "s")

with tab_b:
    if buku is None:
        st.warning("Data buku belum tersedia. Pastikan schema_buku.sql sudah dijalankan di Supabase.")
    else:
        panel(buku, "Buku", ekspor.KOLOM_BUKU, ["Klasifikasi"], "b")
