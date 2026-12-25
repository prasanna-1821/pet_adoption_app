
from fastapi import FastAPI, Body, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import uuid

app = FastAPI(
    title="Pet Adoption Management System"
)

# Create uploads folder
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Serve uploaded pictures
app.mount(
    "/uploads",
    StaticFiles(directory=UPLOAD_DIR),
    name="uploads"
)


# Pet details
pets = [
    {
        "id": 1,
        "pet_name": "Bruno",
        "animal_type": "Dog",
        "breed": "Labrador",
        "age": 2,
        "gender": "Male",
        "color": "Golden",
        "weight": 25,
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
        "age": 3,
        "gender": "Female",
        "color": "White",
        "weight": 4.2,
        "vaccination_status": "Vaccinated",
        "shelter_name": "Happy Paws Shelter",
        "arrival_date": "2026-10-18",
        "adoption_status": "Adopted",
        "image_url": None
    }
]


# Home API
@app.get("/")
def home():
    return {
        "message": "Welcome to Pet Adoption Management System"
    }


# Get all pets
@app.get("/pets")
def get_all_pets():
    return pets


# Get pet by ID
@app.get("/pets/{pet_id}")
def get_pet(pet_id: int):
    for pet in pets:
        if pet["id"] == pet_id:
            return pet

    raise HTTPException(
        status_code=404,
        detail="Pet not found"
    )


# Search and filter pets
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


# Add a new pet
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


# Update an existing pet
@app.put("/pets/{pet_id}")
def update_pet(pet_id: int, updated_pet: dict = Body(...)):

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


# Upload pet picture
@app.post("/pets/{pet_id}/image")
async def upload_pet_image(
    pet_id: int,
    file: UploadFile = File(...)
):

    # Find pet
    pet = next(
        (p for p in pets if p["id"] == pet_id),
        None
    )

    if pet is None:
        raise HTTPException(
            status_code=404,
            detail="Pet not found"
        )

    # Allowed image formats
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

    # Read image
    contents = await file.read()

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="Empty image file"
        )

    # Maximum 5 MB
    if len(contents) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="Image must be smaller than 5 MB"
        )

    # Generate unique filenamess
    filename = f"{uuid.uuid4().hex}{allowed_types[file.content_type]}"

    # Save image
    file_path = UPLOAD_DIR / filename
    file_path.write_bytes(contents)

    # Save image URL in pet details
    pet["image_url"] = f"/uploads/{filename}"

    return {
        "message": "Pet picture uploaded successfully",
        "image_url": pet["image_url"],
        "pet": pet
    }


# Delete a pet
@app.delete("/pets/{pet_id}")
def delete_pet(pet_id: int):

    for pet in pets:

        if pet["id"] == pet_id:

            # Delete associated image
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
