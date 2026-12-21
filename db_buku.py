from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from db import get_engine


def daftar_klasifikasi():
    with get_engine().connect() as conn:
        rows = conn.execute(text("select id, nama, kode from klasifikasi_buku order by id")).mappings().all()
    return [dict(r) for r in rows]


def _nomor_berikutnya(conn, kid: int):
    kode = conn.execute(text("select kode from klasifikasi_buku where id = :k"), {"k": kid}).scalar()
    n = conn.execute(
        text("select coalesce(max(nomor), 0) + 1 from buku where klasifikasi_id = :k"), {"k": kid}
    ).scalar()
    return kode, n


def kode_berikutnya(kid: int) -> str:
    with get_engine().connect() as conn:
        kode, n = _nomor_berikutnya(conn, kid)
    return f"{kode}-{n:03d}"


def simpan_buku(data: dict) -> str:
    """Simpan buku baru; kode dibuat otomatis. Kembalikan kode yang dipakai."""
    for percobaan in range(3):
        try:
            with get_engine().begin() as conn:
                kode_k, n = _nomor_berikutnya(conn, data["klasifikasi_id"])
                kode = f"{kode_k}-{n:03d}"
                conn.execute(text("""
                    insert into buku (kode, klasifikasi_id, nomor, pengarang, judul, penerbit, keterangan)
                    values (:kode, :klasifikasi_id, :nomor, :pengarang, :judul, :penerbit, :keterangan)
                """), {**data, "kode": kode, "nomor": n})
            return kode
        except IntegrityError:
            if percobaan == 2:  # tabrakan nomor berulang (dua orang menyimpan bersamaan)
                raise
    return ""


def cari_buku(kata: str = "", klasifikasi=None, batas: int = 500):
    kondisi, par = [], {"batas": batas}
    if kata.strip():
        kondisi.append(
            "(b.kode ilike :pola or b.pengarang ilike :pola or b.judul ilike :pola "
            "or b.penerbit ilike :pola or coalesce(b.keterangan,'') ilike :pola)"
        )
        par["pola"] = f"%{kata.strip()}%"
    if klasifikasi:
        kondisi.append("b.klasifikasi_id = any(:kl)")
        par["kl"] = list(klasifikasi)
    where = ("where " + " and ".join(kondisi)) if kondisi else ""
    q = text(f"""
        select b.id, b.kode, k.nama as klasifikasi, b.pengarang, b.judul,
               b.penerbit, b.keterangan
        from buku b join klasifikasi_buku k on k.id = b.klasifikasi_id
        {where}
        order by k.id, b.nomor
        limit :batas
    """)
    with get_engine().connect() as conn:
        return [dict(r) for r in conn.execute(q, par).mappings().all()]


def get_buku(bid: int):
    q = text("""
        select b.id, b.kode, b.klasifikasi_id, k.nama as klasifikasi, b.pengarang,
               b.judul, b.penerbit, b.keterangan
        from buku b join klasifikasi_buku k on k.id = b.klasifikasi_id
        where b.id = :id
    """)
    with get_engine().connect() as conn:
        r = conn.execute(q, {"id": bid}).mappings().first()
    return dict(r) if r else None


def update_buku(bid: int, data: dict):
    """Ubah buku. Jika klasifikasi berganti, kode baru dibuat otomatis."""
    for percobaan in range(3):
        try:
            with get_engine().begin() as conn:
                lama = conn.execute(
                    text("select klasifikasi_id from buku where id = :id"), {"id": bid}
                ).scalar()
                isi = {k: data[k] for k in ("pengarang", "judul", "penerbit", "keterangan")}
                if lama == data["klasifikasi_id"]:
                    conn.execute(text("""
                        update buku set pengarang=:pengarang, judul=:judul,
                               penerbit=:penerbit, keterangan=:keterangan
                        where id = :id
                    """), {**isi, "id": bid})
                else:
                    kode_k, n = _nomor_berikutnya(conn, data["klasifikasi_id"])
                    conn.execute(text("""
                        update buku set klasifikasi_id=:kid, nomor=:nomor, kode=:kode,
                               pengarang=:pengarang, judul=:judul,
                               penerbit=:penerbit, keterangan=:keterangan
                        where id = :id
                    """), {**isi, "kid": data["klasifikasi_id"], "nomor": n,
                           "kode": f"{kode_k}-{n:03d}", "id": bid})
            return
        except IntegrityError:
            if percobaan == 2:
                raise


def hapus_buku(bid: int):
    with get_engine().begin() as conn:
        conn.execute(text("delete from buku where id = :id"), {"id": bid})
