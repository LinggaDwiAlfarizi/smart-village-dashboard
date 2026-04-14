import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

# ==========================
# CONFIG PAGE
# ==========================
st.set_page_config(page_title="Smart Village Dashboard", layout="wide")

st.title("🌾 Smart Village Dashboard")
st.markdown("Dashboard analisis pertanian desa di Kecamatan Karawang Timur")

# ==========================
# LOAD DATA (LOKAL + FALLBACK GITHUB)
# ==========================

@st.cache_data
def load_data():
    try:
        # Ambil dari file lokal
        df = pd.read_csv("master_smart_village.csv")
    except:
        # Fallback ke GitHub (kalau nanti di deploy)
        url = "https://raw.githubusercontent.com/LinggaDwiAlfarizi/smart-village-dashboard/main/master_smart_village.csv"
        df = pd.read_csv(url)
    return df

df = load_data()

# ==========================
# VALIDASI DATA
# ==========================
required_columns = [
    "nama_desa",
    "produksi_padi",
    "luas_lahan_sawah",
    "total_alsintan",
    "produktivitas_ton_per_ha"
]

missing_cols = [col for col in required_columns if col not in df.columns]

if missing_cols:
    st.error(f"Kolom berikut tidak ditemukan di dataset: {missing_cols}")
    st.stop()

# ==========================
# SIDEBAR
# ==========================

st.sidebar.title("Dashboard Settings")

desa_list = ["Semua Desa"] + sorted(df["nama_desa"].dropna().unique().tolist())
selected_desa = st.sidebar.selectbox("Pilih Desa", desa_list)

if selected_desa != "Semua Desa":
    df_filtered = df[df["nama_desa"] == selected_desa]
else:
    df_filtered = df.copy()

# ==========================
# METRICS
# ==========================

total_produksi = df_filtered["produksi_padi"].sum()
total_lahan = df_filtered["luas_lahan_sawah"].sum()
total_alsintan = df_filtered["total_alsintan"].sum()
avg_produktivitas = df_filtered["produktivitas_ton_per_ha"].mean()

st.subheader("📊 Ringkasan Utama")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Produksi", f"{total_produksi:,.2f} ton")
col2.metric("Total Lahan", f"{total_lahan:,.2f} ha")
col3.metric("Total Alsintan", f"{int(total_alsintan)} unit")
col4.metric("Rata-rata Produktivitas", f"{avg_produktivitas:,.2f} ton/ha")

st.divider()

# ==========================
# DATA QUALITY
# ==========================

st.subheader("✅ Data Quality Metrics")

total_cells = df_filtered.size

# ======================
# 1. COMPLETENESS
# ======================
completeness = (df_filtered.count().sum() / total_cells) * 100

# ======================
# 2. ACCURACY
# (cek nilai tidak logis)
# ======================
valid_data = df_filtered[
    (df_filtered["produksi_padi"] >= 0) &
    (df_filtered["luas_lahan_sawah"] >= 0) &
    (df_filtered["total_alsintan"] >= 0) &
    (df_filtered["produktivitas_ton_per_ha"] >= 0)
]

accuracy = (len(valid_data) / len(df_filtered)) * 100 if len(df_filtered) > 0 else 0

# ======================
# 3. CONSISTENCY
# (produksi ≈ luas * produktivitas)
# ======================
tolerance = 0.2  # toleransi 20%

df_consistency = df_filtered.copy()
df_consistency["expected_produksi"] = (
    df_consistency["luas_lahan_sawah"] * df_consistency["produktivitas_ton_per_ha"]
)

consistent_data = df_consistency[
    abs(df_consistency["produksi_padi"] - df_consistency["expected_produksi"]) 
    <= tolerance * df_consistency["expected_produksi"]
]

consistency = (len(consistent_data) / len(df_filtered)) * 100 if len(df_filtered) > 0 else 0

# ======================
# 4. TIMELINESS
# (jika ada kolom tahun)
# ======================
if "tahun" in df_filtered.columns:
    latest_year = df_filtered["tahun"].max()
    current_year = 2024  # bisa kamu update manual

    timeliness = (latest_year / current_year) * 100
else:
    timeliness = 100  # default kalau tidak ada data waktu

# ======================
# DISPLAY
# ======================

q1, q2, q3, q4 = st.columns(4)

q1.metric("Accuracy", f"{accuracy:.2f}%")
q2.metric("Completeness", f"{completeness:.2f}%")
q3.metric("Consistency", f"{consistency:.2f}%")
q4.metric("Timeliness", f"{timeliness:.2f}%")

# ==========================
# BAR CHART - PRODUKSI
# ==========================

st.subheader("📈 Produksi Padi per Desa")

fig1 = px.bar(
    df_filtered.sort_values("produksi_padi", ascending=False),
    x="nama_desa",
    y="produksi_padi",
    color="produksi_padi",
    color_continuous_scale="Blues"
)
st.plotly_chart(fig1, use_container_width=True)

# ==========================
# BAR CHART - LAHAN
# ==========================

st.subheader("🌱 Luas Lahan Sawah per Desa")

fig2 = px.bar(
    df_filtered.sort_values("luas_lahan_sawah", ascending=False),
    x="nama_desa",
    y="luas_lahan_sawah",
    color="luas_lahan_sawah",
    color_continuous_scale="Greens"
)
st.plotly_chart(fig2, use_container_width=True)

# ==========================
# BAR CHART - ALSINTAN
# ==========================

st.subheader("🚜 Total Alsintan per Desa")

fig3 = px.bar(
    df_filtered.sort_values("total_alsintan", ascending=False),
    x="nama_desa",
    y="total_alsintan",
    color="total_alsintan",
    color_continuous_scale="Purples"
)
st.plotly_chart(fig3, use_container_width=True)

# ==========================
# BAR CHART - PRODUKTIVITAS
# ==========================

st.subheader("🌾 Produktivitas Padi per Desa")

fig4 = px.bar(
    df_filtered.sort_values("produktivitas_ton_per_ha", ascending=False),
    x="nama_desa",
    y="produktivitas_ton_per_ha",
    color="produktivitas_ton_per_ha",
    color_continuous_scale="Oranges"
)
st.plotly_chart(fig4, use_container_width=True)

st.divider()

# ==========================
# HEATMAP KORELASI
# ==========================

st.subheader("🔥 Korelasi Antar Variabel")

fig5, ax5 = plt.subplots(figsize=(8, 6))
sns.heatmap(
    df_filtered[[
        "produksi_padi",
        "luas_lahan_sawah",
        "total_alsintan",
        "produktivitas_ton_per_ha"
    ]].corr(),
    annot=True,
    cmap="coolwarm",
    ax=ax5
)
st.pyplot(fig5)

# ==========================
# TABEL DATA
# ==========================

st.subheader("🗂 Dataset Master")
st.dataframe(df_filtered, use_container_width=True)

# ==========================
# INSIGHT SINGKAT
# ==========================

st.subheader("💡 Insight Singkat")

if not df.empty:
    top_prod = df.sort_values("produksi_padi", ascending=False).iloc[0]
    top_lahan = df.sort_values("luas_lahan_sawah", ascending=False).iloc[0]
    top_alsintan = df.sort_values("total_alsintan", ascending=False).iloc[0]

    st.write(f"Desa dengan produksi padi tertinggi adalah **{top_prod['nama_desa']}** sebesar **{top_prod['produksi_padi']:.2f} ton**.")
    st.write(f"Desa dengan luas lahan terbesar adalah **{top_lahan['nama_desa']}** sebesar **{top_lahan['luas_lahan_sawah']:.2f} ha**.")
    st.write(f"Desa dengan alsintan terbanyak adalah **{top_alsintan['nama_desa']}** sebanyak **{int(top_alsintan['total_alsintan'])} unit**.")

# Deteksi anomali
anomali = df[df["produktivitas_ton_per_ha"] > 15]

if not anomali.empty:
    st.warning("Terdapat anomali produktivitas:")
    st.dataframe(
        anomali[[
            "nama_desa",
            "produksi_padi",
            "luas_lahan_sawah",
            "produktivitas_ton_per_ha"
        ]],
        use_container_width=True
    )