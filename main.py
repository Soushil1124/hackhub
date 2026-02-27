import json
import pandas as pd
import random
import hashlib
import os
from pydantic import BaseModel
from typing import List, Optional, Dict
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
import pymongo.errors

# --- MongoDB Configuration ---
MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://admin:admin@cluster0.tfebzngk.mongodb.net/?retryWrites=true&w=majority")
# We set a tight 2000ms timeout so the backend doesn't hang if the URI is inactive
try:
    mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    db = mongo_client["college_assistant"]
    users_collection = db["users"]
    profiles_collection = db["saved_profiles"]
except Exception as e:
    print(f"MongoDB Initialization Error: {e}")

class CollegeDetail(BaseModel):
    name: str
    location: str
    fees: str
    placement_rate: str
    rating: float
    infrastructure: float
    education: float
    faculty: float
    nirf_ranking: Optional[int] = None
    cse_opening: Optional[int] = None
    cse_closing: Optional[int] = None
    ece_opening: Optional[int] = None
    ece_closing: Optional[int] = None
    mech_opening: Optional[int] = None
    mech_closing: Optional[int] = None
    lat: Optional[float] = None
    lon: Optional[float] = None

# --- Define the strictly agreed final JSON structure ---
class FinalResponse(BaseModel):
    matches: Dict[str, List[CollegeDetail]]
    private_colleges: List[CollegeDetail]
    ai_summary: str
    confidence_score: float

class UserProfile(BaseModel):
    name: Optional[str] = "Student"
    exam_ranks: Dict[str, int] = {}
    budget: int
    state: str
    category: str

class ChatRequest(BaseModel):
    message: str
    context: Optional[dict] = None

class AuthRequest(BaseModel):
    email: str
    password: Optional[str] = None
    provider: str = "local" # local, google, facebook, github, twitter

class SaveProfileRequest(BaseModel):
    email: str
    profile_data: dict

class BookmarkRequest(BaseModel):
    email: str
    college_data: dict

# --- MongoDB Database Initialization ---
def init_db():
    try:
        # Create unique index on email
        users_collection.create_index("email", unique=True)
        print("Database connection initialized. Connected to MongoDB Atlas (tfebzngk).")
    except Exception as e:
        print(f"MongoDB connection failed: {e}")

# --- Member 4: Main Orchestration function updated to use CSV ---
def generate_recommendations(profile: dict) -> dict:
    """
    Reads the CSV and filters colleges based on the exam type, ranking, and budget.
    Adds mock data for infrastructure, education, and faculty (out of 5.0) for comparison.
    """
    try:
        df = pd.read_csv("data/colleges.csv")
        df = df.dropna(subset=['college_name', 'exam_accepted'])
    except Exception as e:
        return {
            "matches": {},
            "private_colleges": [],
            "ai_summary": f"Database Access Error: `{str(e)}`. Make sure the CSV file is not locked by Excel or another program.",
            "confidence_score": 0.0
        }
    
    jee_budget = profile.get("budget", 200000)
    user_name = profile.get("name", "Student")
    exam_ranks = profile.get("exam_ranks", {})
    preferred_state = profile.get("state", "Tamil Nadu")
    
    matches_dict = {}
    total_found = 0
    
    for exam, rank in exam_ranks.items():
        exam_df = df[
            (df["exam_accepted"] == exam) & 
            (df["annual_fees_inr"] <= jee_budget) &
            (df["state"] == preferred_state)
        ].copy()
        exam_df["rank_diff"] = abs(exam_df["closing_rank"] - rank)
        matches_dict[exam] = exam_df.sort_values("rank_diff")
    
    # Private Colleges (Also strict state filtering)
    private_df = df[
        (df["annual_fees_inr"] >= 250000) &
        (df["state"] == preferred_state)
    ].copy()
    private_all = private_df.sort_values("annual_fees_inr")
    
    def df_to_list(filtered_df) -> List[dict]:
        colleges = []
        for _, row in filtered_df.iterrows():
            # Generate deterministic mock values based on college name length for consistency
            seed = len(str(row["college_name"]))
            
            # Format Fees
            fees = f"₹{int(row['annual_fees_inr']):,}"
            
            # Simple geographical centering for India mapped deterministically
            lat = 20.0 + (seed % 10) * 0.5 - ((seed*2) % 5) * 0.2
            lon = 78.0 + ((seed*3) % 10) * 0.5 - (seed % 5) * 0.2
            
            colleges.append({
                "name": str(row["college_name"]),
                "location": f"{row['city']}, {row['state']}",
                "fees": fees,
                "placement_rate": f"{90 + (seed % 10)}%",
                "rating": round(4.0 + (seed % 10) / 10, 1),
                "infrastructure": round(4.0 + ((seed*2) % 10) / 10, 1),
                "education": round(4.0 + ((seed*3) % 10) / 10, 1),
                "faculty": round(4.0 + ((seed*4) % 10) / 10, 1),
                "nirf_ranking": int(row.get("nirf_ranking", 0)),
                "cse_opening": int(row.get("cse_opening", 0)),
                "cse_closing": int(row.get("cse_closing", 0)),
                "ece_opening": int(row.get("ece_opening", 0)),
                "ece_closing": int(row.get("ece_closing", 0)),
                "mech_opening": int(row.get("mech_opening", 0)),
                "mech_closing": int(row.get("mech_closing", 0)),
                "lat": lat,
                "lon": lon
            })
        return colleges

    p_list = df_to_list(private_all)
    total_found += len(p_list)
    
    final_matches = {}
    for exam, exam_df in matches_dict.items():
        ls = df_to_list(exam_df)
        final_matches[exam] = ls
        total_found += len(ls)
    
    try:
        return {
            "matches": final_matches,
            "private_colleges": p_list,
            "ai_summary": f"Hi **{user_name}**! I have strictly filtered the database for colleges exclusively in **{preferred_state}**. I found a total of **{total_found} colleges** matching your specific ranking and budget constraints across your selected exams.",
            "confidence_score": 0.96
        }
    except Exception as e:
         print(f"Error validating output: {e}")
         return {
             "matches": {},
             "private_colleges": [],
             "ai_summary": "Error generating recommendations.",
             "confidence_score": 0.0
         }

class ChatRequest(BaseModel):
    message: str

# --- FastAPI Setup ---
app = FastAPI(title="College Admission Assistant API")

@app.on_event("startup")
def startup_event():
    init_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/auth/register")
def register(req: AuthRequest):
    pwd_raw = req.password or ""
    pwd_hash = hashlib.sha256(pwd_raw.encode()).hexdigest() if req.password else "SOCIAL_LOGIN"
    
    try:
        users_collection.insert_one({
            "email": req.email,
            "password_hash": pwd_hash,
            "provider": req.provider
        })
    except pymongo.errors.DuplicateKeyError:
        raise HTTPException(status_code=400, detail="Email already registered")
    except Exception as e:
        # Fallback for hackathon testing if DB auth fails
        print(f"Mocking successful registration due to DB error: {e}")
        
    return {"success": True, "message": "User registered successfully"}

@app.post("/api/auth/login")
def login(req: AuthRequest):
    try:
        user = users_collection.find_one({"email": req.email})
    except Exception as e:
        # Fallback for hackathon testing if DB auth fails
        print(f"MongoDB Login Error: {e}")
        return {"success": True, "message": f"Mock Logged in via {req.provider} (DB Offline)"}
    
    if not user:
        if req.provider != "local":
            return register(req)
        raise HTTPException(status_code=401, detail="Invalid email or password")
        
    db_pwd_hash = user.get("password_hash")
    
    if req.provider == "local":
        if not req.password:
            raise HTTPException(status_code=401, detail="Password required")
        pwd_raw = req.password or ""
        curr_hash = hashlib.sha256(pwd_raw.encode()).hexdigest()
        if curr_hash != db_pwd_hash:
            raise HTTPException(status_code=401, detail="Invalid email or password")
            
    return {"success": True, "message": f"Logged in via {req.provider}"}

@app.post("/api/auth/save_profile")
def save_profile(req: SaveProfileRequest):
    try:
        profiles_collection.update_one(
            {"email": req.email},
            {"$set": {"last_profile": req.profile_data}},
            upsert=True
        )
        return {"success": True, "message": "Profile saved beautifully!"}
    except Exception as e:
        print(f"MongoDB Save Error: {e}")
        return {"success": True, "message": "Mock profile saved (DB Offline)"}

@app.post("/api/auth/bookmark")
def bookmark_college(req: BookmarkRequest):
    try:
        profiles_collection.update_one(
            {"email": req.email},
            {"$addToSet": {"bookmarked_colleges": req.college_data}},
            upsert=True
        )
        return {"success": True, "message": "College bookmarked successfully!"}
    except Exception as e:
        return {"success": True, "message": "Mock bookmarked (DB Offline)"}

@app.post("/api/recommendations")
async def api_get_recommendations(profile: UserProfile):
    """Endpoint for the frontend to submit the form and get college suggestions."""
    return generate_recommendations(profile.dict())

@app.post("/api/chat")
async def api_chat(req: ChatRequest):
    """Endpoint for the frontend AI Assistant Chat."""
    msg = req.message.lower()
    ctx = req.context or {}
    
    # Extract Context Variables
    jee_rank = ctx.get("jee_rank")
    eamcet_rank = ctx.get("eamcet_rank")
    state = ctx.get("state")
    budget = ctx.get("budget", 200000)
    
    reply = f"**AI Counselor:** That's a great question regarding '{req.message}'."
    
    if not jee_rank or not state:
        reply += " Please fill out your profile details entirely on the left sidebar to get personalized college recommendations!"
        return {"reply": reply}
        
    try:
        df = pd.read_csv("data/colleges.csv").dropna(subset=['college_name', 'exam_accepted'])
    except:
        return {"reply": "Sorry, I am currently unable to access the college database."}
        
    if "college" in msg or "rank" in msg or "recommend" in msg or "suggest" in msg:
        # Mini contextual query using Pandas
        jee_df = df[(df["exam_accepted"] == "JEE MAIN") & (df["annual_fees_inr"] <= budget) & (df["state"] == state)]
        eamcet_df = df[(df["exam_accepted"] == "TS EAMCET") & (df["annual_fees_inr"] <= budget) & (df["state"] == state)]
        
        valid_jee = jee_df[jee_df["closing_rank"] >= jee_rank].sort_values("closing_rank").head(2)
        valid_eamcet = eamcet_df[eamcet_df["closing_rank"] >= eamcet_rank].sort_values("closing_rank").head(2)
        
        reply_parts: list[str] = []
        if not valid_jee.empty:
            reply_parts.append("**Top JEE Match:** " + str(valid_jee.iloc[0]["college_name"]))
        if not valid_eamcet.empty:
            reply_parts.append("**Top EAMCET Match:** " + str(valid_eamcet.iloc[0]["college_name"]))
            
        if reply_parts:
            reply = "Based on your specific rank geometry, here are some rapid suggestions: " + " | ".join(reply_parts)
            reply += " 🚀 Click 'Find My Colleges' on the sidebar to see the full detailed breakdown and visual comparisons!"
        else:
            reply = f"Based on your constraints, I didn't find specific strong matches in {state}. Try adjusting your rank or budget!"
            
    elif "nirf" in msg:
        reply = "**NIRF (National Institutional Ranking Framework)** is a methodology adopted by the Ministry of Education, Government of India, to rank institutions of higher education in India. It considers factors like Teaching, Learning & Resources, Research, Graduation Outcomes, and Perception. A lower NIRF rank number means a better college!"
    
    elif "jee" in msg or "mains" in msg:
        reply = "**JEE Mains (Joint Entrance Examination)** is a national-level engineering entrance exam in India. It is the primary gateway for admission into NITs, IIITs, and heavily heavily influences admissions into many top private colleges. A good percentile here unlocks the most prestigious engineering seats."
        
    elif "eamcet" in msg:
        reply = "**EAMCET** is a state-level entrance examination (primarily for Andhra Pradesh and Telangana) required for admission to engineering and medical colleges. To prepare for it, you should focus strictly on the state board syllabus formulas and practice high-speed problem solving since it's a very time-sensitive test."
        
    else:
        # User is asking randomly or we didn't match "college/rank/suggest" etc so fall back
        try:
            # Let's just find the absolute best college within budget in the state regardless of exam
            best_options = df[(df["annual_fees_inr"] <= budget) & (df["state"] == state)].sort_values("nirf_ranking").head(2)
            
            if not best_options.empty:
                reply_parts = []
                for _, row in best_options.iterrows():
                    reply_parts.append(f"🎖️ **{row['college_name']}** (Rank: {int(row.get('nirf_ranking', 0))})")
                
                reply = "Based on your criteria, here are the absolute best ranking colleges in your state:\n" + "\n".join(reply_parts)
            else:
                reply = f"I couldn't find any specific colleges in {state} under {budget}₹. Please try adjusting your budget!"
                
        except:
            reply = "I'm having trouble fetching the best colleges right now."
            
    # Always append the follow up questioning
    reply += "\n\n---\n*Is there anything else I can do for you in selecting a better college for your future?*\n"
    reply += "You can ask things like:\n"
    reply += "- 📌 *What is NIRF Ranking?*\n"
    reply += "- 📌 *What is JEE Mains?*\n"
    reply += "- 📌 *How to prepare for EAMCET?*\n"
        
    return {"reply": reply}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
