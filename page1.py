import streamlit as st
from utils import hero

def render():
    hero(
        "Membaca Suara Masyarakat",
        "Eksplorasi opini publik terhadap Koperasi Desa/Kelurahan Merah Putih melalui analisis sentimen komentar media sosial."
    )
    st.markdown("## Pendahuluan")
    st.write(
        "Kehadiran program Koperasi Desa/Kelurahan Merah Putih (Kopdes) menjadi salah satu topik yang "
        "mendapat perhatian masyarakat. Percakapan di media sosial dapat memberikan gambaran mengenai "
        "respons, pertanyaan, dukungan, maupun kritik masyarakat terhadap program tersebut."
    )
    st.write(
        "Dashboard ini menyajikan analisis terhadap komentar yang telah dikumpulkan dan diberi label "
        "sentimen. Analisis dilakukan untuk melihat kecenderungan opini, perkembangan percakapan, serta "
        "isu-isu yang sering muncul dalam komentar."
    )

    st.markdown("## Tujuan analisis")
    cards = [
        ("01", "Mengidentifikasi sentimen", "Mengukur proporsi komentar positif, netral, dan negatif."),
        ("02", "Menemukan isu utama", "Mengelompokkan kata dan topik yang banyak dibicarakan."),
        ("03", "Melihat pola percakapan", "Mengamati tren komentar berdasarkan tanggal yang tersedia."),
        ("04", "Menyajikan bukti komentar", "Menelusuri komentar asli sebagai konteks interpretasi.")
    ]
    cols = st.columns(2)
    for i, (num, title, desc) in enumerate(cards):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"### {num} · {title}")
                st.write(desc)

    st.markdown("## Ruang lingkup")
    a, b, c = st.columns(3)
    a.metric("Sumber data", "TikTok*")
    b.metric("Pendekatan", "Analisis sentimen")
    c.metric("Unit analisis", "Komentar")
    st.caption("*Berdasarkan struktur file yang saat ini diunggah. Pastikan kembali sumber dan periode pengumpulan data sesuai metodologi penelitian.")

    st.info("Gunakan menu di sebelah kiri untuk melihat data, hasil visualisasi, dan informasi anggota kelompok.")
    st.markdown("### Alur dashboard")
    st.markdown("**Pendahuluan → Data → Visualisasi → Data Diri Kelompok**")
