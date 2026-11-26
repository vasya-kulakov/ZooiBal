from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class sex_enum(str, Enum):
    мужской = "мужской"
    женский = "женский"


class AnimalCreate(BaseModel):
    species_id: int = Field(..., description="ID of the species")
    department_id: int = Field(..., description="ID of the department where the animal is located")
    name: str = Field(..., description="Name of the animal")
    sex: sex_enum | None = Field(None, description="Sex of the animal (e.g., Male, Female)")
    birth_date: datetime = Field(..., description="Birth date of the animal")
    arrival_date: datetime = Field(..., description="Date when the animal arrived at the shelter")

class AnimalResponse(BaseModel):
    animal_id: int
    species_id: int
    department_id: int
    name: str
    sex: sex_enum | None
    birth_date: datetime
    arrival_date: datetime
    departure_date: datetime | None = Field(None, description="Date when the animal left the shelter, if applicable")

class AnimalUpdate(BaseModel):
    species_id: int | None = Field(None, description="ID of the species")
    department_id: int | None = Field(None, description="ID of the department where the animal is located")
    name: str | None = Field(None, description="Name of the animal")
    sex: sex_enum | None = Field(None, description="Sex of the animal (e.g., Male, Female)")
    birth_date: datetime | None = Field(None, description="Birth date of the animal")
    arrival_date: datetime | None = Field(None, description="Date when the animal arrived at the shelter")

class AnimalDeparture(BaseModel):
    departure_date: datetime  | None = Field(None, description="Date when the animal left the shelter")

class SpeciesResponse(BaseModel):
    species_id: int
    name: str
    latin_name: str | None = Field(None, description="Latin name of the species")
    description: str | None = Field(None, description="Description of the species")


class SpeciesCreate(BaseModel):
    name: str = Field(..., description="Name of the species")
    latin_name: str | None = Field(None, description="Latin name of the species")
    description: str | None = Field(None, description="Description of the species")


class MedicalRecordCreate(BaseModel):
    veterinarian_id: int = Field(..., description="ID of the veterinarian who created the record")
    examination_date: datetime | None = Field(None, description="Date of the medical record")
    diagnosis: str = Field(..., description="Diagnosis of the medical record")
    treatment: str = Field(..., description="Treatment prescribed in the medical record")
    notes: str | None = Field(None, description="Additional notes for the medical record")

class MedicalRecordResponse(BaseModel):
    medical_record_id: int
    animal_id: int
    animal_name: str
    species_name: str
    examination_date: datetime
    diagnosis: str
    treatment: str
    notes: str | None
    veterinarian_id: int
    veterinarian_name: str


class FeedingRecordCreate(BaseModel):
    employee_id: int = Field(..., description="ID of the employee who created the feeding record")
    feeding_time: datetime | None = Field(None, description="Date of the feeding record")
    food_description: str = Field(..., description="Type of food given to the animal")
    quantity_kg: float = Field(..., description="Quantity of food given to the animal (in kilograms)")


class FeedingRecordResponse(BaseModel):
    feeding_record_id: int
    animal_id: int
    animal_name: str
    species_name: str
    feeding_time: datetime
    food_description: str
    quantity_kg: float
    employee_id: int
    keeper_name: str