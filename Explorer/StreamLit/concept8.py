import streamlit as st
import os
from datetime import datetime, date, time
import pandas as pd

st.title("Streamlit Input Elements")
st.header("Button Element", divider="rainbow")

if st.button("Click Me"):
    st.write("Button clicked!")

st.divider()

with st.form("drive school"):
    name = st.text_input("Name: ")
    age = st.number_input("Age: ", min_value=0, max_value=100, step=1)
    submitted = st.form_submit_button("Submit")
    if submitted:
        st.write(f"Name: {name}, Age: {age}")

st.divider()

st.download_button("Download Data", data="Sample data", 
file_name=os.path.join("Assets", "fetal_health.csv"))

st.divider()
st.link_button("Go to Streamlit", url="https://streamlit.io")

st.page_link("pages/about.py", label = "About Page")

st.divider()
st.header("Selection Elements", divider="rainbow")

if st.checkbox("I agree to the terms and conditions"):
    st.write("Thank you for agreeing!")

st.divider()

color = st.color_picker("Pick a color", "#00f900")
st.write(f"You picked: {color}")

st.divider()

# Feedback Element
feedback = st.feedback(options="thumbs")
if feedback:
    st.write(f"Feedback received: {feedback}")

feedback1 = st.feedback(options="stars")
if feedback1:
    st.write(f"Star rating received: {feedback1}")

feedback2 = st.feedback(options="faces")
if feedback2:
    st.write(f"Face feedback received: {feedback2}")

st.divider()

# Multi-Select Element
st.multiselect("Select your favorite fruits", 
options=["Apple", "Banana", "Cherry", "Date", "Elderberry"])
st.write(f"You selected: {st.session_state.get('multiselect')}")

#Pills Element
selected_option = st.pills("Choose a node", ["Easy", "Medium", "Hard"])
st.write(f"You chose: {selected_option}")

st.divider()

# Radio Button Element
level = st.radio("Select difficulty level", ["Easy", "Medium", "Hard"])
st.write(f"You selected: {level}")

st.divider()

# Segmented Button Element
segment = st.segmented_control("Select your preferred mode",
["Light", "Dark", "System"])
st.write(f"You selected: {segment}")
st.divider()

# Selectbox Element
option = st.selectbox("Choose a programming language",
["Python", "JavaScript", "Java", "C++"])
st.write(f"You chose: {option}")
st.divider()

# Select Slider Element
volume = st.select_slider("Set the difficulty", options=["Easy", "Medium", "Hard"])
st.write(f"Volume set to: {volume}")
st.divider()

# Toggle Element
is_active = st.toggle("Activate feature")
st.write(f"Feature active: {is_active}")
st.divider()

st.header("Numerical Input Elements", divider="rainbow")
# Number Input Element
number = st.number_input("Enter a number", min_value=0, max_value=100, step=1)
st.write(f"You entered: {number}")
st.divider()

# Slider Element
slider_value = st.slider("Select a value", min_value=0, max_value=100, step=1)
st.write(f"Slider value: {slider_value}")
st.divider()

#--- Single Date Picker Element
date_selection = st.date_input("Select a date")
st.write(f"You selected: {date_selection}")

#-- Date and Time Picker Element
start, end = st.date_input("Select a date range",
value=(date(2023, 1, 1), date(2023, 12, 31)))
st.write(f"Start date: {start}, End date: {end}")
st.divider()

#--- Time Input Element
time_selection = st.time_input("Select a time")
st.write(f"You selected: {time}")
st.divider()

st.header("Text Input Elements", divider="rainbow")

# Text Area Element
story = st.text_area("Enter your story here", value="Once upon a time...", height=150)
st.write(f"Your story: {story} with length {len(story)} characters")
st.divider()

# Text Input Element
username = st.text_input("Enter your username", max_chars=20, placeholder="Username")
st.write(f"Your username is: {username}")
st.divider()

# Other Input Elements
st.header("Other Input Elements", divider="rainbow")

# Audio Input Element
audio_data = st.audio_input("Record your audio")
if audio_data:
    st.audio(audio_data)
st.divider()

# Camera Input Element
image = st.camera_input("Take a picture")
if image:
    st.image(image)
st.divider()

# Data Editor Element
data = {
    "Name": ["Alice", "Bob", "Charlie"],
    "Age": [25, 30, 35],
    "City": ["New York", "Los Angeles", "Chicago"]
}
df = pd.DataFrame(data)
edited_df = st.data_editor(df, num_rows="dynamic")
st.write("Edited DataFrame:")
st.dataframe(edited_df)
st.divider()

# File Uploader Element
uploaded_file = st.file_uploader("Upload a file")
if uploaded_file:
    st.write(f"Uploaded file: {uploaded_file.name}")
    st.write(f"File type: {uploaded_file.type}")
    st.write(f"File size: {uploaded_file.size} bytes")
    content = uploaded_file.read()
    st.write(f"File content (first 100 bytes): {content[:100]}")
st.divider()

# Chat Input Element
chat_message = st.chat_input("Type your message here")
if chat_message:
    st.write(f"You said: {chat_message}")
st.divider()