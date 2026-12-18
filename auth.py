"""Kunci password sederhana untuk fitur edit/hapus."""
import hmac

import streamlit as st


def _sandi_asli():
    try:
        return st.secrets["admin"]["password"]
    except Exception:
        return None


def sudah_admin() -> bool:
    return bool(st.session_state.get("admin_ok"))


def _masuk():
    s = st.session_state
    sandi = _sandi_asli()
    masukan = s.get("sandi_input", "")
    if sandi and hmac.compare_digest(masukan.encode(), sandi.encode()):
        s.admin_ok = True
        s.admin_gagal = False
    else:
        s.admin_gagal = True
    s.sandi_input = ""


def _keluar():
    st.session_state.admin_ok = False


def form_admin():
    """Tampilkan form login, atau tombol keluar bila sudah login."""
    if sudah_admin():
        st.caption("🔓 Mode admin aktif")
        st.button("Keluar dari mode admin", on_click=_keluar)
        return
    if _sandi_asli() is None:
        st.info("Password admin belum diatur di Secrets, jadi edit dan hapus dinonaktifkan.")
        return
    st.text_input("Password admin", type="password", key="sandi_input")
    st.button("Masuk", on_click=_masuk)
    if st.session_state.get("admin_gagal"):
        st.error("Password salah.")
