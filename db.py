import streamlit as st
from sqlalchemy import create_engine, text


@st.cache_resource
def get_engine():
    return create_engine(st.secrets["db"]["url"], pool_pre_ping=True)


def get_prodi_by_tahun(tahun: int):
    """Struktur prodi/jurusan yang berlaku pada tahun tertentu."""
    q = text("""
        select id, nama_prodi, jurusan, fakultas, universitas
        from program_studi
        where tahun_mulai <= :t
          and (tahun_selesai is null or tahun_selesai >= :t)
        order by nama_prodi
    """)
    with get_engine().connect() as conn:
        return conn.execute(q, {"t": tahun}).mappings().all()


def simpan_skripsi(data: dict):
    q = text("""
        insert into skripsi (judul, judul_en, nama, nim, prodi_id, tahun, abstrak)
        values (:judul, :judul_en, :nama, :nim, :prodi_id, :tahun, :abstrak)
    """)
    with get_engine().begin() as conn:
        conn.execute(q, data)
