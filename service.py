from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_ratings(
    request: Request,
    db: Session,
):

    query = db.query(models.Ratings)

    ratings_all = query.all()
    ratings_all = (
        [new_data.to_dict() for new_data in ratings_all] if ratings_all else ratings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_all": ratings_all},
    }
    return res


async def get_games(
    request: Request,
    db: Session,
):

    query = db.query(models.Games)

    games_all = query.all()
    games_all = (
        [new_data.to_dict() for new_data in games_all] if games_all else games_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_all": games_all},
    }
    return res


async def get_games_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))

    games_one = query.first()

    games_one = (
        (games_one.to_dict() if hasattr(games_one, "to_dict") else vars(games_one))
        if games_one
        else games_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_one": games_one},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJkZXZhbnNoc2l0YW5pQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjEzN2Y5NmE1MTVjMjRkMzE4ZDQyOWMwNmUyOGViYjk4IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIkRldmFuc2hTaXRhbmkiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODUyMzYwMzQsICJleHBpcnlfdGltZSI6IDE3ODUyMzYwMzR9tH0WexB6YwuGJ7o0r4R-gKXwNYyxEc9ojagM-juIrrjQNZg9XRKp3viCHKbDBqXSJjkdLtrkdceyMhq3qtMfDg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_c1338a2e903e466dad6b6abedb60bd8c",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """qnuWZ0tIzsZwAmJy5uQ64STFqDDK101SFQ651_dvO54="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_user_sport_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSportPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    sport_name: str = raw_data.sport_name
    skill_level: str = raw_data.skill_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "sport_name": sport_name,
        "skill_level": skill_level,
        "created_at_dt": created_at_dt,
    }
    new_user_sport_preferences = models.UserSportPreferences(**record_to_be_added)
    db.add(new_user_sport_preferences)
    db.commit()
    db.refresh(new_user_sport_preferences)
    user_sport_preferences_inserted_record = new_user_sport_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_sport_preferences_inserted_record": user_sport_preferences_inserted_record
        },
    }
    return res


async def get_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatMessages)

    chat_messages_all = query.all()
    chat_messages_all = (
        [new_data.to_dict() for new_data in chat_messages_all]
        if chat_messages_all
        else chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_all": chat_messages_all},
    }
    return res


async def get_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    chat_messages_one = query.first()

    chat_messages_one = (
        (
            chat_messages_one.to_dict()
            if hasattr(chat_messages_one, "to_dict")
            else vars(chat_messages_one)
        )
        if chat_messages_one
        else chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_one": chat_messages_one},
    }
    return res


async def post_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatMessages,
):
    game_id: Union[int, float] = raw_data.game_id
    sender_user_id: Union[int, float] = raw_data.sender_user_id
    message: str = raw_data.message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "game_id": game_id,
        "message": message,
        "created_at_dt": created_at_dt,
        "sender_user_id": sender_user_id,
    }
    new_chat_messages = models.ChatMessages(**record_to_be_added)
    db.add(new_chat_messages)
    db.commit()
    db.refresh(new_chat_messages)
    chat_messages_inserted_record = new_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_inserted_record": chat_messages_inserted_record},
    }
    return res


async def put_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatMessagesId,
):
    id: str = raw_data.id
    game_id: Union[int, float] = raw_data.game_id
    sender_user_id: Union[int, float] = raw_data.sender_user_id
    message: str = raw_data.message
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))
    chat_messages_edited_record = query.first()

    if chat_messages_edited_record:
        for key, value in {
            "id": id,
            "game_id": game_id,
            "message": message,
            "created_at_dt": created_at_dt,
            "sender_user_id": sender_user_id,
        }.items():
            setattr(chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(chat_messages_edited_record)

        chat_messages_edited_record = (
            chat_messages_edited_record.to_dict()
            if hasattr(chat_messages_edited_record, "to_dict")
            else vars(chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_edited_record": chat_messages_edited_record},
    }
    return res


async def delete_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_messages_deleted = record_to_delete.to_dict()
    else:
        chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_deleted": chat_messages_deleted},
    }
    return res


async def get_user_sport_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.UserSportPreferences)

    user_sport_preferences_all = query.all()
    user_sport_preferences_all = (
        [new_data.to_dict() for new_data in user_sport_preferences_all]
        if user_sport_preferences_all
        else user_sport_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_sport_preferences_all": user_sport_preferences_all},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_user_sport_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSportPreferences)
    query = query.filter(and_(models.UserSportPreferences.id == id))

    user_sport_preferences_one = query.first()

    user_sport_preferences_one = (
        (
            user_sport_preferences_one.to_dict()
            if hasattr(user_sport_preferences_one, "to_dict")
            else vars(user_sport_preferences_one)
        )
        if user_sport_preferences_one
        else user_sport_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_sport_preferences_one": user_sport_preferences_one},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_game_participants(
    request: Request,
    db: Session,
):

    query = db.query(models.GameParticipants)

    game_participants_all = query.all()
    game_participants_all = (
        [new_data.to_dict() for new_data in game_participants_all]
        if game_participants_all
        else game_participants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_participants_all": game_participants_all},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    type: str = raw_data.type
    title: str = raw_data.title
    message: str = raw_data.message
    data: str = raw_data.data
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "data": data,
        "type": type,
        "title": title,
        "message": message,
        "user_id": user_id,
        "read_at_dt": read_at_dt,
        "created_at_dt": created_at_dt,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """qnuWZ0tIzsZwAmJy5uQ64STFqDDK101SFQ651_dvO54="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def put_user_sport_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSportPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    sport_name: str = raw_data.sport_name
    skill_level: str = raw_data.skill_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserSportPreferences)
    query = query.filter(and_(models.UserSportPreferences.id == id))
    user_sport_preferences_edited_record = query.first()

    if user_sport_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "sport_name": sport_name,
            "skill_level": skill_level,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_sport_preferences_edited_record, key, value)

        db.commit()

        db.refresh(user_sport_preferences_edited_record)

        user_sport_preferences_edited_record = (
            user_sport_preferences_edited_record.to_dict()
            if hasattr(user_sport_preferences_edited_record, "to_dict")
            else vars(user_sport_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_sport_preferences_edited_record": user_sport_preferences_edited_record
        },
    }
    return res


async def delete_user_sport_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSportPreferences)
    query = query.filter(and_(models.UserSportPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_sport_preferences_deleted = record_to_delete.to_dict()
    else:
        user_sport_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_sport_preferences_deleted": user_sport_preferences_deleted},
    }
    return res


async def get_game_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameParticipants)
    query = query.filter(and_(models.GameParticipants.id == id))

    game_participants_one = query.first()

    game_participants_one = (
        (
            game_participants_one.to_dict()
            if hasattr(game_participants_one, "to_dict")
            else vars(game_participants_one)
        )
        if game_participants_one
        else game_participants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_participants_one": game_participants_one},
    }
    return res


async def post_game_participants(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameParticipants,
):
    game_id: Union[int, float] = raw_data.game_id
    user_id: Union[int, float] = raw_data.user_id
    status: str = raw_data.status
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "game_id": game_id,
        "user_id": user_id,
        "joined_at_dt": joined_at_dt,
        "created_at_dt": created_at_dt,
    }
    new_game_participants = models.GameParticipants(**record_to_be_added)
    db.add(new_game_participants)
    db.commit()
    db.refresh(new_game_participants)
    game_participants_inserted_record = new_game_participants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "game_participants_inserted_record": game_participants_inserted_record
        },
    }
    return res


async def put_game_participants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameParticipantsId,
):
    id: str = raw_data.id
    game_id: Union[int, float] = raw_data.game_id
    user_id: Union[int, float] = raw_data.user_id
    status: str = raw_data.status
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameParticipants)
    query = query.filter(and_(models.GameParticipants.id == id))
    game_participants_edited_record = query.first()

    if game_participants_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "game_id": game_id,
            "user_id": user_id,
            "joined_at_dt": joined_at_dt,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(game_participants_edited_record, key, value)

        db.commit()

        db.refresh(game_participants_edited_record)

        game_participants_edited_record = (
            game_participants_edited_record.to_dict()
            if hasattr(game_participants_edited_record, "to_dict")
            else vars(game_participants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_participants_edited_record": game_participants_edited_record},
    }
    return res


async def delete_game_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameParticipants)
    query = query.filter(and_(models.GameParticipants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_participants_deleted = record_to_delete.to_dict()
    else:
        game_participants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_participants_deleted": game_participants_deleted},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    type: str = raw_data.type
    title: str = raw_data.title
    message: str = raw_data.message
    data: str = raw_data.data
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "data": data,
            "type": type,
            "title": title,
            "message": message,
            "user_id": user_id,
            "read_at_dt": read_at_dt,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    bio: str = raw_data.bio
    profile_photo_url: str = raw_data.profile_photo_url
    city: str = raw_data.city
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    average_rating: float = raw_data.average_rating
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "city": city,
        "name": name,
        "user_id": user_id,
        "location_lat": location_lat,
        "location_lng": location_lng,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "average_rating": average_rating,
        "profile_photo_url": profile_photo_url,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    bio: str = raw_data.bio
    profile_photo_url: str = raw_data.profile_photo_url
    city: str = raw_data.city
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    average_rating: float = raw_data.average_rating
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "city": city,
            "name": name,
            "user_id": user_id,
            "location_lat": location_lat,
            "location_lng": location_lng,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "average_rating": average_rating,
            "profile_photo_url": profile_photo_url,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ratings)
    query = query.filter(and_(models.Ratings.id == id))

    ratings_one = query.first()

    ratings_one = (
        (
            ratings_one.to_dict()
            if hasattr(ratings_one, "to_dict")
            else vars(ratings_one)
        )
        if ratings_one
        else ratings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_one": ratings_one},
    }
    return res


async def post_ratings(
    request: Request,
    db: Session,
    raw_data: schemas.PostRatings,
):
    game_id: Union[int, float] = raw_data.game_id
    rater_user_id: Union[int, float] = raw_data.rater_user_id
    rated_user_id: Union[int, float] = raw_data.rated_user_id
    score: Union[int, float] = raw_data.score
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "score": score,
        "comment": comment,
        "game_id": game_id,
        "created_at_dt": created_at_dt,
        "rated_user_id": rated_user_id,
        "rater_user_id": rater_user_id,
    }
    new_ratings = models.Ratings(**record_to_be_added)
    db.add(new_ratings)
    db.commit()
    db.refresh(new_ratings)
    ratings_inserted_record = new_ratings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_inserted_record": ratings_inserted_record},
    }
    return res


async def put_ratings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRatingsId,
):
    id: str = raw_data.id
    game_id: Union[int, float] = raw_data.game_id
    rater_user_id: Union[int, float] = raw_data.rater_user_id
    rated_user_id: Union[int, float] = raw_data.rated_user_id
    score: Union[int, float] = raw_data.score
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Ratings)
    query = query.filter(and_(models.Ratings.id == id))
    ratings_edited_record = query.first()

    if ratings_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "comment": comment,
            "game_id": game_id,
            "created_at_dt": created_at_dt,
            "rated_user_id": rated_user_id,
            "rater_user_id": rater_user_id,
        }.items():
            setattr(ratings_edited_record, key, value)

        db.commit()

        db.refresh(ratings_edited_record)

        ratings_edited_record = (
            ratings_edited_record.to_dict()
            if hasattr(ratings_edited_record, "to_dict")
            else vars(ratings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_edited_record": ratings_edited_record},
    }
    return res


async def delete_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ratings)
    query = query.filter(and_(models.Ratings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ratings_deleted = record_to_delete.to_dict()
    else:
        ratings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_deleted": ratings_deleted},
    }
    return res


async def post_games(
    request: Request,
    db: Session,
    raw_data: schemas.PostGames,
):
    host_user_id: Union[int, float] = raw_data.host_user_id
    sport_type: str = raw_data.sport_type
    title: str = raw_data.title
    description: str = raw_data.description
    location_name: str = raw_data.location_name
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    skill_level: str = raw_data.skill_level
    max_players: Union[int, float] = raw_data.max_players
    current_players: Union[int, float] = raw_data.current_players
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "sport_type": sport_type,
        "description": description,
        "max_players": max_players,
        "skill_level": skill_level,
        "host_user_id": host_user_id,
        "location_lat": location_lat,
        "location_lng": location_lng,
        "created_at_dt": created_at_dt,
        "location_name": location_name,
        "updated_at_dt": updated_at_dt,
        "current_players": current_players,
        "scheduled_at_dt": scheduled_at_dt,
        "duration_minutes": duration_minutes,
    }
    new_games = models.Games(**record_to_be_added)
    db.add(new_games)
    db.commit()
    db.refresh(new_games)
    games_inserted_record = new_games.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_inserted_record": games_inserted_record},
    }
    return res


async def put_games_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGamesId,
):
    id: str = raw_data.id
    host_user_id: Union[int, float] = raw_data.host_user_id
    sport_type: str = raw_data.sport_type
    title: str = raw_data.title
    description: str = raw_data.description
    location_name: str = raw_data.location_name
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    skill_level: str = raw_data.skill_level
    max_players: Union[int, float] = raw_data.max_players
    current_players: Union[int, float] = raw_data.current_players
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))
    games_edited_record = query.first()

    if games_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "sport_type": sport_type,
            "description": description,
            "max_players": max_players,
            "skill_level": skill_level,
            "host_user_id": host_user_id,
            "location_lat": location_lat,
            "location_lng": location_lng,
            "created_at_dt": created_at_dt,
            "location_name": location_name,
            "updated_at_dt": updated_at_dt,
            "current_players": current_players,
            "scheduled_at_dt": scheduled_at_dt,
            "duration_minutes": duration_minutes,
        }.items():
            setattr(games_edited_record, key, value)

        db.commit()

        db.refresh(games_edited_record)

        games_edited_record = (
            games_edited_record.to_dict()
            if hasattr(games_edited_record, "to_dict")
            else vars(games_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_edited_record": games_edited_record},
    }
    return res


async def delete_games_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        games_deleted = record_to_delete.to_dict()
    else:
        games_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_deleted": games_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """qnuWZ0tIzsZwAmJy5uQ64STFqDDK101SFQ651_dvO54=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
