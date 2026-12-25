
import streamlit as st
import requests
from datetime import date

# Page configuration
st.set_page_config(
    page_title="Pet Adoption Management System",
    page_icon="🐾",
    layout="wide"
)

# Backend URL
BASE_URL = "https://pet-adoption-app-1-97pl.onrender.com"


# API helper functions
def get_pets():
    response = requests.get(f"{BASE_URL}/pets", timeout=10)
    response.raise_for_status()
    return response.json()


def get_pet(pet_id):
    response = requests.get(
        f"{BASE_URL}/pets/{pet_id}",
        timeout=10
    )
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json()


def display_pet_image(pet):
    image_url = pet.get("image_url")

    if image_url:
        st.image(
            f"{BASE_URL}{image_url}",
            width=250
        )
    else:
        st.info("No picture uploaded for this pet.")


# Sidebar navigation
st.sidebar.title("🐾 Pet Management")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "View All Pets",
        "Search and Filter Pets",
        "View Pet Details",
        "Add New Pet",
        "Update Pet",
        "Delete Pet"
    ]
)


# Handle backend connection errors
try:

    # DASHBOARD
    if menu == "Dashboard":

        st.title("🐾 Pet Adoption Management System")
        st.write("Welcome to the Pet Adoption Management System")

        pets = get_pets()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Pets", len(pets))

        col2.metric(
            "Available",
            sum(p["adoption_status"] == "Available" for p in pets)
        )

        col3.metric(
            "Adopted",
            sum(p["adoption_status"] == "Adopted" for p in pets)
        )

        col4, col5 = st.columns(2)

        col4.metric(
            "Under Treatment",
            sum(p["adoption_status"] == "Under Treatment" for p in pets)
        )

        col5.metric(
            "Vaccinated",
            sum(p["vaccination_status"] == "Vaccinated" for p in pets)
        )


    # VIEW ALL PETS
    elif menu == "View All Pets":

        st.title("🐶 View All Pets")

        if st.button("Load Pets"):

            pets = get_pets()

            if pets:

                for pet in pets:

                    with st.container(border=True):

                        col1, col2 = st.columns([1, 2])

                        with col1:
                            display_pet_image(pet)
                            st.image(r"C:\Users\prasanna\Downloads\bruno.png")

                        with col2:

                            st.subheader(pet["pet_name"])

                            st.write("Pet ID:", pet["id"])
                            st.write("Animal:", pet["animal_type"])
                            st.write("Breed:", pet["breed"])
                            st.write("Age:", pet["age"])
                            st.write("Gender:", pet["gender"])
                            st.write("Color:", pet["color"])
                            st.write("Weight:", pet["weight"], "kg")
                            st.write(
                                "Vaccination:",
                                pet["vaccination_status"]
                            )
                            st.write(
                                "Shelter:",
                                pet["shelter_name"]
                            )
                            st.write(
                                "Adoption Status:",
                                pet["adoption_status"]
                            )

            else:
                st.warning("No pets found.")


    # SEARCH AND FILTER
    elif menu == "Search and Filter Pets":

        st.title("🔍 Search and Filter Pets")

        animal_type = st.selectbox(
            "Animal Type",
            ["All", "Dog", "Cat", "Rabbit", "Bird", "Other"]
        )

        status = st.selectbox(
            "Adoption Status",
            ["All", "Available", "Adopted", "Under Treatment"]
        )

        if st.button("Search"):

            params = {}

            if animal_type != "All":
                params["animal_type"] = animal_type

            if status != "All":
                params["adoption_status"] = status

            response = requests.get(
                f"{BASE_URL}/pets/filter",
                params=params,
                timeout=10
            )

            response.raise_for_status()
            filtered_pets = response.json()

            if filtered_pets:

                for pet in filtered_pets:

                    with st.container(border=True):

                        col1, col2 = st.columns([1, 2])

                        with col1:
                            display_pet_image(pet)

                        with col2:
                            st.subheader(pet["pet_name"])
                            st.write("Breed:", pet["breed"])
                            st.write("Animal:", pet["animal_type"])
                            st.write("Status:", pet["adoption_status"])

            else:
                st.warning("No matching pets found.")


    # VIEW PET DETAILS
    elif menu == "View Pet Details":

        st.title("🐾 View Pet Details")

        pet_id = st.number_input(
            "Enter Pet ID",
            min_value=1,
            step=1
        )

        if st.button("View Details"):

            pet = get_pet(pet_id)

            if pet is None:
                st.error("Pet not found.")

            else:

                col1, col2 = st.columns(2)

                with col1:
                    display_pet_image(pet)

                with col2:

                    st.subheader(pet["pet_name"])
                    st.json(pet)


    # ADD NEW PET WITH PICTURE
    elif menu == "Add New Pet":

        st.title("➕ Add New Pet")

        with st.form("add_pet"):

            pet_name = st.text_input("Pet Name")

            animal_type = st.selectbox(
                "Animal Type",
                ["Dog", "Cat", "Rabbit", "Bird", "Other"]
            )

            breed = st.text_input("Breed")

            age = st.number_input(
                "Age",
                min_value=0,
                step=1
            )

            gender = st.selectbox(
                "Gender",
                ["Male", "Female"]
            )

            color = st.text_input("Color")

            weight = st.number_input(
                "Weight (kg)",
                min_value=0.01
            )

            vaccination = st.selectbox(
                "Vaccination Status",
                ["Vaccinated", "Not Vaccinated"]
            )

            shelter = st.text_input("Shelter Name")

            arrival = st.date_input(
                "Arrival Date",
                value=date.today()
            )

            status = st.selectbox(
                "Adoption Status",
                ["Available", "Adopted", "Under Treatment"]
            )

            # Picture upload
            st.subheader("Upload Pet Picture")

            pet_image = st.file_uploader(
                "Choose Pet Image",
                type=["jpg", "jpeg", "png", "webp"]
            )

            if pet_image is not None:
                st.image(
                    pet_image,
                    caption="Selected Pet Picture",
                    width=250
                )

            submit = st.form_submit_button("Add Pet")

        if submit:

            if not all([
                pet_name.strip(),
                breed.strip(),
                color.strip(),
                shelter.strip()
            ]):
                st.error("Please fill all required fields.")

            else:

                pet = {
                    "pet_name": pet_name,
                    "animal_type": animal_type,
                    "breed": breed,
                    "age": age,
                    "gender": gender,
                    "color": color,
                    "weight": weight,
                    "vaccination_status": vaccination,
                    "shelter_name": shelter,
                    "arrival_date": str(arrival),
                    "adoption_status": status
                }

                # Add pet first
                response = requests.post(
                    f"{BASE_URL}/pets",
                    json=pet,
                    timeout=10
                )

                if response.status_code == 200:

                    result = response.json()
                    pet_id = result["pet"]["id"]

                    st.success("Pet added successfully!")

                    # Upload picture using pet ID
                    if pet_image is not None:

                        files = {
                            "file": (
                                pet_image.name,
                                pet_image.getvalue(),
                                pet_image.type
                            )
                        }

                        image_response = requests.post(
                            f"{BASE_URL}/pets/{pet_id}/image",
                            files=files,
                            timeout=30
                        )

                        if image_response.status_code == 200:
                            st.success(
                                "Pet picture uploaded successfully!"
                            )
                        else:
                            st.error(
                                "Picture upload failed: "
                                + image_response.text
                            )

                    else:
                        st.info("Pet added without a picture.")

                else:
                    st.error(response.text)


    # UPDATE PET
    elif menu == "Update Pet":

        st.title("✏️ Update Pet")

        pet_id = st.number_input(
            "Enter Pet ID",
            min_value=1,
            step=1
        )

        if st.button("Load Pet Details"):

            pet = get_pet(pet_id)

            if pet is None:
                st.error("Pet not found.")

            else:
                st.session_state["update_pet"] = pet

        if "update_pet" in st.session_state:

            pet = st.session_state["update_pet"]

            st.subheader("Existing Pet Details")

            display_pet_image(pet)

            with st.form("update_pet_form"):

                name = st.text_input(
                    "Pet Name",
                    pet["pet_name"]
                )

                breed = st.text_input(
                    "Breed",
                    pet["breed"]
                )

                age = st.number_input(
                    "Age",
                    min_value=0,
                    value=int(pet["age"])
                )

                status_options = [
                    "Available",
                    "Adopted",
                    "Under Treatment"
                ]

                status = st.selectbox(
                    "Adoption Status",
                    status_options,
                    index=status_options.index(
                        pet["adoption_status"]
                    )
                )

                new_image = st.file_uploader(
                    "Change Pet Picture",
                    type=["jpg", "jpeg", "png", "webp"]
                )

                update = st.form_submit_button("Update Pet")

            if update:

                if not name.strip() or not breed.strip():
                    st.error("Name and breed cannot be empty.")

                else:

                    pet["pet_name"] = name
                    pet["breed"] = breed
                    pet["age"] = age
                    pet["adoption_status"] = status

                    response = requests.put(
                        f"{BASE_URL}/pets/{pet_id}",
                        json=pet,
                        timeout=10
                    )

                    response.raise_for_status()

                    if new_image is not None:

                        files = {
                            "file": (
                                new_image.name,
                                new_image.getvalue(),
                                new_image.type
                            )
                        }

                        image_response = requests.post(
                            f"{BASE_URL}/pets/{pet_id}/image",
                            files=files,
                            timeout=30
                        )

                        if image_response.status_code == 200:
                            st.success("Pet picture updated!")

                        else:
                            st.error(image_response.text)

                    st.success("Pet updated successfully!")

                    del st.session_state["update_pet"]


    # DELETE PET
    elif menu == "Delete Pet":

        st.title("🗑️ Delete Pet")

        pet_id = st.number_input(
            "Enter Pet ID",
            min_value=1,
            step=1
        )

        if st.button("View Pet"):

            pet = get_pet(pet_id)

            if pet is None:
                st.error("Pet not found.")

            else:
                st.session_state["delete_pet"] = pet

        if "delete_pet" in st.session_state:

            pet = st.session_state["delete_pet"]

            st.subheader(pet["pet_name"])

            display_pet_image(pet)

            confirm = st.checkbox(
                "Confirm deletion"
            )

            if st.button("Delete Pet"):

                if confirm:

                    response = requests.delete(
                        f"{BASE_URL}/pets/{pet_id}",
                        timeout=10
                    )

                    if response.status_code == 200:

                        st.success("Pet deleted successfully!")

                        del st.session_state["delete_pet"]

                    else:
                        st.error(response.text)

                else:
                    st.warning("Please confirm deletion.")


except requests.exceptions.ConnectionError:
    st.error(
        "Backend is not running. Please start FastAPI first."
    )

except requests.exceptions.RequestException as error:
    st.error(f"API Error: {error}")

st.image(r"C:\Users\prasanna\Downloads\misty.png")