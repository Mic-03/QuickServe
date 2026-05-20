from fastapi import FastAPI, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel
from bson import ObjectId
from bson.errors import InvalidId
import os

app = FastAPI(title="Menu Service")

# =========================================================
# DATABASE
# =========================================================

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://root:password@db-mongo:27017/?authSource=admin"
)

client = AsyncIOMotorClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client["kantin_menu"]

# =========================================================
# STARTUP CHECK
# =========================================================

@app.on_event("startup")
async def startup_db():
    try:
        await client.admin.command("ping")
        print("✅ MongoDB Connected")

    except Exception as e:
        print("❌ MongoDB Connection Error")
        print(e)

# =========================================================
# MODEL
# =========================================================

class MenuItem(BaseModel):
    name: str
    description: str
    price: float
    category: str
    available: bool = True

# =========================================================
# HELPER
# =========================================================

def serialize(item):
    item["id"] = str(item["_id"])
    del item["_id"]
    return item

# =========================================================
# ROUTES
# =========================================================

@app.get("/api/menus")
async def get_all():
    try:
        items = await db.menus.find().to_list(length=100)
        return [serialize(i) for i in items]

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/menus/{id}")
async def get_one(id: str):
    try:
        item = await db.menus.find_one({
            "_id": ObjectId(id)
        })

        if not item:
            raise HTTPException(
                status_code=404,
                detail="Menu not found"
            )

        return serialize(item)

    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid ID"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.post("/api/menus", status_code=201)
async def create(item: MenuItem):
    try:
        print("POST RECEIVED")
        print(item)

        result = await db.menus.insert_one(
            item.model_dump()
        )

        created = await db.menus.find_one({
            "_id": result.inserted_id
        })

        return serialize(created)

    except Exception as e:
        print("CREATE ERROR:", e)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.put("/api/menus/{id}")
async def update(id: str, item: MenuItem):
    try:
        result = await db.menus.update_one(
            {"_id": ObjectId(id)},
            {"$set": item.model_dump()}
        )

        if result.matched_count == 0:
            raise HTTPException(
                status_code=404,
                detail="Menu not found"
            )

        updated = await db.menus.find_one({
            "_id": ObjectId(id)
        })

        return serialize(updated)

    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid ID"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.delete("/api/menus/{id}")
async def delete(id: str):
    try:
        result = await db.menus.delete_one({
            "_id": ObjectId(id)
        })

        if result.deleted_count == 0:
            raise HTTPException(
                status_code=404,
                detail="Menu not found"
            )

        return {
            "message": "Deleted"
        }

    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid ID"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.get("/health")
async def health():
    return {
        "status": "Menu Service OK"
    }