from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Сұлулық және Косметика Аналитикасы",
    page_icon="💄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Тапсырма 19: Dashboard дизайнын безендіру (түстер, айқын қаріп, карточкалар)
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #fff8fb 0%, #ffffff 100%);
        color: #2b1321;
    }
    /* Барлық мәтіндер мен тақырыптарды айқын қою түске бекіту */
    .stApp p, .stApp span, .stApp label, .stApp div,
    .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
        color: #2b1321;
    }
    section[data-testid="stSidebar"] {
        background-color: #fdf0f5;
        border-right: 1px solid #f2d5e3;
    }
    section[data-testid="stSidebar"] * {
        color: #2b1321 !important;
    }
    .hero-banner {
        background: linear-gradient(135deg, #581845 0%, #900c3f 50%, #c70039 100%);
        padding: 1.7rem 2.1rem;
        border-radius: 18px;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 28px rgba(88, 24, 69, 0.22);
    }
    .hero-banner h1, .hero-banner p {
        color: #ffffff !important;
        margin: 0;
    }
    .hero-banner h1 {
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.02em;
    }
    .hero-banner p {
        margin-top: 0.45rem;
        font-size: 1.02rem;
        opacity: 0.95;
    }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #f0cde0;
        border-left: 6px solid #900c3f;
        padding: 1rem 1.2rem;
        border-radius: 14px;
        box-shadow: 0 4px 14px rgba(144, 12, 63, 0.07);
    }
    div[data-testid="stMetricLabel"] p {
        color: #6d214f !important;
        font-weight: 600 !important;
        font-size: 0.92rem !important;
    }
    div[data-testid="stMetricValue"] div {
        color: #1f0d18 !important;
        font-weight: 800 !important;
    }
    .insight-card {
        background: #fff5f9;
        border: 1px solid #f0cde0;
        border-radius: 14px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

BEAUTY_PALETTE = ["#900c3f", "#c70039", "#581845", "#e66767", "#cf6a87", "#786fa6"]
DEFAULT_CSV = Path(__file__).parent / "beauty_sales.csv"

st.markdown(
    """
    <div class="hero-banner">
        <h1>💄 Сұлулық және Косметика Дүкені — Аналитикалық Dashboard</h1>
        <p>Люкс парфюмерия, тері күтімі, макияж және шаш күтімі сатылымдарының интерактивті талдауы</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Тапсырма 1: CSV файлды жүктеу мүмкіндігі
st.sidebar.header("📂 Деректер және сүзгілер")
uploaded_file = st.sidebar.file_uploader(
    "CSV файлды жүктеңіз",
    type=["csv"],
    help="Өз CSV файлыңызды жүктеңіз немесе әдепкі дайын деректерді қолданыңыз.",
)


@st.cache_data
def load_data(file_source) -> pd.DataFrame:
    df = pd.read_csv(file_source)
    df["Күні"] = pd.to_datetime(df["Күні"])
    df["Табыс"] = df["Бағасы"] * df["Саны"]
    return df


if uploaded_file is not None:
    df = load_data(uploaded_file)
    st.sidebar.success("Жүктелген CSV файлы қолданылуда.")
else:
    df = load_data(DEFAULT_CSV)
    st.sidebar.info("Әдепкі beauty_sales.csv деректері көрсетілуде.")

required_cols = {"Тауар", "Санат", "Қала", "Бағасы", "Саны", "Күні"}
if not required_cols.issubset(df.columns):
    st.error(f"CSV файлда мына бағандар болуы тиіс: {', '.join(sorted(required_cols))}")
    st.stop()

# Тапсырма 11 & 12: Қала және Санат бойынша сүзгілер + қосымша іздеу
search_query = st.sidebar.text_input("🔎 Тауар атауы бойынша іздеу", placeholder="Мысалы: Dior")
cities = sorted(df["Қала"].dropna().unique().tolist())
categories = sorted(df["Санат"].dropna().unique().tolist())

selected_cities = st.sidebar.multiselect("🏙️ Қала бойынша сүзгі", cities, default=cities)
selected_categories = st.sidebar.multiselect("🏷️ Санат бойынша сүзгі", categories, default=categories)

min_p, max_p = int(df["Бағасы"].min()), int(df["Бағасы"].max())
price_range = st.sidebar.slider(
    "💳 Баға диапазоны (₸)",
    min_value=min_p,
    max_value=max_p,
    value=(min_p, max_p),
    step=1000,
)

filtered_df = df[
    df["Қала"].isin(selected_cities)
    & df["Санат"].isin(selected_categories)
    & df["Бағасы"].between(price_range[0], price_range[1])
].copy()

if search_query.strip():
    filtered_df = filtered_df[
        filtered_df["Тауар"].str.contains(search_query.strip(), case=False, na=False)
    ]

if filtered_df.empty:
    st.warning("Таңдалған сүзгілер бойынша деректер табылмады. Сүзгілерді кеңейтіңіз.")
    st.stop()

# Негізгі есептеулер
total_revenue = int(filtered_df["Табыс"].sum())
total_qty = int(filtered_df["Саны"].sum())
avg_price = float(filtered_df["Бағасы"].mean())
total_rows = len(filtered_df)
top_sold_row = filtered_df.groupby("Тауар")["Саны"].sum().idxmax()
top_sold_qty = int(filtered_df.groupby("Тауар")["Саны"].sum().max())

# Тапсырма 13 & 18: Кемінде 4 KPI көрсеткіші + Жалпы табыс st.metric() арқылы
st.subheader("📈 Негізгі KPI көрсеткіштері")
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("💰 Жалпы табыс", f"{total_revenue:,} ₸".replace(",", " "))
kpi2.metric("🛍️ Тауарлардың жалпы саны", f"{total_qty:,} дана".replace(",", " "))
kpi3.metric("🏷️ Орташа баға", f"{avg_price:,.0f} ₸".replace(",", " "))
kpi4.metric("🏆 Ең көп сатылған тауар", top_sold_row, f"{top_sold_qty} дана")

st.divider()

tab_dash, tab_insights, tab_tasks = st.tabs([
    "📊 Визуалды Dashboard",
    "✨ Бизнес-қорытынды және Топ-тауарлар",
    "📋 Кесте және талдау (1–10 тапсырмалар)",
])

with tab_dash:
    col_left, col_right = st.columns(2)

    # Тапсырма 14: Қалалар бойынша сатылым диаграммасы
    with col_left:
        st.subheader("🏙️ Қалалар бойынша сатылым (табыс)")
        city_sales = (
            filtered_df.groupby("Қала", as_index=False)["Табыс"]
            .sum()
            .sort_values("Табыс", ascending=False)
        )
        fig_city = px.bar(
            city_sales,
            x="Қала",
            y="Табыс",
            color="Қала",
            text_auto=".2s",
            template="plotly_white",
            color_discrete_sequence=BEAUTY_PALETTE,
        )
        fig_city.update_layout(
            showlegend=False,
            xaxis_title="",
            yaxis_title="Табыс (₸)",
            font=dict(color="#2b1321"),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_city, use_container_width=True)

    # Тапсырма 15: Санаттар бойынша дөңгелек диаграмма
    with col_right:
        st.subheader("🏷️ Санаттар бойынша сатылым үлесі")
        cat_sales = filtered_df.groupby("Санат", as_index=False)["Табыс"].sum()
        fig_cat = px.pie(
            cat_sales,
            names="Санат",
            values="Табыс",
            hole=0.45,
            template="plotly_white",
            color_discrete_sequence=BEAUTY_PALETTE,
        )
        fig_cat.update_traces(textposition="inside", textinfo="percent+label")
        fig_cat.update_layout(
            font=dict(color="#2b1321"),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_cat, use_container_width=True)

    # Тапсырма 16: Күндер бойынша сатылым динамикасы
    st.subheader("📅 Күндер бойынша сатылым динамикасы")
    daily_sales = (
        filtered_df.groupby("Күні", as_index=False)["Табыс"]
        .sum()
        .sort_values("Күні")
    )
    fig_daily = px.area(
        daily_sales,
        x="Күні",
        y="Табыс",
        markers=True,
        template="plotly_white",
        color_discrete_sequence=["#900c3f"],
    )
    fig_daily.update_layout(
        xaxis_title="Күні",
        yaxis_title="Күндік табыс (₸)",
        font=dict(color="#2b1321"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_daily, use_container_width=True)

    # Тапсырма 17: Ең көп сатылған тауар
    st.success(f"🏆 Ең көп сатылған тауар: **{top_sold_row}** — барлығы **{top_sold_qty} дана** сатылды.")

    # Тапсырма 20: Дайын Dashboard нәтижесін CSV файлы ретінде жүктеу
    st.subheader("⬇️ Дайын нәтижені жүктеу")
    export_df = filtered_df.copy()
    export_df["Күні"] = export_df["Күні"].dt.strftime("%Y-%m-%d")
    csv_bytes = export_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="📥 Сүзгіленген деректерді CSV ретінде жүктеу",
        data=csv_bytes,
        file_name="beauty_dashboard_result.csv",
        mime="text/csv",
    )

with tab_insights:
    st.subheader("✨ Автоматты бизнес-қорытынды")
    top_city = filtered_df.groupby("Қала")["Табыс"].sum().idxmax()
    top_city_rev = int(filtered_df.groupby("Қала")["Табыс"].sum().max())
    top_cat = filtered_df.groupby("Санат")["Табыс"].sum().idxmax()
    lux_share = (
        filtered_df[filtered_df["Бағасы"] > 50_000]["Табыс"].sum() / total_revenue * 100
        if total_revenue > 0
        else 0
    )

    i1, i2, i3 = st.columns(3)
    i1.markdown(
        f"<div class='insight-card'><b>🏙️ Көшбасшы қала</b><br>{top_city} — {top_city_rev:,} ₸</div>".replace(",", " "),
        unsafe_allow_html=True,
    )
    i2.markdown(
        f"<div class='insight-card'><b>💎 Ең табысты санат</b><br>{top_cat}</div>",
        unsafe_allow_html=True,
    )
    i3.markdown(
        f"<div class='insight-card'><b>🌟 Люкс сегмент үлесі (&gt;50 000 ₸)</b><br>{lux_share:.1f}% жалпы табыстан</div>",
        unsafe_allow_html=True,
    )

    st.subheader("🔥 Табысы ең жоғары 5 тауар")
    top5_rev = (
        filtered_df.groupby("Тауар", as_index=False)[["Табыс", "Саны"]]
        .sum()
        .sort_values("Табыс", ascending=False)
        .head(5)
    )
    fig_top5 = px.bar(
        top5_rev,
        x="Табыс",
        y="Тауар",
        orientation="h",
        text_auto=".2s",
        template="plotly_white",
        color="Табыс",
        color_continuous_scale=["#f8a5c2", "#900c3f"],
    )
    fig_top5.update_layout(
        yaxis=dict(autorange="reversed", title=""),
        xaxis_title="Табыс (₸)",
        coloraxis_showscale=False,
        font=dict(color="#2b1321"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_top5, use_container_width=True)

    st.subheader("📊 Санаттар бойынша жиынтық кесте")
    cat_summary = (
        filtered_df.groupby("Санат", as_index=False)
        .agg(
            Тауар_түрі=("Тауар", "count"),
            Жалпы_саны=("Саны", "sum"),
            Орташа_баға=("Бағасы", "mean"),
            Жалпы_табыс=("Табыс", "sum"),
        )
        .sort_values("Жалпы_табыс", ascending=False)
    )
    cat_summary["Орташа_баға"] = cat_summary["Орташа_баға"].round(0).astype(int)
    st.dataframe(cat_summary, use_container_width=True)

with tab_tasks:
    # Тапсырма 1: Файлдағы барлық ақпаратты экранға шығару
    st.subheader("1️⃣ Файлдағы барлық деректер")
    st.dataframe(filtered_df, use_container_width=True)

    # Тапсырма 2: Алғашқы 10 жол
    st.subheader("2️⃣ Кестенің алғашқы 10 жолы")
    st.dataframe(filtered_df.head(10), use_container_width=True)

    # Тапсырма 3, 4, 5, 8: Бағандар, жол саны, жалпы тауар саны, орташа баға
    c1, c2, c3 = st.columns(3)
    c1.info(f"**3️⃣ Бағандар ({len(filtered_df.columns)}):** {', '.join(filtered_df.columns)}")
    c2.info(f"**4️⃣ Деректердің жалпы саны:** {total_rows} жол")
    c3.info(f"**5️⃣ Тауарлардың жалпы саны:** {total_qty} дана")

    # Тапсырма 6 & 7: Ең қымбат және ең арзан тауар
    most_expensive = filtered_df.loc[filtered_df["Бағасы"].idxmax()]
    cheapest = filtered_df.loc[filtered_df["Бағасы"].idxmin()]

    col_exp, col_cheap = st.columns(2)
    col_exp.metric(
        "💎 6️⃣ Ең қымбат тауар",
        most_expensive["Тауар"],
        f"{int(most_expensive['Бағасы']):,} ₸".replace(",", " "),
    )
    col_cheap.metric(
        "💸 7️⃣ Ең арзан тауар",
        cheapest["Тауар"],
        f"{int(cheapest['Бағасы']):,} ₸".replace(",", " "),
    )

    st.write(f"**8️⃣ Тауарлардың орташа бағасы:** `{avg_price:,.0f} ₸`".replace(",", " "))

    # Тапсырма 9: Бағасы 50 000 теңгеден жоғары тауарлар
    st.subheader("9️⃣ Бағасы 50 000 ₸-ден жоғары тауарлар")
    expensive_df = filtered_df[filtered_df["Бағасы"] > 50_000]
    st.dataframe(expensive_df, use_container_width=True)

    # Тапсырма 10: Бағасы бойынша кему ретімен сұрыптау
    st.subheader("🔟 Бағасы бойынша кему ретімен сұрыпталған кесте")
    sorted_df = filtered_df.sort_values(by="Бағасы", ascending=False)
    st.dataframe(sorted_df, use_container_width=True)
