from pathlib import Path

import streamlit as st


def load_global_css() -> None:
    css_path = Path(__file__).with_name("theme.css")
    css = css_path.read_text(encoding="utf-8")
    st.html(f"<style>{css}</style>")


def load_page_css(module_path: str) -> None:
    css_path = Path(module_path).with_suffix(".css")
    css = css_path.read_text(encoding="utf-8")
    st.html(f"<style>{css}</style>")
