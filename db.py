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


# ---------- Cari, lihat, edit, hapus ----------

def daftar_tahun():
    with get_engine().connect() as conn:
        rows = conn.execute(text("select distinct tahun from skripsi order by tahun desc")).all()
    return [r[0] for r in rows]


def daftar_prodi():
    with get_engine().connect() as conn:
        rows = conn.execute(text("select distinct nama_prodi from program_studi order by 1")).all()
    return [r[0] for r in rows]


def cari_skripsi(kata: str = "", tahun=None, prodi=None, batas: int = 500):
    kondisi, par = [], {"batas": batas}
    if kata.strip():
        kondisi.append(
            "(s.judul ilike :pola or coalesce(s.judul_en,'') ilike :pola "
            "or s.nama ilike :pola or s.nim ilike :pola "
            "or coalesce(s.abstrak,'') ilike :pola)"
        )
        par["pola"] = f"%{kata.strip()}%"
    if tahun:
        kondisi.append("s.tahun = any(:tahun)")
        par["tahun"] = list(tahun)
    if prodi:
        kondisi.append("p.nama_prodi = any(:prodi)")
        par["prodi"] = list(prodi)
    where = ("where " + " and ".join(kondisi)) if kondisi else ""
    q = text(f"""
        select s.id, s.nim, s.nama, s.judul, s.tahun, p.nama_prodi, p.jurusan
        from skripsi s join program_studi p on p.id = s.prodi_id
        {where}
        order by s.tahun desc, s.nama
        limit :batas
    """)
    with get_engine().connect() as conn:
        return [dict(r) for r in conn.execute(q, par).mappings().all()]


def get_skripsi(sid: int):
    q = text("""
        select s.id, s.judul, s.judul_en, s.nama, s.nim, s.tahun, s.abstrak, s.prodi_id,
               p.nama_prodi, p.jurusan, p.fakultas, p.universitas
        from skripsi s join program_studi p on p.id = s.prodi_id
        where s.id = :id
    """)
    with get_engine().connect() as conn:
        r = conn.execute(q, {"id": sid}).mappings().first()
    return dict(r) if r else None


def update_skripsi(sid: int, data: dict):
    q = text("""
        update skripsi
        set judul = :judul, judul_en = :judul_en, nama = :nama, nim = :nim,
            prodi_id = :prodi_id, tahun = :tahun, abstrak = :abstrak
        where id = :id
    """)
    with get_engine().begin() as conn:
        conn.execute(q, {**data, "id": sid})


def hapus_skripsi(sid: int):
    with get_engine().begin() as conn:
        conn.execute(text("delete from skripsi where id = :id"), {"id": sid})
