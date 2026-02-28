from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/meals")
def get_meals():
    return [
        {"id": 1, "item": "5 Sandwiches", "loc": "Hoboken Shelter", "dist": "0.4 mi"},
        {"id": 2, "item": "Canned Soup", "loc": "Jersey City Pantry", "dist": "1.2 mi"}
    ]

@app.post("/donate")
def donate_food():
    # Simulated AI logic
    return {"item": "Bag of Apples", "status": "Matched with Shelter A"}

