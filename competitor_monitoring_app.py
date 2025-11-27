"""
Competitor Monitoring Dashboard (Streamlit)

Features:
- Upload your competitor CSV or use sample data
- Compare competitors across multiple KPIs
- Visualize trends and side-by-side comparisons
- Download summary CSV report
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title='Competitor Monitoring Dashboard', layout='wide')
st.title('📊 Competitor Monitoring Dashboard')

# ---------- Sidebar ----------
st.sidebar.header('Data Options')
use_sample = st.sidebar.checkbox('Use sample competitor data', value=True)
uploaded_file = st.sidebar.file_uploader('Upload your competitor CSV', type=['csv'])

# ---------- Sample Data ----------
def sample_competitor_data():
    competitors = ['Competitor A', 'Competitor B', 'Competitor C']
    metrics = ['website_visits', 'social_followers', 'engagements']
    dates = pd.date_range('2025-01-01', periods=10, freq='D')
    data = []

    np.random.seed(42)
    for date in dates:
        for comp in competitors:
            for metric in metrics:
                if metric == 'website_visits':
                    value = np.random.randint(8000, 15000)
                elif metric == 'social_followers':
                    value = np.random.randint(3000, 7000)
                else:
                    value = np.random.randint(100, 1000)
                data.append([comp, metric, value, date])
    df = pd.DataFrame(data, columns=['competitor', 'metric', 'value', 'date'])
    return df

# ---------- Load Data ----------
if use_sample:
    df = sample_competitor_data()
else:
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        df['date'] = pd.to_datetime(df['date'])
    else:
        st.info('Please upload a CSV or use sample data')
        df = None

# ---------- Dashboard ----------
if df is not None:
    st.subheader('Competitor Data Preview')
    st.dataframe(df)

    # ---------- Filters ----------
    st.subheader('Filter Data')
    competitors = df['competitor'].unique().tolist()
    selected_competitors = st.multiselect('Select Competitors', competitors, default=competitors)
    metrics = df['metric'].unique().tolist()
    selected_metrics = st.multiselect('Select Metrics', metrics, default=metrics)
    filtered_df = df[(df['competitor'].isin(selected_competitors)) & (df['metric'].isin(selected_metrics))]

    st.dataframe(filtered_df)

    # ---------- Visualizations ----------
    st.subheader('Competitor Comparison')
    for metric in selected_metrics:
        st.markdown(f"**Metric: {metric}**")
        comp_df = filtered_df[filtered_df['metric'] == metric].pivot(index='date', columns='competitor', values='value')
        fig, ax = plt.subplots(figsize=(10,4))
        comp_df.plot(ax=ax, marker='o')
        ax.set_ylabel(metric)
        ax.set_xlabel('Date')
        ax.set_title(f'{metric} Trend Over Time')
        st.pyplot(fig)

    # ---------- Summary Report ----------
    st.subheader('Download Summary Report')
    summary = filtered_df.groupby(['competitor', 'metric']).agg(
        total_value=('value','sum'),
        avg_value=('value','mean'),
        max_value=('value','max'),
        min_value=('value','min')
    ).reset_index()

    csv_buf = summary.to_csv(index=False).encode('utf-8')
    st.download_button('Download Summary CSV', data=csv_buf, file_name='competitor_summary.csv', mime='text/csv')

st.markdown('---')
st.caption('This app helps marketing analysts monitor competitors and compare performance over time.')
