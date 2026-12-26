

from fastapi import FastAPI, Body, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import uuid

app = FastAPI(
    title="Pet Adoption Management System"
)

# CREATE UPLOADS FOLDER
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

app.mount(
    "/uploads",
    StaticFiles(directory=UPLOAD_DIR),
    name="uploads"
)

# PET DETAILS
pets = [
    {
        "id": 1,
        "pet_name": "Boomer",
        "animal_type": "Dog",
        "breed": "Golden Retriever",
        "age": 3,
        "gender": "Male",
        "color": "Golden",
        "weight": 5,
        "vaccination_status": "Vaccinated",
        "shelter_name": "Happy Paws Shelter",
        "arrival_date": "2026-12-01",
        "adoption_status": "Available",
        "image_url": None
    },
    {
        "id": 2,
        "pet_name": "Misty",
        "animal_type": "Cat",
        "breed": "Persian",
        "age": 2,
        "gender": "Female",
        "color": "White",
        "weight": 2,
        "vaccination_status": "Vaccinated",
        "shelter_name": "Happy Paws Shelter",
        "arrival_date": "2026-12-01",
        "adoption_status": "Available",
        "image_url": None
    }
]

# ADOPTION APPLICATIONS
adoptions = []


# HOME API
@app.get("/")
def home():
    return {
        "message": "Welcome to Pet Adoption Management System"
    }


# GET ALL PETS
@app.get("/pets")
def get_all_pets():
    return pets


# GET PET BY ID
@app.get("/pets/{pet_id}")
def get_pet(pet_id: int):

    for pet in pets:
        if pet["id"] == pet_id:
            return pet

    raise HTTPException(
        status_code=404,
        detail="Pet not found"
    )


# SEARCH AND FILTER PETS
@app.get("/pets/filter")
def filter_pets(
    animal_type: str = None,
    adoption_status: str = None
):

    result = []

    for pet in pets:

        if animal_type and pet["animal_type"].lower() != animal_type.lower():
            continue

        if adoption_status and pet["adoption_status"].lower() != adoption_status.lower():
            continue

        result.append(pet)

    return result


# ADD NEW PET
@app.post("/pets")
def add_pet(pet: dict = Body(...)):

    new_id = max(
        (p["id"] for p in pets),
        default=0
    ) + 1

    pet["id"] = new_id
    pet.setdefault("image_url", None)

    pets.append(pet)

    return {
        "message": "Pet added successfully",
        "pet": pet
    }


# UPDATE PET
@app.put("/pets/{pet_id}")
def update_pet(
    pet_id: int,
    updated_pet: dict = Body(...)
):

    for pet in pets:

        if pet["id"] == pet_id:

            pet.update(updated_pet)
            pet["id"] = pet_id

            return {
                "message": "Pet updated successfully",
                "pet": pet
            }

    raise HTTPException(
        status_code=404,
        detail="Pet not found"
    )


# UPLOAD PET IMAGE
@app.post("/pets/{pet_id}/image")
async def upload_pet_image(
    pet_id: int,
    file: UploadFile = File(...)
):

    pet = next(
        (p for p in pets if p["id"] == pet_id),
        None
    )

    if pet is None:
        raise HTTPException(
            status_code=404,
            detail="Pet not found"
        )

    allowed_types = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp"
    }

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are allowed"
        )

    contents = await file.read()

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="Empty image file"
        )

    if len(contents) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="Image must be smaller than 5 MB"
        )

    filename = (
        f"{uuid.uuid4().hex}"
        f"{allowed_types[file.content_type]}"
    )

    file_path = UPLOAD_DIR / filename
    file_path.write_bytes(contents)

    pet["image_url"] = f"/uploads/{filename}"

    return {
        "message": "Pet picture uploaded successfully",
        "image_url": pet["image_url"],
        "pet": pet
    }


# SUBMIT ADOPTION APPLICATION
@app.post("/adoptions")
def submit_adoption(data: dict = Body(...)):

    required = ["name", "email", "phone", "pet_name"]

    for field in required:
        if not data.get(field):
            raise HTTPException(
                status_code=400,
                detail=f"{field} is required"
            )

    pet = next(
        (p for p in pets if p["pet_name"].lower() == data["pet_name"].lower()),
        None
    )

    if pet is None:
        raise HTTPException(
            status_code=404,
            detail="Pet not found"
        )

    if pet["adoption_status"].lower() != "available":
        raise HTTPException(
            status_code=400,
            detail="Pet is not available"
        )

    application = {
        "id": len(adoptions) + 1,
        **data
    }

    adoptions.append(application)

    pet["adoption_status"] = "Adopted"

    return {
        "message": "Adoption application submitted successfully",
        "application": application
    }


# VIEW ADOPTION APPLICATIONS
@app.get("/adoptions")
def get_adoptions():
    return adoptions


# DELETE PET
@app.delete("/pets/{pet_id}")
def delete_pet(pet_id: int):

    for pet in pets:

        if pet["id"] == pet_id:

            if pet.get("image_url"):

                filename = pet["image_url"].split("/")[-1]
                image_path = UPLOAD_DIR / filename

                if image_path.exists():
                    image_path.unlink()

            pets.remove(pet)

            return {
                "message": "Pet deleted successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Pet not found"
    )
