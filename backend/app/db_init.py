from pymongo import ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError, OperationFailure
import logging


logger = logging.getLogger(__name__)


USER_VALIDATOR = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["id", "email", "full_name", "hashed_password"],
        "properties": {
            "id": {"bsonType": "string"},
            "email": {"bsonType": "string"},
            "full_name": {"bsonType": "string"},
            "hashed_password": {"bsonType": "string"},
        },
        "additionalProperties": True,
    }
}

MEAL_VALIDATOR = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["id", "user_id", "food_name", "calories", "timestamp"],
        "properties": {
            "id": {"bsonType": "string"},
            "user_id": {"bsonType": "string"},
            "food_name": {"bsonType": "string"},
            "calories": {"bsonType": ["double", "int", "long", "decimal"]},
            "estimated_grams": {"bsonType": ["double", "int", "long", "decimal", "null"]},
            "protein": {"bsonType": ["double", "int", "long", "decimal"]},
            "carbs": {"bsonType": ["double", "int", "long", "decimal"]},
            "fats": {"bsonType": ["double", "int", "long", "decimal"]},
            "ai_confidence": {"bsonType": ["double", "int", "long", "decimal", "null"]},
            "model_version": {"bsonType": ["string", "null"]},
            "status": {"bsonType": ["string", "null"]},
            "corrected_at": {"bsonType": ["date", "null"]},
            "timestamp": {"bsonType": "date"},
        },
        "additionalProperties": True,
    }
}


async def _apply_validator(db, collection_name: str, validator: dict) -> None:
    collections = await db.list_collection_names()
    if collection_name not in collections:
        try:
            await db.create_collection(
                collection_name,
                validator=validator,
                validationLevel="moderate",
                validationAction="error",
            )
        except OperationFailure as exc:
            logger.warning(
                "Could not create %s with validator (%s). Creating without validator.",
                collection_name,
                exc,
            )
            await db.create_collection(collection_name)
        return

    try:
        await db.command(
            {
                "collMod": collection_name,
                "validator": validator,
                "validationLevel": "moderate",
                "validationAction": "error",
            }
        )
    except OperationFailure as exc:
        # Managed Mongo tiers can reject collMod; indexes still get applied.
        logger.warning("Skipping validator update for %s: %s", collection_name, exc)


async def setup_database_hardening(db) -> None:
    await _apply_validator(db, "users", USER_VALIDATOR)
    await _apply_validator(db, "meals", MEAL_VALIDATOR)

    try:
        await db.users.create_index([("email", ASCENDING)], unique=True, name="uq_users_email")
    except (DuplicateKeyError, OperationFailure) as exc:
        logger.warning("Skipping unique index uq_users_email due to existing conflicts: %s", exc)

    try:
        await db.meals.create_index(
            [("user_id", ASCENDING), ("timestamp", DESCENDING)],
            name="ix_meals_user_timestamp",
        )
        await db.meals.create_index([("timestamp", DESCENDING)], name="ix_meals_timestamp")
    except OperationFailure as exc:
        logger.warning("Skipping one or more meal indexes due to DB restriction: %s", exc)
