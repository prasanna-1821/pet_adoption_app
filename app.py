import streamlit as st
import requests
import os

st.set_page_config(
    page_title="Pet Adoption",
    page_icon="🐾",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

# Custom styling
st.markdown("""
<style>
.main {
    background-color: #fffaf5;
}
h1 {
    color: #75452e;
}
.pet-card {
    background-color: #fff0e5;
    padding: 15px;
    border-radius: 15px;
}
</style>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.title("🐾 Pet Adoption")
page = st.sidebar.radio(
    "Navigation",
    ["Home", "Available Pets", "Adoption Form", "Contact"]
)

# Home page
if page == "Home":

    st.title("🐾 Welcome to Pet Adoption")
    st.subheader("Give a loving home to a beautiful pet ❤️")

    st.write("""
    Every pet deserves love, care and a happy family.

    Find your perfect companion and make a difference
    by adopting instead of shopping.
    """)

    st.info("Meet our adorable pets Bruno and Misty!")

    col1, col2 = st.columns(2)

    with col1:
        image = "assets/bruno.png"
        if os.path.exists(image):
            st.image(image, width=300)
        st.subheader("🐶 Bruno")
        st.write("Golden Retriever | 3 months")

    with col2:
        image = "assets/misty.png"
        if os.path.exists(image):
            st.image(image, width=300)
        st.subheader("🐱 Misty")
        st.write("Persian Cat | 2 months")

# Available pets page
elif page == "Available Pets":

    st.title("🐾 Available Pets")

    search = st.text_input("Search pets by name or breed")

    try:
        response = requests.get(f"{API_URL}/pets", timeout=5)
        response.raise_for_status()
        pets = response.json()

        filtered_pets = [
            pet for pet in pets
            if search.lower() in (
                pet["name"] + " " + pet["breed"]
            ).lower()
        ]

        if not filtered_pets:
            st.warning("No pets found.")

        for pet in filtered_pets:
            col1, col2 = st.columns([1, 2])

            with col1:
                image_path = (
                    f"assets/{pet['name'].lower()}.png"
                )

                if os.path.exists(image_path):
                    st.image(image_path, width=220)
                else:
                    st.write("🐾")

            with col2:
                st.subheader(pet["name"])
                st.write("Breed:", pet["breed"])
                st.write("Age:", pet["age"])
                st.write("Gender:", pet["gender"])
                st.write("Description:", pet["description"])
                st.success(pet["status"])

            st.divider()

    except requests.exceptions.RequestException:
        st.error("Backend is not running. Start FastAPI first.")

# Adoption form
elif page == "Adoption Form":

    st.title("❤️ Adopt a Pet")

    with st.form("adoption_form"):

        name = st.text_input("Your Name")
        email = st.text_input("Email Address")
        phone = st.text_input("Phone Number")

        pet_name = st.selectbox(
            "Select Pet",
            ["Bruno", "Misty"]
        )

        message = st.text_area(
            "Why do you want to adopt this pet?"
        )

        submit = st.form_submit_button("Submit Application")

        if submit:

            if not name or not email or not phone:
                st.warning("Please fill in all required fields.")

            else:
                data = {
                    "name": name,
                    "email": email,
                    "phone": phone,
                    "pet_name": pet_name,
                    "message": message
                }

                try:
                    response = requests.post(
                        f"{API_URL}/adoptions",
                        json=data,
                        timeout=5
                    )

                    if response.status_code == 200:
                        st.success(
                            "Your adoption application was submitted successfully! ❤️"
                        )
                    else:
                        st.error(response.text)

                except requests.exceptions.RequestException:
                    st.error("Cannot connect to backend.")

# Contact page
elif page == "Contact":

    st.title("📞 Contact Us")

    st.write("Thank you for supporting pet adoption!")

    st.write("Email: petadoption@gmail.com")
    st.write("Phone: 9876543210")
    st.write("Location: Hyderabad, Telangana")

    st.success("Adopt a pet. Save a life. ❤️")

    