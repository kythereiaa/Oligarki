
import streamlit as st
import page1, page2, page3, page4
from utils import add_theme

st.set_page_config(
    page_title="Kopdes Sentiment Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

add_theme()

pages = {
    "Beranda": [
        st.Page(
            page1.render,
            title="Pendahuluan",
            icon="🏡",
            url_path="pendahuluan",
            default=True
        ),
    ],
    "Eksplorasi Data": [
        st.Page(
            page2.render,
            title="Data",
            icon="🗂️",
            url_path="data"
        ),
        st.Page(
            page3.render,
            title="Visualisasi",
            icon="📈",
            url_path="visualisasi"
        ),
    ],
    "Kelompok": [
        st.Page(
            page4.render,
            title="Data Diri Kelompok",
            icon="👥",
            url_path="data-diri-kelompok"
        ),
    ],
}

navigation = st.navigation(
    pages,
    position="sidebar",
    expanded=True
)

navigation.run()

