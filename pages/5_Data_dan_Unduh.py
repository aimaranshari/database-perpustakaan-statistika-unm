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
def xlsx_skripsi():
    return ekspor.ke_excel({"Skripsi": df_skripsi()})


@st.cache_data(ttl=60)
def xlsx_buku():
    return ekspor.ke_excel({"Buku": df_buku()})


@st.cache_data(ttl=60)
def xlsx_semua():
    return ekspor.ke_excel({"Skripsi": df_skripsi(), "Buku": df_buku()})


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
        st.write(f"**{len(skripsi)}** skripsi")
        st.dataframe(skripsi, hide_index=True)
        c1, c2 = st.columns(2)
        c1.download_button("⬇️ Excel", data=xlsx_skripsi(),
                           file_name=f"skripsi_{tgl}.xlsx", mime=XLSX, key="dl_s_x")
        c2.download_button("⬇️ CSV", data=ekspor.ke_csv(skripsi),
                           file_name=f"skripsi_{tgl}.csv", mime="text/csv", key="dl_s_c")

with tab_b:
    if buku is None:
        st.warning("Data buku belum tersedia. Pastikan schema_buku.sql sudah dijalankan di Supabase.")
    else:
        st.write(f"**{len(buku)}** buku")
        st.dataframe(buku, hide_index=True)
        c1, c2 = st.columns(2)
        c1.download_button("⬇️ Excel", data=xlsx_buku(),
                           file_name=f"buku_{tgl}.xlsx", mime=XLSX, key="dl_b_x")
        c2.download_button("⬇️ CSV", data=ekspor.ke_csv(buku),
                           file_name=f"buku_{tgl}.csv", mime="text/csv", key="dl_b_c")
