"""Popup window (modal dialog) Login & Daftar Akun untuk HeyPiko."""

from __future__ import annotations

import streamlit as st

from auth_manager import (
    DEMO_EMAIL,
    DEMO_PASSWORD,
    authenticate_user,
    get_demo_user,
    register_user,
)
from piko_engine import get_piko_image_html


def _complete_login(user: dict) -> None:
    target = st.session_state.pop("post_login_page", "dashboard")
    if target not in ("dashboard", "checkin", "insight", "history"):
        target = "dashboard"
    st.session_state["current_user"] = user
    st.session_state["active_page"] = target
    st.session_state["edit_date"] = None
    st.rerun()


@st.dialog("Masuk ke HeyPiko", width="small")
def open_auth_modal(default_mode: str = "login") -> None:
    """Menampilkan popup modal Login & Daftar Akun bertema Piko."""
    piko_img = get_piko_image_html(
        "assets/piko_waiting.png",
        size=74,
        alt_text="Piko menyapa di jendela masuk",
        floating=False,
    )
    st.markdown(
        f'<div style="display:flex; align-items:center; gap:14px; padding:12px 16px; '
        f'margin-bottom:14px; border-radius:20px; background:linear-gradient(135deg,#FFFDFB 0%,#F3E1FA 100%); '
        f'border:1.5px solid #CDA8E6;">'
        f'<div style="flex:0 0 auto;">{piko_img}</div>'
        f'<div>'
        f'<div style="font-family:\'Baloo 2\',sans-serif; font-size:1.18rem; font-weight:800; color:#3F1D58; line-height:1.2;">Halo! Selamat datang di HeyPiko</div>'
        f'<div style="font-size:0.84rem; font-weight:600; color:#6C4B86; margin-top:3px;">Masuk atau buat akun dulu biar perjalanan kebiasaan &amp; energimu tersimpan rapi.</div>'
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    tab_order = ["Daftar Akun", "Masuk"] if default_mode == "register" else ["Masuk", "Daftar Akun"]
    tabs = st.tabs(tab_order)
    login_tab = tabs[1] if default_mode == "register" else tabs[0]
    register_tab = tabs[0] if default_mode == "register" else tabs[1]

    with login_tab:
        with st.form("piko_login_form", clear_on_submit=False):
            identifier = st.text_input(
                "Email atau Username",
                placeholder="contoh: piko@email.com atau Piko_123",
                key="auth_login_id",
            )
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Masukkan password kamu",
                key="auth_login_pw",
            )
            submitted = st.form_submit_button("Masuk", type="primary", width="stretch")

        if submitted:
            try:
                user = authenticate_user(identifier, password)
                _complete_login(user)
            except ValueError as err:
                st.error(str(err))

        st.markdown(
            '<div style="text-align:center; font-size:0.78rem; font-weight:700; color:#6C4B86; margin:8px 0 6px 0;">atau coba langsung tanpa daftar</div>',
            unsafe_allow_html=True,
        )
        if st.button("Masuk Akun Demo", key="auth_demo_btn", width="stretch"):
            _complete_login(get_demo_user())
        st.caption(f"Akun demo siap pakai: `{DEMO_EMAIL}` · password: `{DEMO_PASSWORD}`")

    with register_tab:
        with st.form("piko_register_form", clear_on_submit=False):
            reg_name = st.text_input(
                "Nama Panggilan",
                placeholder="contoh: Piko",
                key="auth_reg_name",
            )
            reg_username = st.text_input(
                "Username",
                placeholder="contoh: Piko_123",
                key="auth_reg_username",
            )
            reg_email = st.text_input(
                "Email",
                placeholder="contoh: piko@email.com",
                key="auth_reg_email",
            )
            reg_pw = st.text_input(
                "Password",
                type="password",
                placeholder="Minimal 6 karakter",
                key="auth_reg_pw",
            )
            reg_pw2 = st.text_input(
                "Konfirmasi Password",
                type="password",
                placeholder="Ulangi password",
                key="auth_reg_pw2",
            )
            reg_submit = st.form_submit_button("Buat Akun & Masuk", type="primary", width="stretch")

        if reg_submit:
            try:
                user = register_user(reg_name, reg_username, reg_email, reg_pw, reg_pw2)
                _complete_login(user)
            except ValueError as err:
                st.error(str(err))
