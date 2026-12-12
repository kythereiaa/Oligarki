import streamlit as st
from utils import hero


def render():
    hero(
        "Data Diri Kelompok",
        "Identitas anggota kelompok penyusun dashboard Kopdes Sentiment Analytics."
    )

    st.markdown("## Anggota kelompok")

    members = [
        {"nama": "Michelle Kanto", "nim": "021002402001"},
        {"nama": "Riyan Muliawan", "nim": "021002402004"},
        {"nama": "Muhammad Fathan Ramzani Zakaria", "nim": "021002502005"},
    ]

    columns = st.columns(3)
    for column, member in zip(columns, members):
        with column:
            with st.container(border=True):
                st.markdown("### 👤")
                st.markdown(f"**{member['nama']}**")
                st.caption(f"NIM: {member['nim']}")

    st.divider()
    st.markdown("## Informasi akademik")

    left, right = st.columns(2)

    with left:
        st.markdown("**Universitas**")
        st.write("Universitas Trisakti")

        st.markdown("**Fakultas**")
        st.write("Ekonomi dan Bisnis")

        st.markdown("**Program Studi**")
        st.write("Ekonomi Pembangunan")

    with right:
        st.markdown("**Mata Kuliah**")
        st.write("Praktikum Analisa Big Data")

        st.markdown("**Dosen Pengampu**")
        st.write("Anung Barlianto Ariwibowo, M.Kom.")

        st.markdown("**Tahun Akademik**")
        st.write("Gasal 2026/2027")

    st.divider()
    st.markdown(
        """
        <div style="
            text-align: center;
            padding: 1.2rem;
            border-radius: 16px;
            background: linear-gradient(115deg, #102A43 0%, #176B87 60%, #64CCC5 100%);
            color: white;
        ">
            <div style="font-size: 1.1rem; font-weight: 700;">
                KOPDES SENTIMENT ANALYTICS
            </div>
            <div style="font-size: .9rem; margin-top: .35rem; color: #E5F4F4;">
                Universitas Trisakti · Gasal 2026/2027
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
