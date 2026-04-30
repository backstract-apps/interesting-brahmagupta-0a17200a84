from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AdminActionLogs(Base):
    __tablename__ = "admin_action_logs"

    id = Column(Integer, primary_key=True)
    admin_user_id = Column(Integer)
    action_type = Column(String)
    target_table = Column(String, nullable=True)
    target_id = Column(Integer, nullable=True)
    description = Column(String, nullable=True)
    performed_at = Column(String, nullable=True)


class AppUserAnalytics(Base):
    __tablename__ = "app_user_analytics"

    id = Column(Integer, primary_key=True)
    session_id = Column(String)
    action = Column(String)
    version = Column(String, nullable=True)
    timestamp = Column(DateTime, server_default=text_sql("now()"))
    user_agent = Column(String, nullable=True)
    locale = Column(String, nullable=True)
    location = Column(String, nullable=True)
    referrer = Column(String, nullable=True)
    pathname = Column(String, nullable=True)
    href = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=text_sql("now()"))


class BookingPromoCodes(Base):
    __tablename__ = "booking_promo_codes"

    id = Column(Integer, primary_key=True)
    booking_id = Column(Integer)
    promo_code_id = Column(Integer)
    discount_applied = Column(Float)


class Bookings(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    service_id = Column(Integer)
    appointment_dt = Column(String)
    status = Column(String)
    total_amount = Column(Float)
    payment_status = Column(String)
    payment_method = Column(String, nullable=True)
    transaction_id = Column(String, nullable=True)
    cancellation_reason = Column(String, nullable=True)
    slot_hold_expires_at = Column(String, nullable=True)
    created_at = Column(String, nullable=True)


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    booking_id = Column(Integer, nullable=True)
    type = Column(String)
    channel = Column(String)
    subject = Column(String, nullable=True)
    body = Column(String)
    is_read = Column(Integer)
    sent_at = Column(String, nullable=True)
    created_at = Column(String, nullable=True)


class PortfolioItems(Base):
    __tablename__ = "portfolio_items"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    image_url = Column(String)
    style_tag = Column(String, nullable=True)
    color_family = Column(String, nullable=True)
    service_id = Column(Integer, nullable=True)
    is_published = Column(Integer)
    uploaded_at = Column(String, nullable=True)


class PortfolioTrendTags(Base):
    __tablename__ = "portfolio_trend_tags"

    id = Column(Integer, primary_key=True)
    portfolio_item_id = Column(Integer)
    tag = Column(String)


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    full_name = Column(String)
    phone = Column(String, nullable=True)
    profile_photo = Column(String, nullable=True)
    loyalty_points = Column(Integer)
    created_at = Column(String, nullable=True)


class PromoCodes(Base):
    __tablename__ = "promo_codes"

    id = Column(Integer, primary_key=True)
    code = Column(String)
    discount_type = Column(String)
    discount_value = Column(Float)
    max_uses = Column(Integer, nullable=True)
    uses_count = Column(Integer)
    valid_from = Column(String)
    valid_until = Column(String)
    is_active = Column(Integer)
    created_at = Column(String, nullable=True)


class SavedDesigns(Base):
    __tablename__ = "saved_designs"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    portfolio_item_id = Column(Integer)
    saved_at = Column(String, nullable=True)


class ServiceTags(Base):
    __tablename__ = "service_tags"

    id = Column(Integer, primary_key=True)
    service_id = Column(Integer)
    tag = Column(String)


class Services(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    category = Column(String)
    description = Column(String, nullable=True)
    price = Column(Float)
    duration_minutes = Column(Integer)
    image_url = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at = Column(String, nullable=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String)
    password = Column(String)
    created_at = Column(String, nullable=True)


