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
from datetime import datetime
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

    secret_key = """Q5dGgVC-7k30w9BeZWRBAaiw3WOJV5j902RTnA1_nz4="""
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


async def get_app_user_analytics(
    request: Request,
    db: Session,
):

    query = db.query(models.AppUserAnalytics)

    app_user_analytics_all = query.all()
    app_user_analytics_all = (
        [new_data.to_dict() for new_data in app_user_analytics_all]
        if app_user_analytics_all
        else app_user_analytics_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_all": app_user_analytics_all},
    }
    return res


async def get_app_user_analytics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppUserAnalytics)
    query = query.filter(and_(models.AppUserAnalytics.id == id))

    app_user_analytics_one = query.first()

    app_user_analytics_one = (
        (
            app_user_analytics_one.to_dict()
            if hasattr(app_user_analytics_one, "to_dict")
            else vars(app_user_analytics_one)
        )
        if app_user_analytics_one
        else app_user_analytics_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_one": app_user_analytics_one},
    }
    return res


async def post_app_user_analytics(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppUserAnalytics,
):
    id: Union[int, float] = raw_data.id
    session_id: str = raw_data.session_id
    action: str = raw_data.action
    version: str = raw_data.version
    timestamp: str = raw_data.timestamp
    user_agent: str = raw_data.user_agent
    locale: str = raw_data.locale
    location: str = raw_data.location
    referrer: str = raw_data.referrer
    pathname: str = raw_data.pathname
    href: str = raw_data.href
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "href": href,
        "action": action,
        "locale": locale,
        "version": version,
        "location": location,
        "pathname": pathname,
        "referrer": referrer,
        "timestamp": timestamp,
        "created_at": created_at,
        "session_id": session_id,
        "user_agent": user_agent,
    }
    new_app_user_analytics = models.AppUserAnalytics(**record_to_be_added)
    db.add(new_app_user_analytics)
    db.commit()
    db.refresh(new_app_user_analytics)
    app_user_analytics_inserted_record = new_app_user_analytics.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "app_user_analytics_inserted_record": app_user_analytics_inserted_record
        },
    }
    return res


async def put_app_user_analytics_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppUserAnalyticsId,
):
    id: Union[int, float] = raw_data.id
    session_id: str = raw_data.session_id
    action: str = raw_data.action
    version: str = raw_data.version
    timestamp: str = raw_data.timestamp
    user_agent: str = raw_data.user_agent
    locale: str = raw_data.locale
    location: str = raw_data.location
    referrer: str = raw_data.referrer
    pathname: str = raw_data.pathname
    href: str = raw_data.href
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.AppUserAnalytics)
    query = query.filter(and_(models.AppUserAnalytics.id == id))
    app_user_analytics_edited_record = query.first()

    if app_user_analytics_edited_record:
        for key, value in {
            "id": id,
            "href": href,
            "action": action,
            "locale": locale,
            "version": version,
            "location": location,
            "pathname": pathname,
            "referrer": referrer,
            "timestamp": timestamp,
            "created_at": created_at,
            "session_id": session_id,
            "user_agent": user_agent,
        }.items():
            setattr(app_user_analytics_edited_record, key, value)

        db.commit()

        db.refresh(app_user_analytics_edited_record)

        app_user_analytics_edited_record = (
            app_user_analytics_edited_record.to_dict()
            if hasattr(app_user_analytics_edited_record, "to_dict")
            else vars(app_user_analytics_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_edited_record": app_user_analytics_edited_record},
    }
    return res


async def get_portfolio_items(
    request: Request,
    db: Session,
):

    query = db.query(models.PortfolioItems)

    portfolio_items_all = query.all()
    portfolio_items_all = (
        [new_data.to_dict() for new_data in portfolio_items_all]
        if portfolio_items_all
        else portfolio_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_items_all": portfolio_items_all},
    }
    return res


async def get_portfolio_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PortfolioItems)
    query = query.filter(and_(models.PortfolioItems.id == id))

    portfolio_items_one = query.first()

    portfolio_items_one = (
        (
            portfolio_items_one.to_dict()
            if hasattr(portfolio_items_one, "to_dict")
            else vars(portfolio_items_one)
        )
        if portfolio_items_one
        else portfolio_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_items_one": portfolio_items_one},
    }
    return res


async def post_portfolio_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostPortfolioItems,
):
    id: Union[int, float] = raw_data.id
    title: str = raw_data.title
    image_url: str = raw_data.image_url
    style_tag: str = raw_data.style_tag
    color_family: str = raw_data.color_family
    service_id: Union[int, float] = raw_data.service_id
    is_published: Union[int, float] = raw_data.is_published
    uploaded_at: str = convert_to_datetime(raw_data.uploaded_at)

    record_to_be_added = {
        "id": id,
        "title": title,
        "image_url": image_url,
        "style_tag": style_tag,
        "service_id": service_id,
        "uploaded_at": uploaded_at,
        "color_family": color_family,
        "is_published": is_published,
    }
    new_portfolio_items = models.PortfolioItems(**record_to_be_added)
    db.add(new_portfolio_items)
    db.commit()
    db.refresh(new_portfolio_items)
    portfolio_items_inserted_record = new_portfolio_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_items_inserted_record": portfolio_items_inserted_record},
    }
    return res


async def put_portfolio_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPortfolioItemsId,
):
    id: Union[int, float] = raw_data.id
    title: str = raw_data.title
    image_url: str = raw_data.image_url
    style_tag: str = raw_data.style_tag
    color_family: str = raw_data.color_family
    service_id: Union[int, float] = raw_data.service_id
    is_published: Union[int, float] = raw_data.is_published
    uploaded_at: str = convert_to_datetime(raw_data.uploaded_at)

    query = db.query(models.PortfolioItems)
    query = query.filter(and_(models.PortfolioItems.id == id))
    portfolio_items_edited_record = query.first()

    if portfolio_items_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "image_url": image_url,
            "style_tag": style_tag,
            "service_id": service_id,
            "uploaded_at": uploaded_at,
            "color_family": color_family,
            "is_published": is_published,
        }.items():
            setattr(portfolio_items_edited_record, key, value)

        db.commit()

        db.refresh(portfolio_items_edited_record)

        portfolio_items_edited_record = (
            portfolio_items_edited_record.to_dict()
            if hasattr(portfolio_items_edited_record, "to_dict")
            else vars(portfolio_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_items_edited_record": portfolio_items_edited_record},
    }
    return res


async def delete_portfolio_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PortfolioItems)
    query = query.filter(and_(models.PortfolioItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        portfolio_items_deleted = record_to_delete.to_dict()
    else:
        portfolio_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_items_deleted": portfolio_items_deleted},
    }
    return res


async def get_portfolio_trend_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.PortfolioTrendTags)

    portfolio_trend_tags_all = query.all()
    portfolio_trend_tags_all = (
        [new_data.to_dict() for new_data in portfolio_trend_tags_all]
        if portfolio_trend_tags_all
        else portfolio_trend_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_trend_tags_all": portfolio_trend_tags_all},
    }
    return res


async def get_portfolio_trend_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PortfolioTrendTags)
    query = query.filter(and_(models.PortfolioTrendTags.id == id))

    portfolio_trend_tags_one = query.first()

    portfolio_trend_tags_one = (
        (
            portfolio_trend_tags_one.to_dict()
            if hasattr(portfolio_trend_tags_one, "to_dict")
            else vars(portfolio_trend_tags_one)
        )
        if portfolio_trend_tags_one
        else portfolio_trend_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_trend_tags_one": portfolio_trend_tags_one},
    }
    return res


async def post_portfolio_trend_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostPortfolioTrendTags,
):
    id: Union[int, float] = raw_data.id
    portfolio_item_id: Union[int, float] = raw_data.portfolio_item_id
    tag: str = raw_data.tag

    record_to_be_added = {"id": id, "tag": tag, "portfolio_item_id": portfolio_item_id}
    new_portfolio_trend_tags = models.PortfolioTrendTags(**record_to_be_added)
    db.add(new_portfolio_trend_tags)
    db.commit()
    db.refresh(new_portfolio_trend_tags)
    portfolio_trend_tags_inserted_record = new_portfolio_trend_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "portfolio_trend_tags_inserted_record": portfolio_trend_tags_inserted_record
        },
    }
    return res


async def put_portfolio_trend_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPortfolioTrendTagsId,
):
    id: Union[int, float] = raw_data.id
    portfolio_item_id: Union[int, float] = raw_data.portfolio_item_id
    tag: str = raw_data.tag

    query = db.query(models.PortfolioTrendTags)
    query = query.filter(and_(models.PortfolioTrendTags.id == id))
    portfolio_trend_tags_edited_record = query.first()

    if portfolio_trend_tags_edited_record:
        for key, value in {
            "id": id,
            "tag": tag,
            "portfolio_item_id": portfolio_item_id,
        }.items():
            setattr(portfolio_trend_tags_edited_record, key, value)

        db.commit()

        db.refresh(portfolio_trend_tags_edited_record)

        portfolio_trend_tags_edited_record = (
            portfolio_trend_tags_edited_record.to_dict()
            if hasattr(portfolio_trend_tags_edited_record, "to_dict")
            else vars(portfolio_trend_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "portfolio_trend_tags_edited_record": portfolio_trend_tags_edited_record
        },
    }
    return res


async def get_booking_promo_codes(
    request: Request,
    db: Session,
):

    query = db.query(models.BookingPromoCodes)

    booking_promo_codes_all = query.all()
    booking_promo_codes_all = (
        [new_data.to_dict() for new_data in booking_promo_codes_all]
        if booking_promo_codes_all
        else booking_promo_codes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_promo_codes_all": booking_promo_codes_all},
    }
    return res


async def get_booking_promo_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookingPromoCodes)
    query = query.filter(and_(models.BookingPromoCodes.id == id))

    booking_promo_codes_one = query.first()

    booking_promo_codes_one = (
        (
            booking_promo_codes_one.to_dict()
            if hasattr(booking_promo_codes_one, "to_dict")
            else vars(booking_promo_codes_one)
        )
        if booking_promo_codes_one
        else booking_promo_codes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_promo_codes_one": booking_promo_codes_one},
    }
    return res


async def post_booking_promo_codes(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookingPromoCodes,
):
    id: Union[int, float] = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    promo_code_id: Union[int, float] = raw_data.promo_code_id
    discount_applied: float = raw_data.discount_applied

    record_to_be_added = {
        "id": id,
        "booking_id": booking_id,
        "promo_code_id": promo_code_id,
        "discount_applied": discount_applied,
    }
    new_booking_promo_codes = models.BookingPromoCodes(**record_to_be_added)
    db.add(new_booking_promo_codes)
    db.commit()
    db.refresh(new_booking_promo_codes)
    booking_promo_codes_inserted_record = new_booking_promo_codes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "booking_promo_codes_inserted_record": booking_promo_codes_inserted_record
        },
    }
    return res


async def put_booking_promo_codes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingPromoCodesId,
):
    id: Union[int, float] = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    promo_code_id: Union[int, float] = raw_data.promo_code_id
    discount_applied: float = raw_data.discount_applied

    query = db.query(models.BookingPromoCodes)
    query = query.filter(and_(models.BookingPromoCodes.id == id))
    booking_promo_codes_edited_record = query.first()

    if booking_promo_codes_edited_record:
        for key, value in {
            "id": id,
            "booking_id": booking_id,
            "promo_code_id": promo_code_id,
            "discount_applied": discount_applied,
        }.items():
            setattr(booking_promo_codes_edited_record, key, value)

        db.commit()

        db.refresh(booking_promo_codes_edited_record)

        booking_promo_codes_edited_record = (
            booking_promo_codes_edited_record.to_dict()
            if hasattr(booking_promo_codes_edited_record, "to_dict")
            else vars(booking_promo_codes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "booking_promo_codes_edited_record": booking_promo_codes_edited_record
        },
    }
    return res


async def delete_booking_promo_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookingPromoCodes)
    query = query.filter(and_(models.BookingPromoCodes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        booking_promo_codes_deleted = record_to_delete.to_dict()
    else:
        booking_promo_codes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_promo_codes_deleted": booking_promo_codes_deleted},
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


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    profile_photo: str = raw_data.profile_photo
    loyalty_points: Union[int, float] = raw_data.loyalty_points
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "phone": phone,
        "user_id": user_id,
        "full_name": full_name,
        "created_at": created_at,
        "profile_photo": profile_photo,
        "loyalty_points": loyalty_points,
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
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    profile_photo: str = raw_data.profile_photo
    loyalty_points: Union[int, float] = raw_data.loyalty_points
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "phone": phone,
            "user_id": user_id,
            "full_name": full_name,
            "created_at": created_at,
            "profile_photo": profile_photo,
            "loyalty_points": loyalty_points,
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


async def get_promo_codes(
    request: Request,
    db: Session,
):

    query = db.query(models.PromoCodes)

    promo_codes_all = query.all()
    promo_codes_all = (
        [new_data.to_dict() for new_data in promo_codes_all]
        if promo_codes_all
        else promo_codes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_codes_all": promo_codes_all},
    }
    return res


async def get_promo_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoCodes)
    query = query.filter(and_(models.PromoCodes.id == id))

    promo_codes_one = query.first()

    promo_codes_one = (
        (
            promo_codes_one.to_dict()
            if hasattr(promo_codes_one, "to_dict")
            else vars(promo_codes_one)
        )
        if promo_codes_one
        else promo_codes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_codes_one": promo_codes_one},
    }
    return res


async def post_promo_codes(
    request: Request,
    db: Session,
    raw_data: schemas.PostPromoCodes,
):
    id: Union[int, float] = raw_data.id
    code: str = raw_data.code
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    max_uses: Union[int, float] = raw_data.max_uses
    uses_count: Union[int, float] = raw_data.uses_count
    valid_from: str = raw_data.valid_from
    valid_until: str = raw_data.valid_until
    is_active: Union[int, float] = raw_data.is_active
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "code": code,
        "max_uses": max_uses,
        "is_active": is_active,
        "created_at": created_at,
        "uses_count": uses_count,
        "valid_from": valid_from,
        "valid_until": valid_until,
        "discount_type": discount_type,
        "discount_value": discount_value,
    }
    new_promo_codes = models.PromoCodes(**record_to_be_added)
    db.add(new_promo_codes)
    db.commit()
    db.refresh(new_promo_codes)
    promo_codes_inserted_record = new_promo_codes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_codes_inserted_record": promo_codes_inserted_record},
    }
    return res


async def put_promo_codes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromoCodesId,
):
    id: Union[int, float] = raw_data.id
    code: str = raw_data.code
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    max_uses: Union[int, float] = raw_data.max_uses
    uses_count: Union[int, float] = raw_data.uses_count
    valid_from: str = raw_data.valid_from
    valid_until: str = raw_data.valid_until
    is_active: Union[int, float] = raw_data.is_active
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.PromoCodes)
    query = query.filter(and_(models.PromoCodes.id == id))
    promo_codes_edited_record = query.first()

    if promo_codes_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "max_uses": max_uses,
            "is_active": is_active,
            "created_at": created_at,
            "uses_count": uses_count,
            "valid_from": valid_from,
            "valid_until": valid_until,
            "discount_type": discount_type,
            "discount_value": discount_value,
        }.items():
            setattr(promo_codes_edited_record, key, value)

        db.commit()

        db.refresh(promo_codes_edited_record)

        promo_codes_edited_record = (
            promo_codes_edited_record.to_dict()
            if hasattr(promo_codes_edited_record, "to_dict")
            else vars(promo_codes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_codes_edited_record": promo_codes_edited_record},
    }
    return res


async def delete_promo_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoCodes)
    query = query.filter(and_(models.PromoCodes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        promo_codes_deleted = record_to_delete.to_dict()
    else:
        promo_codes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_codes_deleted": promo_codes_deleted},
    }
    return res


async def delete_portfolio_trend_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PortfolioTrendTags)
    query = query.filter(and_(models.PortfolioTrendTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        portfolio_trend_tags_deleted = record_to_delete.to_dict()
    else:
        portfolio_trend_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_trend_tags_deleted": portfolio_trend_tags_deleted},
    }
    return res


async def delete_app_user_analytics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppUserAnalytics)
    query = query.filter(and_(models.AppUserAnalytics.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        app_user_analytics_deleted = record_to_delete.to_dict()
    else:
        app_user_analytics_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_user_analytics_deleted": app_user_analytics_deleted},
    }
    return res


async def get_services(
    request: Request,
    db: Session,
):

    query = db.query(models.Services)

    services_all = query.all()
    services_all = (
        [new_data.to_dict() for new_data in services_all]
        if services_all
        else services_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_all": services_all},
    }
    return res


async def get_services_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Services)
    query = query.filter(and_(models.Services.id == id))

    services_one = query.first()

    services_one = (
        (
            services_one.to_dict()
            if hasattr(services_one, "to_dict")
            else vars(services_one)
        )
        if services_one
        else services_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_one": services_one},
    }
    return res


async def post_services(
    request: Request,
    db: Session,
    raw_data: schemas.PostServices,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    category: str = raw_data.category
    description: str = raw_data.description
    price: float = raw_data.price
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    image_url: str = raw_data.image_url
    is_active: Union[int, float] = raw_data.is_active
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "name": name,
        "price": price,
        "category": category,
        "image_url": image_url,
        "is_active": is_active,
        "created_at": created_at,
        "description": description,
        "duration_minutes": duration_minutes,
    }
    new_services = models.Services(**record_to_be_added)
    db.add(new_services)
    db.commit()
    db.refresh(new_services)
    services_inserted_record = new_services.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_inserted_record": services_inserted_record},
    }
    return res


async def put_services_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServicesId,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    category: str = raw_data.category
    description: str = raw_data.description
    price: float = raw_data.price
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    image_url: str = raw_data.image_url
    is_active: Union[int, float] = raw_data.is_active
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Services)
    query = query.filter(and_(models.Services.id == id))
    services_edited_record = query.first()

    if services_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "price": price,
            "category": category,
            "image_url": image_url,
            "is_active": is_active,
            "created_at": created_at,
            "description": description,
            "duration_minutes": duration_minutes,
        }.items():
            setattr(services_edited_record, key, value)

        db.commit()

        db.refresh(services_edited_record)

        services_edited_record = (
            services_edited_record.to_dict()
            if hasattr(services_edited_record, "to_dict")
            else vars(services_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_edited_record": services_edited_record},
    }
    return res


async def delete_services_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Services)
    query = query.filter(and_(models.Services.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        services_deleted = record_to_delete.to_dict()
    else:
        services_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_deleted": services_deleted},
    }
    return res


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
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "email": email,
        "password": password,
        "created_at": created_at,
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
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at": created_at,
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


async def get_service_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.ServiceTags)

    service_tags_all = query.all()
    service_tags_all = (
        [new_data.to_dict() for new_data in service_tags_all]
        if service_tags_all
        else service_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_tags_all": service_tags_all},
    }
    return res


async def get_service_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceTags)
    query = query.filter(and_(models.ServiceTags.id == id))

    service_tags_one = query.first()

    service_tags_one = (
        (
            service_tags_one.to_dict()
            if hasattr(service_tags_one, "to_dict")
            else vars(service_tags_one)
        )
        if service_tags_one
        else service_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_tags_one": service_tags_one},
    }
    return res


async def post_service_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostServiceTags,
):
    id: Union[int, float] = raw_data.id
    service_id: Union[int, float] = raw_data.service_id
    tag: str = raw_data.tag

    record_to_be_added = {"id": id, "tag": tag, "service_id": service_id}
    new_service_tags = models.ServiceTags(**record_to_be_added)
    db.add(new_service_tags)
    db.commit()
    db.refresh(new_service_tags)
    service_tags_inserted_record = new_service_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_tags_inserted_record": service_tags_inserted_record},
    }
    return res


async def put_service_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServiceTagsId,
):
    id: Union[int, float] = raw_data.id
    service_id: Union[int, float] = raw_data.service_id
    tag: str = raw_data.tag

    query = db.query(models.ServiceTags)
    query = query.filter(and_(models.ServiceTags.id == id))
    service_tags_edited_record = query.first()

    if service_tags_edited_record:
        for key, value in {"id": id, "tag": tag, "service_id": service_id}.items():
            setattr(service_tags_edited_record, key, value)

        db.commit()

        db.refresh(service_tags_edited_record)

        service_tags_edited_record = (
            service_tags_edited_record.to_dict()
            if hasattr(service_tags_edited_record, "to_dict")
            else vars(service_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_tags_edited_record": service_tags_edited_record},
    }
    return res


async def get_bookings(
    request: Request,
    db: Session,
):

    query = db.query(models.Bookings)

    bookings_all = query.all()
    bookings_all = (
        [new_data.to_dict() for new_data in bookings_all]
        if bookings_all
        else bookings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_all": bookings_all},
    }
    return res


async def get_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    bookings_one = query.first()

    bookings_one = (
        (
            bookings_one.to_dict()
            if hasattr(bookings_one, "to_dict")
            else vars(bookings_one)
        )
        if bookings_one
        else bookings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_one": bookings_one},
    }
    return res


async def post_bookings(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookings,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    service_id: Union[int, float] = raw_data.service_id
    appointment_dt: str = convert_to_datetime(raw_data.appointment_dt)
    status: str = raw_data.status
    total_amount: float = raw_data.total_amount
    payment_status: str = raw_data.payment_status
    payment_method: str = raw_data.payment_method
    transaction_id: str = raw_data.transaction_id
    cancellation_reason: str = raw_data.cancellation_reason
    slot_hold_expires_at: str = convert_to_datetime(raw_data.slot_hold_expires_at)
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "status": status,
        "user_id": user_id,
        "created_at": created_at,
        "service_id": service_id,
        "total_amount": total_amount,
        "appointment_dt": appointment_dt,
        "payment_method": payment_method,
        "payment_status": payment_status,
        "transaction_id": transaction_id,
        "cancellation_reason": cancellation_reason,
        "slot_hold_expires_at": slot_hold_expires_at,
    }
    new_bookings = models.Bookings(**record_to_be_added)
    db.add(new_bookings)
    db.commit()
    db.refresh(new_bookings)
    bookings_inserted_record = new_bookings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_inserted_record": bookings_inserted_record},
    }
    return res


async def put_bookings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    service_id: Union[int, float] = raw_data.service_id
    appointment_dt: str = convert_to_datetime(raw_data.appointment_dt)
    status: str = raw_data.status
    total_amount: float = raw_data.total_amount
    payment_status: str = raw_data.payment_status
    payment_method: str = raw_data.payment_method
    transaction_id: str = raw_data.transaction_id
    cancellation_reason: str = raw_data.cancellation_reason
    slot_hold_expires_at: str = convert_to_datetime(raw_data.slot_hold_expires_at)
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))
    bookings_edited_record = query.first()

    if bookings_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "created_at": created_at,
            "service_id": service_id,
            "total_amount": total_amount,
            "appointment_dt": appointment_dt,
            "payment_method": payment_method,
            "payment_status": payment_status,
            "transaction_id": transaction_id,
            "cancellation_reason": cancellation_reason,
            "slot_hold_expires_at": slot_hold_expires_at,
        }.items():
            setattr(bookings_edited_record, key, value)

        db.commit()

        db.refresh(bookings_edited_record)

        bookings_edited_record = (
            bookings_edited_record.to_dict()
            if hasattr(bookings_edited_record, "to_dict")
            else vars(bookings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_edited_record": bookings_edited_record},
    }
    return res


async def delete_service_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceTags)
    query = query.filter(and_(models.ServiceTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        service_tags_deleted = record_to_delete.to_dict()
    else:
        service_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_tags_deleted": service_tags_deleted},
    }
    return res


async def delete_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bookings_deleted = record_to_delete.to_dict()
    else:
        bookings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_deleted": bookings_deleted},
    }
    return res


async def get_saved_designs(
    request: Request,
    db: Session,
):

    query = db.query(models.SavedDesigns)

    saved_designs_all = query.all()
    saved_designs_all = (
        [new_data.to_dict() for new_data in saved_designs_all]
        if saved_designs_all
        else saved_designs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_designs_all": saved_designs_all},
    }
    return res


async def get_saved_designs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedDesigns)
    query = query.filter(and_(models.SavedDesigns.id == id))

    saved_designs_one = query.first()

    saved_designs_one = (
        (
            saved_designs_one.to_dict()
            if hasattr(saved_designs_one, "to_dict")
            else vars(saved_designs_one)
        )
        if saved_designs_one
        else saved_designs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_designs_one": saved_designs_one},
    }
    return res


async def post_saved_designs(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedDesigns,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    portfolio_item_id: Union[int, float] = raw_data.portfolio_item_id
    saved_at: str = convert_to_datetime(raw_data.saved_at)

    record_to_be_added = {
        "id": id,
        "user_id": user_id,
        "saved_at": saved_at,
        "portfolio_item_id": portfolio_item_id,
    }
    new_saved_designs = models.SavedDesigns(**record_to_be_added)
    db.add(new_saved_designs)
    db.commit()
    db.refresh(new_saved_designs)
    saved_designs_inserted_record = new_saved_designs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_designs_inserted_record": saved_designs_inserted_record},
    }
    return res


async def put_saved_designs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavedDesignsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    portfolio_item_id: Union[int, float] = raw_data.portfolio_item_id
    saved_at: str = convert_to_datetime(raw_data.saved_at)

    query = db.query(models.SavedDesigns)
    query = query.filter(and_(models.SavedDesigns.id == id))
    saved_designs_edited_record = query.first()

    if saved_designs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "saved_at": saved_at,
            "portfolio_item_id": portfolio_item_id,
        }.items():
            setattr(saved_designs_edited_record, key, value)

        db.commit()

        db.refresh(saved_designs_edited_record)

        saved_designs_edited_record = (
            saved_designs_edited_record.to_dict()
            if hasattr(saved_designs_edited_record, "to_dict")
            else vars(saved_designs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_designs_edited_record": saved_designs_edited_record},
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


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    booking_id: Union[int, float] = raw_data.booking_id
    type: str = raw_data.type
    channel: str = raw_data.channel
    subject: str = raw_data.subject
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    sent_at: str = convert_to_datetime(raw_data.sent_at)
    created_at: str = convert_to_datetime(raw_data.created_at)

    record_to_be_added = {
        "id": id,
        "body": body,
        "type": type,
        "channel": channel,
        "is_read": is_read,
        "sent_at": sent_at,
        "subject": subject,
        "user_id": user_id,
        "booking_id": booking_id,
        "created_at": created_at,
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


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    booking_id: Union[int, float] = raw_data.booking_id
    type: str = raw_data.type
    channel: str = raw_data.channel
    subject: str = raw_data.subject
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    sent_at: str = convert_to_datetime(raw_data.sent_at)
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "type": type,
            "channel": channel,
            "is_read": is_read,
            "sent_at": sent_at,
            "subject": subject,
            "user_id": user_id,
            "booking_id": booking_id,
            "created_at": created_at,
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


async def get_admin_action_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AdminActionLogs)

    admin_action_logs_all = query.all()
    admin_action_logs_all = (
        [new_data.to_dict() for new_data in admin_action_logs_all]
        if admin_action_logs_all
        else admin_action_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_action_logs_all": admin_action_logs_all},
    }
    return res


async def get_admin_action_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminActionLogs)
    query = query.filter(and_(models.AdminActionLogs.id == id))

    admin_action_logs_one = query.first()

    admin_action_logs_one = (
        (
            admin_action_logs_one.to_dict()
            if hasattr(admin_action_logs_one, "to_dict")
            else vars(admin_action_logs_one)
        )
        if admin_action_logs_one
        else admin_action_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_action_logs_one": admin_action_logs_one},
    }
    return res


async def post_admin_action_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdminActionLogs,
):
    id: Union[int, float] = raw_data.id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action_type: str = raw_data.action_type
    target_table: str = raw_data.target_table
    target_id: Union[int, float] = raw_data.target_id
    description: str = raw_data.description
    performed_at: str = convert_to_datetime(raw_data.performed_at)

    record_to_be_added = {
        "id": id,
        "target_id": target_id,
        "action_type": action_type,
        "description": description,
        "performed_at": performed_at,
        "target_table": target_table,
        "admin_user_id": admin_user_id,
    }
    new_admin_action_logs = models.AdminActionLogs(**record_to_be_added)
    db.add(new_admin_action_logs)
    db.commit()
    db.refresh(new_admin_action_logs)
    admin_action_logs_inserted_record = new_admin_action_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "admin_action_logs_inserted_record": admin_action_logs_inserted_record
        },
    }
    return res


async def put_admin_action_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminActionLogsId,
):
    id: Union[int, float] = raw_data.id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action_type: str = raw_data.action_type
    target_table: str = raw_data.target_table
    target_id: Union[int, float] = raw_data.target_id
    description: str = raw_data.description
    performed_at: str = convert_to_datetime(raw_data.performed_at)

    query = db.query(models.AdminActionLogs)
    query = query.filter(and_(models.AdminActionLogs.id == id))
    admin_action_logs_edited_record = query.first()

    if admin_action_logs_edited_record:
        for key, value in {
            "id": id,
            "target_id": target_id,
            "action_type": action_type,
            "description": description,
            "performed_at": performed_at,
            "target_table": target_table,
            "admin_user_id": admin_user_id,
        }.items():
            setattr(admin_action_logs_edited_record, key, value)

        db.commit()

        db.refresh(admin_action_logs_edited_record)

        admin_action_logs_edited_record = (
            admin_action_logs_edited_record.to_dict()
            if hasattr(admin_action_logs_edited_record, "to_dict")
            else vars(admin_action_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_action_logs_edited_record": admin_action_logs_edited_record},
    }
    return res


async def delete_admin_action_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminActionLogs)
    query = query.filter(and_(models.AdminActionLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admin_action_logs_deleted = record_to_delete.to_dict()
    else:
        admin_action_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_action_logs_deleted": admin_action_logs_deleted},
    }
    return res


async def delete_saved_designs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedDesigns)
    query = query.filter(and_(models.SavedDesigns.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        saved_designs_deleted = record_to_delete.to_dict()
    else:
        saved_designs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_designs_deleted": saved_designs_deleted},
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

    secret_key = """Q5dGgVC-7k30w9BeZWRBAaiw3WOJV5j902RTnA1_nz4="""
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


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """Q5dGgVC-7k30w9BeZWRBAaiw3WOJV5j902RTnA1_nz4=""",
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW00Mzg2ODdAeW9wbWFpbC5jb20iLCAidXNlcl9pZCI6ICI0YmE4ZDMyZDdhMDM0OGE5ODdhYmNmZTIzZDU3YmYyYyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEzIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI0YmE4ZDMyZDdhMDM0OGE5ODdhYmNmZTIzZDU3YmYyYyIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc3ODEzODc0OSwgImV4cGlyeV90aW1lIjogMTc3ODEzODc0OX38XZ8UcWWmoZICe7ArsbLkzoy8duQdP3AetxZgTnchxJMkwN8xQ7TKaguW8biyZb5_y7tqQAlqTJu-2R3NUiAF",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_9cdb7d8575c84527ab17cb02cf535750",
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
