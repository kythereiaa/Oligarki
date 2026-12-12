import re
from collections import Counter
import pandas as pd
import streamlit as st

CSV_NAME = "KopdesSentiment_Labeled.csv"
SENTIMENT_ORDER = ["Positif", "Netral", "Negatif"]
COLORS = {"Positif": "#16A36A", "Netral": "#64748B", "Negatif": "#E05252"}

STOPWORDS = set("""
ada adalah agar akan aku anda antar atau atas banget bagi bagus bahwa beberapa belum benar
bisa buat bukan dalam dari dan dengan dia di dilakukan dong dua guna hal hanya hari harus
ia itu jadi jangan juga jika jg kan karena kita kok kurang lagi lain lebih memang melalui
menjadi menurut mereka namun naik nama oleh pada para saat saja sama sampai saya sebagai
secara sedang seperti sudah tapi tanpa tentang terhadap tidak untuk utk yg yang sih nih gak
ga nggak enggak deh lah pun ya nya
""".split())

TOPIC_KEYWORDS = {
    "Harga & keterjangkauan": ["harga", "mahal", "murah", "rupiah", "beras", "minyak", "lpg", "gas", "sembako"],
    "Produk & ketersediaan": ["produk", "barang", "stok", "tersedia", "jualan", "umkm", "unilever", "indofood", "mayora"],
    "Konsep koperasi": ["koperasi", "kopdes", "koprasi", "desa", "anggota", "petani", "nelayan"],
    "Pengelolaan & tata kelola": ["kelola", "pengelolaan", "operasional", "modal", "laba", "untung", "rugi", "gaji", "pengurus"],
    "Kebijakan & pemerintah": ["presiden", "pemerintah", "prabowo", "kebijakan", "program", "menteri", "negara", "anggaran"],
    "Kepercayaan & kritik": ["bohong", "percaya", "drama", "kacau", "aneh", "heran", "gagal", "bangkrut", "korup"],
    "Pelayanan & fasilitas": ["pelayanan", "pelayan", "petugas", "pegawai", "kasir", "ac", "display", "bersih", "fasilitas"]
}

def clean_text(value):
    if pd.isna(value):
        return ""
    text = str(value).lower()
    text = re.sub(r"http\S+|www\.\S+|@\w+|#\w+", " ", text)
    text = re.sub(r"[^\w\s.,%-]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def tokenize(value):
    words = re.findall(r"[a-zA-ZÀ-ÿ]{3,}", clean_text(value))
    return [w for w in words if w not in STOPWORDS and not w.isdigit()]

def assign_topic(value):
    text = clean_text(value)
    for topic, keywords in TOPIC_KEYWORDS.items():
        if any(word in text for word in keywords):
            return topic
    return "Lainnya / belum terklasifikasi"

def parse_date(value, reference_year=None):
    if pd.isna(value):
        return pd.NaT
    s = str(value).strip()
    if not s:
        return pd.NaT
    if re.fullmatch(r"\d+(?:\.0)?", s):
        try:
            n = float(s)
            if 30000 <= n <= 60000:
                return pd.to_datetime(n, unit="D", origin="1899-12-30")
        except Exception:
            pass
    if re.fullmatch(r"\d{1,2}-[A-Za-z]{3}", s) and reference_year:
        return pd.to_datetime(f"{s}-{reference_year}", format="%d-%b-%Y", errors="coerce")
    if re.search(r"\b(?:ago|hour|day|week|month|year)\b", s.lower()):
        return pd.NaT
    return pd.to_datetime(s, errors="coerce", dayfirst=True)

@st.cache_data
def load_data(uploaded_file=None):
    if uploaded_file is not None:
        raw = pd.read_csv(uploaded_file)
    else:
        raw = pd.read_csv(CSV_NAME)

    for col in ["Author", "Comment", "Platform", "Date", "label"]:
        if col not in raw.columns:
            raw[col] = ""
    df = raw.copy()
    df["Comment"] = df["Comment"].fillna("").astype(str)
    df["Author"] = df["Author"].fillna("Tidak diketahui").astype(str)
    df["Platform"] = df["Platform"].fillna("Tidak diketahui").astype(str)
    df["label"] = df["label"].astype("string").str.strip().str.title()
    df.loc[~df["label"].isin(SENTIMENT_ORDER), "label"] = pd.NA
    df["Date_raw"] = df["Date"].astype(str)

    serials = []
    for value in df["Date_raw"]:
        if re.fullmatch(r"\d+(?:\.0)?", str(value).strip()):
            try:
                n = float(value)
                if 30000 <= n <= 60000:
                    serials.append(pd.to_datetime(n, unit="D", origin="1899-12-30"))
            except Exception:
                pass
    year = int(pd.Series(serials).dt.year.mode().iloc[0]) if serials else None
    df["Date_parsed"] = df["Date_raw"].apply(lambda x: parse_date(x, year))
    df["Topic"] = df["Comment"].apply(assign_topic)
    df["Tokens"] = df["Comment"].apply(tokenize)
    df["Word_count"] = df["Tokens"].apply(len)
    return df

def add_theme():
    st.markdown("""
    <style>
    .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1250px;}
    .hero {
      padding: 2rem 2.2rem; border-radius: 22px;
      background: linear-gradient(115deg, #102A43 0%, #176B87 55%, #64CCC5 100%);
      color: white; margin-bottom: 1.2rem;
    }
    .hero h1 {color: white; font-size: 2.25rem; margin-bottom: .4rem;}
    .hero p {color: #E5F4F4; font-size: 1rem; margin-bottom: 0;}
    .small-muted {color: #64748b; font-size: .88rem;}
    div[data-testid="stMetric"] {
      background: #F4F8FB; border: 1px solid #E2E8F0;
      padding: 14px 16px; border-radius: 15px;
    }
    </style>
    """, unsafe_allow_html=True)

def hero(title, subtitle, eyebrow="KOPDES SENTIMENT ANALYTICS"):
    st.markdown(
        f'<div class="hero"><div style="font-size:.75rem;letter-spacing:2px;font-weight:700;opacity:.85">{eyebrow}</div>'
        f'<h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True
    )
