import streamlit as st  # pyright: ignore[reportMissingImports]
import json
from types import SimpleNamespace
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class _ConnectionError(Exception):
    pass


class _Response:
    def __init__(self, body):
        self._body = body

    def json(self):
        if not self._body:
            return None
        return json.loads(self._body.decode("utf-8") if isinstance(self._body, bytes) else self._body)


def _request(method, url, params=None, json=None):
    if params:
        separator = "&" if "?" in url else "?"
        url = f"{url}{separator}{urlencode(params)}"

    body = None
    headers = {}
    if json is not None:
        body = json_module.dumps(json).encode("utf-8")
        headers["Content-Type"] = "application/json"

    try:
        with urlopen(Request(url, data=body, headers=headers, method=method), timeout=10) as response:
            return _Response(response.read())
    except HTTPError as error:
        return _Response(error.read())
    except URLError as error:
        raise _ConnectionError(str(error)) from error


class _RequestsCompatibility:
    exceptions = SimpleNamespace(ConnectionError=_ConnectionError)

    @staticmethod
    def get(url, params=None):
        return _request("GET", url, params=params)

    @staticmethod
    def post(url, json=None):
        return _request("POST", url, json=json)

    @staticmethod
    def put(url, json=None):
        return _request("PUT", url, json=json)

    @staticmethod
    def delete(url):
        return _request("DELETE", url)


json_module = json
requests = _RequestsCompatibility()

st.set_page_config(
    page_title="Pet Adoption Management System",
    layout="wide"
)

BASE_URL = "https://pet-adoption21.onrender.com"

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

# Dashboard
if menu == "Dashboard":
    st.title("🐾 Pet Adoption Management System")
    st.write("Welcome to the Pet Adoption Management System")

    try:
        response = requests.get(f"{BASE_URL}/pets")
        pets = response.json()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Pets", len(pets))
        col2.metric("Available", sum(
            p["adoption_status"] == "Available" for p in pets
        ))
        col3.metric("Adopted", sum(
            p["adoption_status"] == "Adopted" for p in pets
        ))

        col4, col5 = st.columns(2)

        col4.metric("Under Treatment", sum(
            p["adoption_status"] == "Under Treatment" for p in pets
        ))
        col5.metric("Vaccinated", sum(
            p["vaccination_status"] == "Vaccinated" for p in pets
        ))

    except requests.exceptions.ConnectionError:
        st.error("Backend is not running.")

# View all pets
elif menu == "View All Pets":
    st.title("View All Pets")

    if st.button("Load Pets"):
        try:
            response = requests.get(f"{BASE_URL}/pets")
            pets = response.json()

            if pets:
                st.dataframe(pets)
            else:
                st.warning("No pets found.")

        except requests.exceptions.ConnectionError:
            st.error("Backend is not running.")

# Search and filter
elif menu == "Search and Filter Pets":
    st.title("Search and Filter Pets")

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

        try:
            response = requests.get(
                f"{BASE_URL}/pets/filter", params=params
            )

            if response.json():
                st.dataframe(response.json())
            else:
                st.warning("No matching pets found.")

        except requests.exceptions.ConnectionError:
            st.error("Backend is not running.")

# View pet details
elif menu == "View Pet Details":
    st.title("View Pet Details")

    pet_id = st.number_input("Enter Pet ID", min_value=1, step=1)

    if st.button("View Details"):
        try:
            response = requests.get(f"{BASE_URL}/pets/{pet_id}")
            pet = response.json()

            if "message" in pet:
                st.error(pet["message"])
            else:
                st.json(pet)

        except requests.exceptions.ConnectionError:
            st.error("Backend is not running.")

# Add new pet
elif menu == "Add New Pet":
    st.title("Add New Pet")

    with st.form("add_pet"):
        pet_name = st.text_input("Pet Name")
        animal_type = st.selectbox(
            "Animal Type",
            ["Dog", "Cat", "Rabbit", "Bird", "Other"]
        )
        breed = st.text_input("Breed")
        age = st.number_input("Age", min_value=0, step=1)
        gender = st.selectbox("Gender", ["Male", "Female"])
        color = st.text_input("Color")
        weight = st.number_input("Weight (kg)", min_value=0.01)
        vaccination = st.selectbox(
            "Vaccination Status",
            ["Vaccinated", "Not Vaccinated"]
        )
        shelter = st.text_input("Shelter Name")
        arrival = st.date_input("Arrival Date")
        status = st.selectbox(
            "Adoption Status",
            ["Available", "Adopted", "Under Treatment"]
        )

        submit = st.form_submit_button("Add Pet")

    if submit:
        if not all([pet_name.strip(), breed.strip(),
                    color.strip(), shelter.strip()]):
            st.error("Please fill all fields.")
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

            try:
                response = requests.post(
                    f"{BASE_URL}/pets", json=pet
                )
                st.write(response.json())

            except requests.exceptions.ConnectionError:
                st.error("Backend is not running.")

# Update pet
elif menu == "Update Pet":
    st.title("Update Pet")

    pet_id = st.number_input("Enter Pet ID", min_value=1, step=1)

    try:
        response = requests.get(f"{BASE_URL}/pets/{pet_id}")
        pet = response.json()

        if "message" in pet:
            st.error(pet["message"])
        else:
            st.write("Existing Pet Details")
            st.json(pet)

            with st.form(f"update_{pet_id}"):
                name = st.text_input("Pet Name", pet["pet_name"])
                breed = st.text_input("Breed", pet["breed"])
                age = st.number_input(
                    "Age", min_value=0, value=int(pet["age"])
                )
                status = st.selectbox(
                    "Adoption Status",
                    ["Available", "Adopted", "Under Treatment"],
                    index=["Available", "Adopted", "Under Treatment"]
                    .index(pet["adoption_status"])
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
                        f"{BASE_URL}/pets/{pet_id}", json=pet
                    )
                    st.write(response.json())

    except requests.exceptions.ConnectionError:
        st.error("Backend is not running.")

# Delete pet
elif menu == "Delete Pet":
    st.title("Delete Pet")

    pet_id = st.number_input("Enter Pet ID", min_value=1, step=1)

    try:
        response = requests.get(f"{BASE_URL}/pets/{pet_id}")
        pet = response.json()

        if "message" in pet:
            st.error(pet["message"])
        else:
            st.json(pet)
            confirm = st.checkbox("Confirm deletion")

            if st.button("Delete Pet"):
                if confirm:
                    response = requests.delete(
                        f"{BASE_URL}/pets/{pet_id}"
                    )
                    st.write(response.json())
                else:
                    st.warning("Please confirm deletion.")

    except requests.exceptions.ConnectionError:
        st.error("Backend is not running.")