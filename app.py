# app.py

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import re

# Part 1 & 2: Data Loading, Cleaning, and Preparation
@st.cache_data
def load_data():
    """
    Loads and cleans the CORD-19 metadata.csv file.
    """
    try:
        df = pd.read_csv('metadata.csv')

        # Clean and prepare the data
        df = df.dropna(subset=['title', 'abstract', 'journal'])
        
        # Convert publish_time to datetime, handling potential errors
        df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
        df = df.dropna(subset=['publish_time'])
        
        # Extract year and create a new column
        df['year'] = df['publish_time'].dt.year
        
        # Clean up journal names
        df['journal'] = df['journal'].str.strip().str.replace(r'\s+', ' ', regex=True).str.title()
        
        return df
    except FileNotFoundError:
        st.error("Error: 'metadata.csv' not found. Please make sure the file is in the same directory.")
        return None

df_cleaned = load_data()

# Check if data was loaded successfully
if df_cleaned is not None:
    
    # --- Part 4: Streamlit Application ---
    
    # Application Title and Description
    st.title("CORD-19 Data Explorer")
    st.write("An analysis of research articles related to COVID-19 using the Kaggle CORD-19 dataset.")

    # Interactive Widget: Year Slider
    year_min = int(df_cleaned['year'].min())
    year_max = int(df_cleaned['year'].max())
    
    selected_years = st.slider(
        "Select a year range:",
        min_value=year_min,
        max_value=year_max,
        value=(year_min, year_max)
    )

    # Filter data based on the selected year range
    filtered_df = df_cleaned[
        (df_cleaned['year'] >= selected_years[0]) & 
        (df_cleaned['year'] <= selected_years[1])
    ]

    # --- Part 3: Analysis and Visualization ---

    # 1. Publications by Year
    st.subheader("Number of Publications by Year")
    year_counts = filtered_df['year'].value_counts().sort_index()
    
    fig_year, ax_year = plt.subplots(figsize=(10, 6))
    sns.barplot(x=year_counts.index, y=year_counts.values, ax=ax_year)
    ax_year.set_title(f'Publications from {selected_years[0]} to {selected_years[1]}')
    ax_year.set_xlabel('Year')
    ax_year.set_ylabel('Number of Publications')
    st.pyplot(fig_year)

    # 2. Top 10 Journals
    st.subheader("Top 10 Most Prolific Journals")
    top_journals = filtered_df['journal'].value_counts().head(10)
    
    fig_journal, ax_journal = plt.subplots(figsize=(12, 8))
    sns.barplot(x=top_journals.values, y=top_journals.index, ax=ax_journal)
    ax_journal.set_title('Top 10 Journals with the Most Publications')
    ax_journal.set_xlabel('Number of Publications')
    ax_journal.set_ylabel('Journal')
    st.pyplot(fig_journal)

    # 3. Word Cloud from Titles
    st.subheader("Word Cloud of Article Titles")
    all_titles = ' '.join(title for title in filtered_df['title'])
    
    if all_titles:
        wordcloud = WordCloud(width=800, height=400, background_color='white').generate(all_titles)
        fig_wordcloud, ax_wordcloud = plt.subplots(figsize=(10, 7))
        ax_wordcloud.imshow(wordcloud, interpolation='bilinear')
        ax_wordcloud.axis('off')
        st.pyplot(fig_wordcloud)
    else:
        st.write("No titles found for the selected year range.")

    # Display a sample of the data
    st.subheader("Sample of the Cleaned Data")
    st.dataframe(filtered_df.head(10))