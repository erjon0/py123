from fastapi import FastAPI, HTTPException, Depends, status, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import uvicorn

from database import get_db_connection, create_database
from models import (
    UserCreate, UserLogin, UserResponse, TokenResponse,
    School, SchoolCreate, SchoolUpdate, SchoolWithFavorite,
    FavoriteCreate, Favorite, ReviewCreate, Review, ReviewWithUser,
    SchoolStats, CountryStats
)
from auth import (
    hash_password, verify_password, create_session_token,
    get_current_user, get_optional_user, invalidate_session
)

# Initialize FastAPI app
app = FastAPI(
    title="Top Schools API",
    description="API for Top 100 World Universities Dashboard",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== AUTH ROUTES ====================

@app.post("/api/auth/register", response_model=TokenResponse, tags=["Authentication"])
async def register(user: UserCreate):
    """Register a new user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if username or email already exists
    cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", 
                   (user.username, user.email))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    # Create user
    password_hash = hash_password(user.password)
    cursor.execute(
        "INSERT INTO users (username, email, password_hash, full_name) VALUES (?, ?, ?, ?)",
        (user.username, user.email, password_hash, user.full_name)
    )
    conn.commit()
    user_id = cursor.lastrowid
    
    # Get created user
    cursor.execute("SELECT id, username, email, full_name, is_admin FROM users WHERE id = ?", (user_id,))
    new_user = cursor.fetchone()
    conn.close()
    
    # Create session token
    token = create_session_token(user_id, user.username)
    
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=new_user['id'],
            username=new_user['username'],
            email=new_user['email'],
            full_name=new_user['full_name'],
            is_admin=new_user['is_admin']
        )
    )


@app.post("/api/auth/login", response_model=TokenResponse, tags=["Authentication"])
async def login(user: UserLogin):
    """Login with username and password"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT id, username, email, password_hash, full_name, is_admin FROM users WHERE username = ?",
        (user.username,)
    )
    db_user = cursor.fetchone()
    conn.close()
    
    if not db_user or not verify_password(user.password, db_user['password_hash']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # Create session token
    token = create_session_token(db_user['id'], db_user['username'])
    
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=db_user['id'],
            username=db_user['username'],
            email=db_user['email'],
            full_name=db_user['full_name'],
            is_admin=db_user['is_admin']
        )
    )


@app.post("/api/auth/logout", tags=["Authentication"])
async def logout(current_user: dict = Depends(get_current_user)):
    """Logout and invalidate session"""
    return {"message": "Logged out successfully"}


@app.get("/api/auth/me", response_model=UserResponse, tags=["Authentication"])
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current user info"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, email, full_name, is_admin FROM users WHERE id = ?",
        (current_user['user_id'],)
    )
    user = cursor.fetchone()
    conn.close()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(
        id=user['id'],
        username=user['username'],
        email=user['email'],
        full_name=user['full_name'],
        is_admin=user['is_admin']
    )


# ==================== SCHOOLS ROUTES ====================

@app.get("/api/schools", response_model=List[School], tags=["Schools"])
async def get_schools(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    country: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = Query("world_rank", description="Field to sort by"),
    order: str = Query("asc", description="Sort order: asc or desc")
):
    """Get list of schools with optional filters"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM schools WHERE 1=1"
    params = []
    
    if country:
        query += " AND country = ?"
        params.append(country)
    
    if search:
        query += " AND (name LIKE ? OR city LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    
    # Validate sort_by field
    valid_sort_fields = [
        'world_rank', 'name', 'country', 'overall_score',
        'quality_of_education', 'alumni_employment', 'quality_of_faculty',
        'publications', 'influence', 'citations', 'patents'
    ]
    if sort_by not in valid_sort_fields:
        sort_by = 'world_rank'
    
    order = "DESC" if order.lower() == "desc" else "ASC"
    query += f" ORDER BY {sort_by} {order} LIMIT ? OFFSET ?"
    params.extend([limit, skip])
    
    cursor.execute(query, params)
    schools = cursor.fetchall()
    conn.close()
    
    return [School(**dict(school)) for school in schools]


@app.get("/api/schools/{school_id}", response_model=SchoolWithFavorite, tags=["Schools"])
async def get_school(school_id: int, current_user: dict = Depends(get_optional_user)):
    """Get a specific school by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM schools WHERE id = ?", (school_id,))
    school = cursor.fetchone()
    
    if not school:
        conn.close()
        raise HTTPException(status_code=404, detail="School not found")
    
    # Check if favorited by current user
    is_favorite = False
    if current_user:
        cursor.execute(
            "SELECT id FROM user_favorites WHERE user_id = ? AND school_id = ?",
            (current_user['user_id'], school_id)
        )
        is_favorite = cursor.fetchone() is not None
    
    conn.close()
    
    return SchoolWithFavorite(**dict(school), is_favorite=is_favorite)


@app.get("/api/schools/country/{country}", response_model=List[School], tags=["Schools"])
async def get_schools_by_country(country: str):
    """Get all schools from a specific country"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT * FROM schools WHERE country = ? ORDER BY national_rank",
        (country,)
    )
    schools = cursor.fetchall()
    conn.close()
    
    return [School(**dict(school)) for school in schools]


# ==================== FAVORITES ROUTES ====================

@app.get("/api/favorites", response_model=List[School], tags=["Favorites"])
async def get_favorites(current_user: dict = Depends(get_current_user)):
    """Get user's favorite schools"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT s.* FROM schools s
        JOIN user_favorites f ON s.id = f.school_id
        WHERE f.user_id = ?
        ORDER BY f.created_at DESC
    """, (current_user['user_id'],))
    
    schools = cursor.fetchall()
    conn.close()
    
    return [School(**dict(school)) for school in schools]


@app.post("/api/favorites", tags=["Favorites"])
async def add_favorite(favorite: FavoriteCreate, current_user: dict = Depends(get_current_user)):
    """Add a school to favorites"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO user_favorites (user_id, school_id) VALUES (?, ?)",
            (current_user['user_id'], favorite.school_id)
        )
        conn.commit()
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail="Already in favorites")
    
    conn.close()
    return {"message": "Added to favorites"}


@app.delete("/api/favorites/{school_id}", tags=["Favorites"])
async def remove_favorite(school_id: int, current_user: dict = Depends(get_current_user)):
    """Remove a school from favorites"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "DELETE FROM user_favorites WHERE user_id = ? AND school_id = ?",
        (current_user['user_id'], school_id)
    )
    conn.commit()
    conn.close()
    
    return {"message": "Removed from favorites"}


# ==================== REVIEWS ROUTES ====================

@app.get("/api/reviews/school/{school_id}", response_model=List[ReviewWithUser], tags=["Reviews"])
async def get_school_reviews(school_id: int):
    """Get all reviews for a school"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT r.*, u.username
        FROM user_reviews r
        JOIN users u ON r.user_id = u.id
        WHERE r.school_id = ?
        ORDER BY r.created_at DESC
    """, (school_id,))
    
    reviews = cursor.fetchall()
    conn.close()
    
    return [ReviewWithUser(**dict(review)) for review in reviews]


@app.post("/api/reviews", response_model=Review, tags=["Reviews"])
async def create_review(review: ReviewCreate, current_user: dict = Depends(get_current_user)):
    """Create a review for a school"""
    if review.rating < 1 or review.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO user_reviews (user_id, school_id, rating, review_text) VALUES (?, ?, ?, ?)",
        (current_user['user_id'], review.school_id, review.rating, review.review_text)
    )
    conn.commit()
    review_id = cursor.lastrowid
    
    cursor.execute("SELECT * FROM user_reviews WHERE id = ?", (review_id,))
    new_review = cursor.fetchone()
    conn.close()
    
    return Review(**dict(new_review))


# ==================== STATISTICS ROUTES ====================

@app.get("/api/stats", response_model=SchoolStats, tags=["Statistics"])
async def get_stats():
    """Get overall statistics"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Total schools
    cursor.execute("SELECT COUNT(*) as count FROM schools")
    total_schools = cursor.fetchone()['count']
    
    # Unique countries
    cursor.execute("SELECT COUNT(DISTINCT country) as count FROM schools")
    countries = cursor.fetchone()['count']
    
    # Average score
    cursor.execute("SELECT AVG(overall_score) as avg FROM schools")
    avg_score = cursor.fetchone()['avg'] or 0
    
    # Top country by number of schools
    cursor.execute("""
        SELECT country, COUNT(*) as count 
        FROM schools 
        GROUP BY country 
        ORDER BY count DESC 
        LIMIT 1
    """)
    top_country_result = cursor.fetchone()
    top_country = top_country_result['country'] if top_country_result else "N/A"
    
    conn.close()
    
    return SchoolStats(
        total_schools=total_schools,
        countries=countries,
        avg_score=round(avg_score, 2),
        top_country=top_country
    )


@app.get("/api/stats/countries", response_model=List[CountryStats], tags=["Statistics"])
async def get_country_stats():
    """Get statistics by country"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT country, COUNT(*) as count, AVG(overall_score) as avg_score
        FROM schools
        GROUP BY country
        ORDER BY count DESC
    """)
    
    results = cursor.fetchall()
    conn.close()
    
    return [
        CountryStats(
            country=row['country'],
            count=row['count'],
            avg_score=round(row['avg_score'], 2)
        )
        for row in results
    ]


@app.get("/api/stats/rankings", tags=["Statistics"])
async def get_ranking_distribution():
    """Get ranking distribution data for charts"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Schools by rank ranges
    cursor.execute("""
        SELECT 
            CASE 
                WHEN world_rank <= 10 THEN 'Top 10'
                WHEN world_rank <= 25 THEN '11-25'
                WHEN world_rank <= 50 THEN '26-50'
                WHEN world_rank <= 75 THEN '51-75'
                ELSE '76-100'
            END as rank_range,
            COUNT(*) as count,
            AVG(overall_score) as avg_score
        FROM schools
        GROUP BY rank_range
        ORDER BY 
            CASE rank_range
                WHEN 'Top 10' THEN 1
                WHEN '11-25' THEN 2
                WHEN '26-50' THEN 3
                WHEN '51-75' THEN 4
                ELSE 5
            END
    """)
    
    results = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in results]


# ==================== HEALTH CHECK ====================

@app.get("/api/health", tags=["System"])
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Top Schools API"}


# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    create_database()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
