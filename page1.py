import pandas as pd
import streamlit as st
from utils import hero

DATA_PATH = "KopdesSentiment_Labeled.csv"

# Nama kolom yang dicoba otomatis. Kalau kolom kalian bernama lain, tambahkan di sini.
KOLOM_SENTIMEN = ["sentimen", "sentiment", "label", "label_sentimen", "sentiment_label"]
KOLOM_TANGGAL = ["tanggal", "date", "created_at", "createtime", "create_time", "timestamp", "waktu"]

LABEL_MAP = {
    "positif": "Positif", "positive": "Positif", "pos": "Positif", "1": "Positif",
    "netral": "Netral", "neutral": "Netral", "neu": "Netral", "0": "Netral",
    "negatif": "Negatif", "negative": "Negatif", "neg": "Negatif", "-1": "Negatif",
}

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


@st.cache_data
def load_data():
    try:
        return pd.read_csv(DATA_PATH)
    except FileNotFoundError:
        return None


def cari_kolom(df, kandidat):
    kolom_kecil = {c.lower(): c for c in df.columns}
    for k in kandidat:
        if k in kolom_kecil:
            return kolom_kecil[k]
    return None


def format_tanggal(t):
    return f"{t.day} {BULAN[t.month - 1]} {t.year}"


def ringkasan(df):
    hasil = {"total": len(df), "persen": None, "periode": None}

    kol_sent = cari_kolom(df, KOLOM_SENTIMEN)
    if kol_sent:
        label = df[kol_sent].astype(str).str.strip().str.lower().map(LABEL_MAP)
        hasil["persen"] = label.value_counts(normalize=True).mul(100)

    kol_tgl = cari_kolom(df, KOLOM_TANGGAL)
    if kol_tgl:
        if pd.api.types.is_numeric_dtype(df[kol_tgl]):
            # TikTok biasanya menyimpan waktu sebagai detik sejak 1970
            tgl = pd.to_datetime(df[kol_tgl], unit="s", errors="coerce")
        else:
            tgl = pd.to_datetime(df[kol_tgl], errors="coerce")
        tgl = tgl.dropna()
        if not tgl.empty:
            hasil["periode"] = f"{format_tanggal(tgl.min())} – {format_tanggal(tgl.max())}"

    return hasil


def render():
    hero(
        "Membaca Suara Masyarakat",
        "Eksplorasi opini publik terhadap Koperasi Desa/Kelurahan Merah Putih melalui analisis sentimen komentar media sosial."
    )

    # ---------- Ringkasan angka ----------
    df = load_data()
    info = ringkasan(df) if df is not None else None

    st.markdown("## Sekilas hasil")
    if info is None:
        st.warning(f"File `{DATA_PATH}` tidak ditemukan di folder aplikasi.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total komentar", f"{info['total']:,}".replace(",", "."))
        if info["persen"] is not None:
            p = info["persen"]
            c2.metric("Positif", f"{p.get('Positif', 0):.1f}%")
            c3.metric("Netral", f"{p.get('Netral', 0):.1f}%")
            c4.metric("Negatif", f"{p.get('Negatif', 0):.1f}%")
        else:
            st.warning(
                "Kolom sentimen tidak dikenali. Kolom yang ada: "
                + ", ".join(f"`{c}`" for c in df.columns)
                + ". Tambahkan nama kolomnya ke `KOLOM_SENTIMEN` di page1.py."
            )
        if info["periode"]:
            st.caption(f"Periode komentar: {info['periode']}")

    # ---------- Pendahuluan ----------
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

    # ---------- Tujuan ----------
    st.markdown("## Tujuan analisis")
    cards = [
        ("01", "Mengidentifikasi sentimen", "Mengukur proporsi komentar positif, netral, dan negatif."),
        ("02", "Menemukan isu utama", "Mengelompokkan kata dan topik yang banyak dibicarakan."),
        ("03", "Melihat pola percakapan", "Mengamati tren komentar berdasarkan tanggal yang tersedia."),
        ("04", "Menyajikan bukti komentar", "Menelusuri komentar asli sebagai konteks interpretasi."),
    ]
    cols = st.columns(2)
    for i, (num, title, desc) in enumerate(cards):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"### {num} · {title}")
                st.write(desc)

    # ---------- Ruang lingkup ----------
    st.markdown("## Ruang lingkup")
    a, b, c = st.columns(3)
    a.metric("Sumber data", "TikTok*")
    b.metric("Pendekatan", "Analisis sentimen")
    c.metric("Unit analisis", "Komentar")
    st.caption(
        "*Berdasarkan struktur file yang saat ini diunggah. Pastikan kembali sumber dan periode "
        "pengumpulan data sesuai metodologi penelitian."
    )

    # ---------- Metode ----------
    st.markdown("## Bagaimana data diolah")
    langkah = [
        ("1", "Pengumpulan", "Komentar publik dikumpulkan dari unggahan yang membahas Kopdes."),
        ("2", "Pembersihan", "Teks dirapikan: tautan, emoji, simbol, dan duplikat dihapus."),
        # TODO: sebutkan cara pelabelan yang dipakai kelompok (manual / lexicon / model, mis. IndoBERT)
        ("3", "Pelabelan", "Setiap komentar diberi label positif, netral, atau negatif."),
        ("4", "Analisis", "Proporsi, kata dominan, dan tren waktu disajikan dalam visualisasi."),
    ]
    kolom_langkah = st.columns(4)
    for col, (num, judul, isi) in zip(kolom_langkah, langkah):
        with col:
            with st.container(border=True):
                st.markdown(f"**{num}. {judul}**")
                st.caption(isi)

    # ---------- Keterbatasan ----------
    with st.expander("Keterbatasan analisis"):
        st.markdown(
            "- Komentar media sosial tidak selalu mewakili pendapat seluruh masyarakat.\n"
            "- Sarkasme, singkatan, dan bahasa daerah dapat membuat label sentimen kurang tepat.\n"
            "- Hasil hanya berlaku untuk periode dan unggahan yang datanya dikumpulkan."
        )

    # ---------- Alur ----------
    st.info("Gunakan menu di sebelah kiri untuk melihat data, hasil visualisasi, dan informasi anggota kelompok.")
    st.markdown("### Alur dashboard")
    st.markdown("**Pendahuluan → Data → Visualisasi → Data Diri Kelompok**")
