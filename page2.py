import streamlit as st
import pandas as pd
from utils import hero, load_data, SENTIMENT_ORDER

def render():
    hero("Mengenal Dataset", "Ringkasan struktur, isi, dan kualitas data komentar yang dianalisis.")
    uploaded = st.file_uploader("Unggah atau ganti file CSV", type=["csv"], key="data_upload")
    try:
        df = load_data(uploaded)
    except FileNotFoundError:
        st.error("File KopdesSentiment_Labeled.csv tidak ditemukan. Letakkan file tersebut di folder yang sama dengan app.py atau unggah di atas.")
        st.stop()
    except Exception as e:
        st.error(f"File tidak dapat dibaca: {e}")
        st.stop()

    total = len(df)
    labeled = int(df["label"].notna().sum())
    missing_label = int(df["label"].isna().sum())
    duplicates = int(df["Comment"].duplicated().sum())
    dated = int(df["Date_parsed"].notna().sum())

    st.markdown("## Ringkasan data")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total baris", f"{total:,}".replace(",", "."))
    c2.metric("Data berlabel", f"{labeled:,}".replace(",", "."))
    c3.metric("Label kosong", f"{missing_label:,}".replace(",", "."))
    c4.metric("Komentar duplikat", f"{duplicates:,}".replace(",", "."))

    st.markdown("## Variabel dalam dataset")
    description = pd.DataFrame([
        ["No", "Nomor urut data"],
        ["Author", "Nama akun yang mengirim komentar"],
        ["Comment", "Teks komentar yang dianalisis"],
        ["Platform", "Platform asal komentar"],
        ["Date", "Tanggal atau informasi waktu pada data sumber"],
        ["label", "Kategori sentimen: positif, netral, atau negatif"]
    ], columns=["Variabel", "Keterangan"])
    st.dataframe(description, use_container_width=True, hide_index=True)

    st.markdown("## Distribusi label")
    label_count = df["label"].fillna("Tidak berlabel").value_counts().rename_axis("Label").reset_index(name="Jumlah")
    st.dataframe(label_count, use_container_width=True, hide_index=True)

    st.markdown("## Cuplikan data")
    st.dataframe(df[["Author", "Comment", "Platform", "Date_raw", "label"]].head(20),
                 use_container_width=True, hide_index=True)

    st.markdown("## Pemeriksaan kualitas data")
    q1, q2, q3 = st.columns(3)
    q1.metric("Tanggal terbaca", f"{dated:,}".replace(",", "."))
    q2.metric("Tanggal belum terbaca", f"{total-dated:,}".replace(",", "."))
    q3.metric("Platform unik", str(df["Platform"].nunique()))

    st.warning(
        "Tanggal relatif seperti '1w ago' tidak dapat diubah menjadi tanggal kalender secara akurat "
        "tanpa tanggal pengambilan data. Karena itu, tanggal tersebut ditandai belum terbaca."
    )
    with st.expander("Lihat audit tanggal"):
        st.dataframe(df[["Date_raw", "Date_parsed"]].drop_duplicates(),
                     use_container_width=True, hide_index=True)

    st.download_button(
        "⬇️ Unduh data yang sudah ditambahkan kolom hasil olahan",
        data=df.drop(columns=["Tokens"]).to_csv(index=False).encode("utf-8-sig"),
        file_name="kopdes_data_terolah.csv",
        mime="text/csv"
    )
