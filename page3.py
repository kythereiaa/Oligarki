import streamlit as st
import pandas as pd
import plotly.express as px
from collections import Counter
from utils import hero, load_data, SENTIMENT_ORDER, COLORS

def render():
    hero("Visualisasi & Temuan", "Jelajahi distribusi sentimen, tren waktu, topik percakapan, dan kata yang sering muncul.")
    uploaded = st.file_uploader("Unggah atau ganti file CSV", type=["csv"], key="viz_upload")
    try:
        df = load_data(uploaded)
    except FileNotFoundError:
        st.error("File KopdesSentiment_Labeled.csv tidak ditemukan. Letakkan file tersebut di folder yang sama dengan app.py atau unggah di atas.")
        st.stop()
    except Exception as e:
        st.error(f"File tidak dapat dibaca: {e}")
        st.stop()

    st.sidebar.markdown("### Filter visualisasi")
    available_labels = [x for x in SENTIMENT_ORDER if x in df["label"].dropna().unique()]
    selected_labels = st.sidebar.multiselect("Sentimen", available_labels, default=available_labels)
    platforms = sorted(df["Platform"].dropna().unique().tolist())
    selected_platforms = st.sidebar.multiselect("Platform", platforms, default=platforms)
    topics = sorted(df["Topic"].unique().tolist())
    selected_topics = st.sidebar.multiselect("Topik", topics, default=topics)

    filtered = df[
        df["label"].isin(selected_labels)
        & df["Platform"].isin(selected_platforms)
        & df["Topic"].isin(selected_topics)
    ].copy()

    valid = int(filtered["label"].notna().sum())
    negative = (filtered["label"].eq("Negatif").sum() / valid * 100) if valid else 0
    positive = (filtered["label"].eq("Positif").sum() / valid * 100) if valid else 0
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Komentar terfilter", f"{len(filtered):,}".replace(",", "."))
    m2.metric("Sentimen negatif", f"{negative:.1f}%")
    m3.metric("Sentimen positif", f"{positive:.1f}%")
    m4.metric("Jumlah topik", str(filtered["Topic"].nunique()))

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Distribusi", "Tren waktu", "Analisis topik", "Kata kunci", "Komentar"
    ])

    with tab1:
        st.subheader("Komposisi sentimen")
        counts = filtered["label"].value_counts().reindex(SENTIMENT_ORDER, fill_value=0).rename_axis("Sentimen").reset_index(name="Jumlah")
        a, b = st.columns(2)
        with a:
            fig = px.pie(counts, names="Sentimen", values="Jumlah", hole=.58,
                         color="Sentimen", color_discrete_map=COLORS)
            fig.update_layout(legend_title_text="")
            st.plotly_chart(fig, use_container_width=True)
        with b:
            fig = px.bar(counts, x="Sentimen", y="Jumlah", color="Sentimen",
                         text="Jumlah", color_discrete_map=COLORS)
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Jumlah komentar")
            st.plotly_chart(fig, use_container_width=True)
        st.subheader("Jumlah komentar per platform")
        pc = filtered["Platform"].value_counts().rename_axis("Platform").reset_index(name="Jumlah")
        fig = px.bar(pc, x="Platform", y="Jumlah", text="Jumlah")
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.subheader("Tren sentimen berdasarkan waktu")
        dated = filtered.dropna(subset=["Date_parsed"]).copy()
        if dated.empty:
            st.warning("Tidak ada tanggal absolut yang dapat diplot pada filter saat ini. Tanggal relatif tidak dipaksakan menjadi tanggal kalender.")
        else:
            period = st.radio("Periode agregasi", ["Harian", "Mingguan", "Bulanan"], horizontal=True)
            if period == "Harian":
                dated["Periode"] = dated["Date_parsed"].dt.floor("D")
            elif period == "Mingguan":
                dated["Periode"] = dated["Date_parsed"].dt.to_period("W").dt.start_time
            else:
                dated["Periode"] = dated["Date_parsed"].dt.to_period("M").dt.start_time
            trend = dated.groupby(["Periode", "label"]).size().reset_index(name="Jumlah")
            fig = px.line(trend, x="Periode", y="Jumlah", color="label", markers=True,
                          color_discrete_map=COLORS)
            fig.update_layout(xaxis_title="Waktu", yaxis_title="Jumlah komentar", legend_title="Sentimen")
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"{len(dated)} komentar memiliki tanggal yang dapat dibaca.")

    with tab3:
        st.subheader("Topik yang dibicarakan")
        st.info("Topik diklasifikasikan menggunakan pencocokan kata kunci (rule-based). Ini merupakan pengelompokan awal yang perlu divalidasi dengan membaca komentar asli.")
        topic_count = filtered["Topic"].value_counts().rename_axis("Topik").reset_index(name="Jumlah")
        fig = px.bar(topic_count.sort_values("Jumlah"), x="Jumlah", y="Topik",
                     orientation="h", text="Jumlah")
        fig.update_layout(xaxis_title="Jumlah komentar", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Komposisi sentimen pada setiap topik")
        cross = pd.crosstab(filtered["Topic"], filtered["label"]).reindex(columns=SENTIMENT_ORDER, fill_value=0)
        long = cross.reset_index().melt(id_vars="Topic", var_name="Sentimen", value_name="Jumlah")
        fig = px.bar(long, x="Topic", y="Jumlah", color="Sentimen", barmode="stack",
                     color_discrete_map=COLORS)
        fig.update_layout(xaxis_title="", yaxis_title="Jumlah komentar", xaxis_tickangle=-25)
        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.subheader("Kata yang paling sering muncul")
        chosen = st.selectbox("Pilih sentimen", ["Semua"] + SENTIMENT_ORDER)
        word_df = filtered if chosen == "Semua" else filtered[filtered["label"] == chosen]
        tokens = [word for row in word_df["Tokens"] for word in row]
        if tokens:
            n = st.slider("Jumlah kata", 5, 30, 15)
            top = Counter(tokens).most_common(n)
            words = pd.DataFrame(top, columns=["Kata", "Frekuensi"])
            fig = px.bar(words.sort_values("Frekuensi"), x="Frekuensi", y="Kata",
                         orientation="h", text="Frekuensi")
            fig.update_layout(xaxis_title="Frekuensi", yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Word cloud")
            try:
                from wordcloud import WordCloud
                import matplotlib.pyplot as plt
                wc = WordCloud(width=1200, height=480, background_color="white",
                               collocations=False).generate(" ".join(tokens))
                fig_wc, ax = plt.subplots(figsize=(14, 5))
                ax.imshow(wc, interpolation="bilinear")
                ax.axis("off")
                st.pyplot(fig_wc, use_container_width=True)
                plt.close(fig_wc)
            except ImportError:
                st.warning("WordCloud belum terpasang. Install dengan pip install wordcloud.")
        else:
            st.warning("Tidak ada kata yang bisa ditampilkan.")

        st.subheader("Bigram sederhana (dua kata berurutan)")
        bigrams = []
        for row in word_df["Tokens"]:
            bigrams.extend(zip(row, row[1:]))
        if bigrams:
            bigram_count = Counter([" ".join(pair) for pair in bigrams]).most_common(15)
            bigram_df = pd.DataFrame(bigram_count, columns=["Frasa", "Frekuensi"])
            fig = px.bar(bigram_df.sort_values("Frekuensi"), x="Frekuensi", y="Frasa",
                         orientation="h", text="Frekuensi")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("Belum ada pasangan kata yang dapat dihitung.")

    with tab5:
        st.subheader("Telusuri komentar asli")
        query = st.text_input("Cari kata/frasa dalam komentar")
        comments = filtered.copy()
        if query.strip():
            comments = comments[comments["Comment"].str.contains(query, case=False, na=False, regex=False)]
        st.write(f"Menampilkan {len(comments):,} komentar.")
        st.dataframe(comments[["Author", "Comment", "Platform", "Date_raw", "label", "Topic"]],
                     use_container_width=True, hide_index=True, height=480)
        st.download_button("⬇️ Unduh komentar terfilter",
                           data=comments[["Author", "Comment", "Platform", "Date_raw", "label", "Topic"]].to_csv(index=False).encode("utf-8-sig"),
                           file_name="komentar_kopdes_terfilter.csv",
                           mime="text/csv")
