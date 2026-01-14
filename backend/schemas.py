from pydantic import BaseModel

# -------- User --------
class UserRegister(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

# -------- Vote --------
class VoteRequest(BaseModel):
    user_id: int
    candidate_id: int

# -------- Candidate --------
class CandidateCreate(BaseModel):
    name: str
    party: str

# -------- Admin --------
class AdminLogin(BaseModel):
    username: str
    password: str
