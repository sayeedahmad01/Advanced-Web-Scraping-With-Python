import streamlit as st
import pandas as pd

from scraper import fetch_page
from parser import extract_data
from exporter import save_csv, save_excel

st.set_page_config(page_title="Microsoft Web Scraper", layout="wide")

st.title("🌐 Microsoft Web Scraper")

URL = "https://www.microsoft.com/en-us/about"   # or your chosen URL

html = fetch_page(URL)

data = extract_data(html)

df = pd.DataFrame(data)

st.success("Scraping Completed Successfully")

st.write(f"Total Records: {len(df)}")

st.dataframe(df)

save_csv(data)
save_excel(data)