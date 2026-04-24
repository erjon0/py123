from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


# User Models
class UserBase(BaseModel):
    username: str
    email: str


class UserCreate(UserBase):
    password: str
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class User(UserBase):
    id: int
    full_name: Optional[str] = None
    created_at: Optional[str] = None
    is_admin: int = 0


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    is_admin: int = 0


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# School Models
class SchoolBase(BaseModel):
    name: str
    country: str
    city: Optional[str] = None
    world_rank: int
    national_rank: Optional[int] = None
    quality_of_education: Optional[float] = None
    alumni_employment: Optional[float] = None
    quality_of_faculty: Optional[float] = None
    publications: Optional[float] = None
    influence: Optional[float] = None
    citations: Optional[float] = None
    patents: Optional[float] = None
    overall_score: Optional[float] = None
    year: int = 2024
    website: Optional[str] = None
    logo_url: Optional[str] = None


class SchoolCreate(SchoolBase):
    pass


class SchoolUpdate(BaseModel):
    name: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    world_rank: Optional[int] = None
    national_rank: Optional[int] = None
    quality_of_education: Optional[float] = None
    alumni_employment: Optional[float] = None
    quality_of_faculty: Optional[float] = None
    publications: Optional[float] = None
    influence: Optional[float] = None
    citations: Optional[float] = None
    patents: Optional[float] = None
    overall_score: Optional[float] = None
    year: Optional[int] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None


class School(SchoolBase):
    id: int
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class SchoolWithFavorite(School):
    is_favorite: bool = False


# Favorite Models
class FavoriteCreate(BaseModel):
    school_id: int


class Favorite(BaseModel):
    id: int
    user_id: int
    school_id: int
    created_at: Optional[str] = None


# Review Models
class ReviewCreate(BaseModel):
    school_id: int
    rating: int
    review_text: Optional[str] = None


class Review(BaseModel):
    id: int
    user_id: int
    school_id: int
    rating: int
    review_text: Optional[str] = None
    created_at: Optional[str] = None


class ReviewWithUser(Review):
    username: Optional[str] = None


# Statistics Models
class SchoolStats(BaseModel):
    total_schools: int
    countries: int
    avg_score: float
    top_country: str


class CountryStats(BaseModel):
    country: str
    count: int
    avg_score: float
