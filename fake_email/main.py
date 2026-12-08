import streamlit as st
import time
import os


st.title("Fake Email Detecting System")


st.image(os.path.join(os.path.dirname(__file__), "images", "img1.jpeg"))

st.header("Introduction")
st.write("Detects fake and phishing emails to protect users from fraud.")

st.header("Objective")
st.write("- Identify Real or Fake emails")
st.write("- Prevent cyber attacks")

st.header("Features")
st.write("✔ Fast detection")
st.write("✔ Easy to use")
st.write("✔ Secure system")

st.header("How It Works")
st.write("1. Enter email")
st.write("2. Analyze content")
st.write("3. Get result")
