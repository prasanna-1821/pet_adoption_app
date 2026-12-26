
import streamlit as st
import requests

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Pet Adoption",
    page_icon="🐾",
    layout="wide"
)

API_URL = "https://pet-adoption-app-3.onrender.com"

# CUSTOM CSS
st.markdown("""
<style>
.stApp {
    background-color: #fff8f0;
}
h1 {
    color: #75452e;
}
h2, h3 {
    color: #9b5c36;
}
</style>
""", unsafe_allow_html=True)


# GET PET DETAILS FROM BACKEND
def get_pets():
    try:
        response = requests.get(
            f"{API_URL}/pets",
            timeout=60
        )

        if response.status_code == 200:
            return response.json()

        st.error(f"Error: {response.status_code}")
        return []

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection failed: {e}")
        return []


pets = get_pets()


# SIDEBAR
st.sidebar.title("🐾 Pet Adoption")

page = st.sidebar.radio(
    "Select Menu",
    [
        "Home",
        "Available Pets",
        "Upload Pet Picture",
        "Adoption Form",
        "Contact"
    ]
)


# HOME PAGE
if page == "Home":

    st.title("🐾 Welcome to Pet Adoption")
    st.subheader("Find Your Perfect Furry Friend ❤️")

    st.write(
        "Give a homeless pet a loving home. "
        "Adopt a pet and make their life happier!"
    )

    col1, col2 = st.columns(2)

    for col, pet in zip([col1, col2], pets):

        with col:

            st.subheader(pet["pet_name"])

            if pet.get("image_url"):
                st.image(
                    API_URL + pet["image_url"],
                    width=300
                )
            else:
                st.info("Pet picture not uploaded yet.")

            st.write("Breed:", pet["breed"])
            st.write("Age:", pet["age"], "months")
            st.write("Gender:", pet["gender"])
            st.write("Animal:", pet["animal_type"])
            st.write("Color:", pet["color"])
            st.write("Status:", pet["adoption_status"])


# AVAILABLE PETS
elif page == "Available Pets":

    st.title("🐶 Available Pets")

    search = st.text_input("Search by pet name or breed")

    available_pets = [
        pet for pet in pets
        if pet["adoption_status"].lower() == "available"
    ]

    filtered_pets = [
        pet for pet in available_pets
        if search.lower() in (
            pet["pet_name"] + pet["breed"]
        ).lower()
    ]

    if not filtered_pets:
        st.info("No available pets found.")

    for pet in filtered_pets:

        col1, col2 = st.columns(2)

        with col1:

            if pet.get("image_url"):
                st.image(
                    API_URL + pet["image_url"],
                    width=280
                )
            else:
                st.info("Pet picture not uploaded.")

        with col2:

            st.subheader(pet["pet_name"])
            st.write("Breed:", pet["breed"])
            st.write("Age:", pet["age"], "months")
            st.write("Gender:", pet["gender"])
            st.write("Color:", pet["color"])
            st.write("Weight:", pet["weight"], "kg")
            st.write("Vaccination:", pet["vaccination_status"])

            st.success("Available for Adoption ❤️")

        st.divider()


# UPLOAD PET PICTURE
elif page == "Upload Pet Picture":

    st.title("📸 Upload Pet Picture")

    if pets:

        pet_options = {
            pet["pet_name"]: pet["id"]
            for pet in pets
        }

        pet_name = st.selectbox(
            "Select Pet",
            list(pet_options.keys())
        )

        uploaded_file = st.file_uploader(
            "Choose Pet Image",
            type=["jpg", "jpeg", "png", "webp"]
        )

        if uploaded_file:

            st.image(uploaded_file, width=300)

            if st.button("Upload Picture"):

                try:
                    response = requests.post(
                        f"{API_URL}/pets/{pet_options[pet_name]}/image",
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                uploaded_file.type
                            )
                        },
                        timeout=60
                    )

                    if response.status_code == 200:

                        st.success(
                            pet_name + "'s picture uploaded successfully! ❤️"
                        )

                        st.rerun()

                    else:
                        st.error(
                            f"Error {response.status_code}: {response.text}"
                        )

                except requests.exceptions.RequestException as e:
                    st.error(f"Upload failed: {e}")

    else:
        st.warning("No pets available.")


# ADOPTION FORM
elif page == "Adoption Form":

    st.title("❤️ Adopt Your Favourite Pet")

    available_names = [
        pet["pet_name"] for pet in pets
        if pet["adoption_status"].lower() == "available"
    ]

    if available_names:

        with st.form("adoption_form"):

            name = st.text_input("Your Name")
            email = st.text_input("Email")
            phone = st.text_input("Phone Number")

            pet_name = st.selectbox(
                "Choose Pet",
                available_names
            )

            message = st.text_area(
                "Why do you want to adopt this pet?"
            )

            submit = st.form_submit_button(
                "Submit Application"
            )

            if submit:

                if not name or not email or not phone:
                    st.warning("Please fill all required fields.")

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
                            timeout=60
                        )

                        if response.status_code in [200, 201]:

                            st.success(
                                "Adoption application submitted successfully! ❤️"
                            )

                        else:
                            st.error(
                                f"Error {response.status_code}: {response.text}"
                            )

                    except requests.exceptions.RequestException as e:
                        st.error(f"Connection failed: {e}")

    else:
        st.warning("No available pets for adoption.")


# CONTACT PAGE
elif page == "Contact":

    st.title("📞 Contact Us")

    st.write("📧 Email: petadoption@gmail.com")
    st.write("📱 Phone: 9876543210")
    st.write("📍 Location: Hyderabad, Telangana")

    st.success("Adopt Don't Shop! 🐾")



