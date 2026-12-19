import streamlit as st
import pandas as pd
import plotly.express as px

# ===== 1. LOAD + CLEAN =====
df = pd.read_csv("Incidents.csv")
df.columns = df.columns.str.strip()

df['Title'] = df['Title'].astype(str)
df['Incident_Types'] = df['Title'].str.split(',').str[0].str.strip().str.title()
df['State'] = df['Title'].str.split(',').str[-1].str.strip().str.title()
df['State'] = df['State'].replace('Nan', 'Unknown').fillna('Unknown')

df['Number of deaths'] = pd.to_numeric(df['Number of deaths'], errors='coerce').fillna(0)
df['Start date'] = pd.to_datetime(df['Start date'], errors='coerce')
df['End date'] = pd.to_datetime(df['End date'], errors='coerce')
df['Year'] = df['Start date'].dt.year
df['Month'] = df['Start date'].dt.month

df_original = df.copy()

st.title("Nigeria Incidents Dashboard")
st.write("EDA of Incidents in Nigeria - Q1 to Q10")

# ===== 2. GLOBAL OVERVIEW =====
st.header("🌍 Global Overview")

total_inc = len(df_original)
total_deaths = int(df_original['Number of deaths'].sum())
avg_deaths = round(df_original['Number of deaths'].mean(), 1)
total_states = df_original['State'].nunique()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Incidents", f"{total_inc:,}")
k2.metric("Total Deaths", f"{total_deaths:,}")
k3.metric("Avg Deaths", avg_deaths)
k4.metric("States Covered", total_states)

top_incident = df_original.groupby('Incident_Types')['Number of deaths'].sum().idxmax()
top_state = df_original.groupby('State')['Number of deaths'].sum().idxmax()
st.info(f"Across Nigeria, **{top_incident}** caused the most deaths, and **{top_state}** recorded the highest deaths.")

c1, c2 = st.columns(2)
with c1:
    st.subheader("Incidents by Type")
    type_count = df_original['Incident_Types'].value_counts().head(10).reset_index()
    type_count.columns = ['Incident_Types', 'Count']
    fig1 = px.pie(type_count, values='Count', names='Incident_Types', hole=0.4)
    st.plotly_chart(fig1, use_container_width=True)
with c2:
    st.subheader("Deaths by State - Top 10")
    state_deaths = df_original.groupby('State')['Number of deaths'].sum().sort_values(ascending=False).head(10).reset_index()
    fig2 = px.bar(state_deaths, x='State', y='Number of deaths', color='State')
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ===== 3. SIDEBAR =====
st.sidebar.header("Filter")
selected_state = st.sidebar.multiselect("Filter by State", df_original['State'].unique(), default=df_original['State'].unique())
selected_type = st.sidebar.multiselect("Filter by Incident Type", df_original['Incident_Types'].unique(), default=df_original['Incident_Types'].unique())

df = df_original.copy()
if selected_state:
    df = df[df['State'].isin(selected_state)]
if selected_type:
    df = df[df['Incident_Types'].isin(selected_type)]

col1, col2, col3 = st.columns(3)
col1.metric("Total Incidents", len(df))
col2.metric("Total Deaths", int(df['Number of deaths'].sum()))
col3.metric("Avg Deaths per Incident", f"{df['Number of deaths'].mean():.2f}")


st.header("📊 Analysis - Q1 to Q10")

st.subheader("Q1: Which Incident Types Cause The Most Deaths?")
st.bar_chart(df.groupby('Incident_Types')['Number of deaths'].sum().sort_values(ascending=False).head(10))

st.subheader("Q2: Which Incident Types Happen Most Often?")
st.bar_chart(df['Incident_Types'].value_counts().head(10))

st.subheader("Q3: States That Has The Highest Number Of Incident Types?")
st.bar_chart(df.groupby('State')['Incident_Types'].nunique().sort_values(ascending=False).head(10))

st.subheader("Q4: State That Recorded The Highest Number Of Deaths?")
st.bar_chart(df.groupby('State')['Number of deaths'].sum().sort_values(ascending=False).head(10))

st.subheader("Q5: How Have Incident And Deaths Changed Overtime?")
yearly = df.groupby('Year').agg(Incidents=('Incident_Types','count'), Deaths=('Number of deaths','sum'))
st.line_chart(yearly)
st.dataframe(yearly)

st.subheader("Q6: Which Month Gets Most Incidents?")
st.bar_chart(df.groupby('Month').size())

st.subheader("Q7: Which State Gets The Most Auto Crashing?")
st.bar_chart(df[df['Incident_Types'] == 'Auto Crash']['State'].value_counts().head(10))

st.subheader("Q8: Which Incident Types Is Mostly Deadly Per Incident?")
st.bar_chart(df.groupby('Incident_Types')['Number of deaths'].mean().sort_values(ascending=False).head(10))

st.subheader("Q9: Which State Gets The Most Flooding?")
flooding = df[df['Incident_Types'].str.contains('Flood', case=False, na=False)]['State'].value_counts().head(10)
st.bar_chart(flooding)

st.subheader("Q10: Average Death Per Incident By State?")
st.bar_chart(df.groupby('State')['Number of deaths'].mean().sort_values(ascending=False).head(10))

# ===== 5. FINDINGS + RECOMMENDATIONS =====
st.header("📌 Findings")
st.write("1. Auto Crash is the most frequent incident and e cause most total deaths.")
st.write("2. Deaths is concentrated for few states, no spread equally.")
st.write("3. Incidents get peak months and peak years - it has season.")
st.write("4. Some incident types are rare but very deadly per incident.")

st.header("✅ Recommendations")
st.write("1. FRSC will increase highway patrol for top Auto Crash states.")
st.write("2. Put more ambulances for top death states first.")
st.write("3. Start road safety campaign 1 month before peak month.")
st.write("4. For Flooding states, clear drainage and early warning before rainy season.")

st.header("📄 Raw Data")
st.dataframe(df.head(20))