from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AdminActionLogs(BaseModel):
    id: int
    admin_user_id: int
    action_type: str
    target_table: Optional[str]=None
    target_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    performed_at: Optional[str]=None


class ReadAdminActionLogs(BaseModel):
    id: int
    admin_user_id: int
    action_type: str
    target_table: Optional[str]=None
    target_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    performed_at: Optional[str]=None
    class Config:
        from_attributes = True


class AppUserAnalytics(BaseModel):
    id: int
    session_id: str
    action: str
    version: Optional[str]=None
    timestamp: Any
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: Any


class ReadAppUserAnalytics(BaseModel):
    id: int
    session_id: str
    action: str
    version: Optional[str]=None
    timestamp: Any
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: Any
    class Config:
        from_attributes = True


class BookingPromoCodes(BaseModel):
    id: int
    booking_id: int
    promo_code_id: int
    discount_applied: float


class ReadBookingPromoCodes(BaseModel):
    id: int
    booking_id: int
    promo_code_id: int
    discount_applied: float
    class Config:
        from_attributes = True


class Bookings(BaseModel):
    id: int
    user_id: int
    service_id: int
    appointment_dt: str
    status: str
    total_amount: float
    payment_status: str
    payment_method: Optional[str]=None
    transaction_id: Optional[str]=None
    cancellation_reason: Optional[str]=None
    slot_hold_expires_at: Optional[str]=None
    created_at: Optional[str]=None


class ReadBookings(BaseModel):
    id: int
    user_id: int
    service_id: int
    appointment_dt: str
    status: str
    total_amount: float
    payment_status: str
    payment_method: Optional[str]=None
    transaction_id: Optional[str]=None
    cancellation_reason: Optional[str]=None
    slot_hold_expires_at: Optional[str]=None
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    id: int
    user_id: int
    booking_id: Optional[Union[int, float]]=None
    type: str
    channel: str
    subject: Optional[str]=None
    body: str
    is_read: int
    sent_at: Optional[str]=None
    created_at: Optional[str]=None


class ReadNotifications(BaseModel):
    id: int
    user_id: int
    booking_id: Optional[Union[int, float]]=None
    type: str
    channel: str
    subject: Optional[str]=None
    body: str
    is_read: int
    sent_at: Optional[str]=None
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class PortfolioItems(BaseModel):
    id: int
    title: str
    image_url: str
    style_tag: Optional[str]=None
    color_family: Optional[str]=None
    service_id: Optional[Union[int, float]]=None
    is_published: int
    uploaded_at: Optional[str]=None


class ReadPortfolioItems(BaseModel):
    id: int
    title: str
    image_url: str
    style_tag: Optional[str]=None
    color_family: Optional[str]=None
    service_id: Optional[Union[int, float]]=None
    is_published: int
    uploaded_at: Optional[str]=None
    class Config:
        from_attributes = True


class PortfolioTrendTags(BaseModel):
    id: int
    portfolio_item_id: int
    tag: str


class ReadPortfolioTrendTags(BaseModel):
    id: int
    portfolio_item_id: int
    tag: str
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    id: int
    user_id: int
    full_name: str
    phone: Optional[str]=None
    profile_photo: Optional[str]=None
    loyalty_points: int
    created_at: Optional[str]=None


class ReadProfiles(BaseModel):
    id: int
    user_id: int
    full_name: str
    phone: Optional[str]=None
    profile_photo: Optional[str]=None
    loyalty_points: int
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class PromoCodes(BaseModel):
    id: int
    code: str
    discount_type: str
    discount_value: float
    max_uses: Optional[Union[int, float]]=None
    uses_count: int
    valid_from: str
    valid_until: str
    is_active: int
    created_at: Optional[str]=None


class ReadPromoCodes(BaseModel):
    id: int
    code: str
    discount_type: str
    discount_value: float
    max_uses: Optional[Union[int, float]]=None
    uses_count: int
    valid_from: str
    valid_until: str
    is_active: int
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class SavedDesigns(BaseModel):
    id: int
    user_id: int
    portfolio_item_id: int
    saved_at: Optional[str]=None


class ReadSavedDesigns(BaseModel):
    id: int
    user_id: int
    portfolio_item_id: int
    saved_at: Optional[str]=None
    class Config:
        from_attributes = True


class ServiceTags(BaseModel):
    id: int
    service_id: int
    tag: str


class ReadServiceTags(BaseModel):
    id: int
    service_id: int
    tag: str
    class Config:
        from_attributes = True


class Services(BaseModel):
    id: int
    name: str
    category: str
    description: Optional[str]=None
    price: float
    duration_minutes: int
    image_url: Optional[str]=None
    is_active: int
    created_at: Optional[str]=None


class ReadServices(BaseModel):
    id: int
    name: str
    category: str
    description: Optional[str]=None
    price: float
    duration_minutes: int
    image_url: Optional[str]=None
    is_active: int
    created_at: Optional[str]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    id: int
    email: str
    password: str
    created_at: Optional[str]=None


class ReadUsers(BaseModel):
    id: int
    email: str
    password: str
    created_at: Optional[str]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAppUserAnalytics(BaseModel):
    id: int = Field(...)
    session_id: str = Field(..., max_length=100)
    action: str = Field(..., max_length=100)
    version: Optional[str]=None
    timestamp: str = Field(..., max_length=100)
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutAppUserAnalyticsId(BaseModel):
    id: Union[int, float] = Field(...)
    session_id: str = Field(..., max_length=100)
    action: str = Field(..., max_length=100)
    version: Optional[str]=None
    timestamp: str = Field(..., max_length=100)
    user_agent: Optional[str]=None
    locale: Optional[str]=None
    location: Optional[str]=None
    referrer: Optional[str]=None
    pathname: Optional[str]=None
    href: Optional[str]=None
    created_at: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPortfolioItems(BaseModel):
    id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=150)
    image_url: str = Field(..., max_length=100)
    style_tag: Optional[str]=None
    color_family: Optional[str]=None
    service_id: Optional[Union[int, float]]=None
    is_published: Union[int, float] = Field(...)
    uploaded_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutPortfolioItemsId(BaseModel):
    id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=150)
    image_url: str = Field(..., max_length=100)
    style_tag: Optional[str]=None
    color_family: Optional[str]=None
    service_id: Optional[Union[int, float]]=None
    is_published: Union[int, float] = Field(...)
    uploaded_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostPortfolioTrendTags(BaseModel):
    id: Union[int, float] = Field(...)
    portfolio_item_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutPortfolioTrendTagsId(BaseModel):
    id: Union[int, float] = Field(...)
    portfolio_item_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostBookingPromoCodes(BaseModel):
    id: Union[int, float] = Field(...)
    booking_id: Union[int, float] = Field(...)
    promo_code_id: Union[int, float] = Field(...)
    discount_applied: Any = Field(...)

    class Config:
        from_attributes = True



class PutBookingPromoCodesId(BaseModel):
    id: Union[int, float] = Field(...)
    booking_id: Union[int, float] = Field(...)
    promo_code_id: Union[int, float] = Field(...)
    discount_applied: Any = Field(...)

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    phone: Optional[str]=None
    profile_photo: Optional[str]=None
    loyalty_points: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    phone: Optional[str]=None
    profile_photo: Optional[str]=None
    loyalty_points: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostPromoCodes(BaseModel):
    id: Union[int, float] = Field(...)
    code: str = Field(..., max_length=50)
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    max_uses: Optional[Union[int, float]]=None
    uses_count: Union[int, float] = Field(...)
    valid_from: str = Field(..., max_length=100)
    valid_until: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutPromoCodesId(BaseModel):
    id: Union[int, float] = Field(...)
    code: str = Field(..., max_length=50)
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    max_uses: Optional[Union[int, float]]=None
    uses_count: Union[int, float] = Field(...)
    valid_from: str = Field(..., max_length=100)
    valid_until: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostServices(BaseModel):
    id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    category: str = Field(..., max_length=50)
    description: Optional[str]=None
    price: Any = Field(...)
    duration_minutes: Union[int, float] = Field(...)
    image_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutServicesId(BaseModel):
    id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    category: str = Field(..., max_length=50)
    description: Optional[str]=None
    price: Any = Field(...)
    duration_minutes: Union[int, float] = Field(...)
    image_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostServiceTags(BaseModel):
    id: Union[int, float] = Field(...)
    service_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutServiceTagsId(BaseModel):
    id: Union[int, float] = Field(...)
    service_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostBookings(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    service_id: Union[int, float] = Field(...)
    appointment_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    total_amount: Any = Field(...)
    payment_status: str = Field(..., max_length=20)
    payment_method: Optional[str]=None
    transaction_id: Optional[str]=None
    cancellation_reason: Optional[str]=None
    slot_hold_expires_at: Optional[str]=None
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookingsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    service_id: Union[int, float] = Field(...)
    appointment_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    total_amount: Any = Field(...)
    payment_status: str = Field(..., max_length=20)
    payment_method: Optional[str]=None
    transaction_id: Optional[str]=None
    cancellation_reason: Optional[str]=None
    slot_hold_expires_at: Optional[str]=None
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostSavedDesigns(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    portfolio_item_id: Union[int, float] = Field(...)
    saved_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavedDesignsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    portfolio_item_id: Union[int, float] = Field(...)
    saved_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    booking_id: Optional[Union[int, float]]=None
    type: str = Field(..., max_length=50)
    channel: str = Field(..., max_length=20)
    subject: Optional[str]=None
    body: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    sent_at: Optional[str]=None
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    booking_id: Optional[Union[int, float]]=None
    type: str = Field(..., max_length=50)
    channel: str = Field(..., max_length=20)
    subject: Optional[str]=None
    body: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    sent_at: Optional[str]=None
    created_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostAdminActionLogs(BaseModel):
    id: Union[int, float] = Field(...)
    admin_user_id: Union[int, float] = Field(...)
    action_type: str = Field(..., max_length=100)
    target_table: Optional[str]=None
    target_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    performed_at: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdminActionLogsId(BaseModel):
    id: Union[int, float] = Field(...)
    admin_user_id: Union[int, float] = Field(...)
    action_type: str = Field(..., max_length=100)
    target_table: Optional[str]=None
    target_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    performed_at: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetAppUserAnalyticsIdQueryParams(BaseModel):
    """Query parameter validation for get_app_user_analytics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPortfolioItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_portfolio_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePortfolioItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_portfolio_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPortfolioTrendTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_portfolio_trend_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingPromoCodesIdQueryParams(BaseModel):
    """Query parameter validation for get_booking_promo_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingPromoCodesIdQueryParams(BaseModel):
    """Query parameter validation for delete_booking_promo_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPromoCodesIdQueryParams(BaseModel):
    """Query parameter validation for get_promo_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePromoCodesIdQueryParams(BaseModel):
    """Query parameter validation for delete_promo_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePortfolioTrendTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_portfolio_trend_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppUserAnalyticsIdQueryParams(BaseModel):
    """Query parameter validation for delete_app_user_analytics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServicesIdQueryParams(BaseModel):
    """Query parameter validation for get_services_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_services_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServiceTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_service_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingsIdQueryParams(BaseModel):
    """Query parameter validation for get_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServiceTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_service_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSavedDesignsIdQueryParams(BaseModel):
    """Query parameter validation for get_saved_designs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAdminActionLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_admin_action_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminActionLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_admin_action_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavedDesignsIdQueryParams(BaseModel):
    """Query parameter validation for delete_saved_designs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
