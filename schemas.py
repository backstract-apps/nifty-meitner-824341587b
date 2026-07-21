from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ChatMessages(BaseModel):
    game_id: int
    sender_user_id: int
    message: str
    created_at_dt: Optional[Any]=None


class ReadChatMessages(BaseModel):
    game_id: int
    sender_user_id: int
    message: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameParticipants(BaseModel):
    game_id: int
    user_id: int
    status: Optional[str]=None
    joined_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadGameParticipants(BaseModel):
    game_id: int
    user_id: int
    status: Optional[str]=None
    joined_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Games(BaseModel):
    host_user_id: int
    sport_type: str
    title: str
    description: Optional[str]=None
    location_name: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    scheduled_at_dt: Any
    duration_minutes: Optional[Union[int, float]]=None
    skill_level: Optional[str]=None
    max_players: Optional[Union[int, float]]=None
    current_players: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadGames(BaseModel):
    host_user_id: int
    sport_type: str
    title: str
    description: Optional[str]=None
    location_name: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    scheduled_at_dt: Any
    duration_minutes: Optional[Union[int, float]]=None
    skill_level: Optional[str]=None
    max_players: Optional[Union[int, float]]=None
    current_players: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    type: str
    title: str
    message: Optional[str]=None
    data: Optional[str]=None
    read_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    type: str
    title: str
    message: Optional[str]=None
    data: Optional[str]=None
    read_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    bio: Optional[str]=None
    profile_photo_url: Optional[str]=None
    city: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    average_rating: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    bio: Optional[str]=None
    profile_photo_url: Optional[str]=None
    city: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    average_rating: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Ratings(BaseModel):
    game_id: int
    rater_user_id: int
    rated_user_id: int
    score: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadRatings(BaseModel):
    game_id: int
    rater_user_id: int
    rated_user_id: int
    score: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserSportPreferences(BaseModel):
    user_id: int
    sport_name: str
    skill_level: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUserSportPreferences(BaseModel):
    user_id: int
    sport_name: str
    skill_level: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUserSportPreferences(BaseModel):
    user_id: int = Field(...)
    sport_name: str = Field(..., max_length=50)
    skill_level: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatMessages(BaseModel):
    game_id: int = Field(...)
    sender_user_id: int = Field(...)
    message: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    game_id: int = Field(...)
    sender_user_id: int = Field(...)
    message: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: int = Field(...)
    type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    message: Optional[str]=None
    data: Optional[str]=None
    read_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUserSportPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    sport_name: str = Field(..., max_length=50)
    skill_level: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameParticipants(BaseModel):
    game_id: int = Field(...)
    user_id: int = Field(...)
    status: Optional[str]=None
    joined_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameParticipantsId(BaseModel):
    id: str = Field(..., max_length=100)
    game_id: int = Field(...)
    user_id: int = Field(...)
    status: Optional[str]=None
    joined_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    message: Optional[str]=None
    data: Optional[str]=None
    read_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    bio: Optional[str]=None
    profile_photo_url: Optional[str]=None
    city: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    average_rating: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    bio: Optional[str]=None
    profile_photo_url: Optional[str]=None
    city: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    average_rating: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRatings(BaseModel):
    game_id: Union[int, float] = Field(...)
    rater_user_id: Union[int, float] = Field(...)
    rated_user_id: Union[int, float] = Field(...)
    score: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRatingsId(BaseModel):
    id: str = Field(..., max_length=100)
    game_id: Union[int, float] = Field(...)
    rater_user_id: Union[int, float] = Field(...)
    rated_user_id: Union[int, float] = Field(...)
    score: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGames(BaseModel):
    host_user_id: Union[int, float] = Field(...)
    sport_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    location_name: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    scheduled_at_dt: str = Field(..., max_length=100)
    duration_minutes: Optional[Union[int, float]]=None
    skill_level: Optional[str]=None
    max_players: Optional[Union[int, float]]=None
    current_players: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGamesId(BaseModel):
    id: str = Field(..., max_length=100)
    host_user_id: Union[int, float] = Field(...)
    sport_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    location_name: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    scheduled_at_dt: str = Field(..., max_length=100)
    duration_minutes: Optional[Union[int, float]]=None
    skill_level: Optional[str]=None
    max_players: Optional[Union[int, float]]=None
    current_players: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetGamesIdQueryParams(BaseModel):
    """Query parameter validation for get_games_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSportPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_sport_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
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


class DeleteUserSportPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_sport_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRatingsIdQueryParams(BaseModel):
    """Query parameter validation for get_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRatingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGamesIdQueryParams(BaseModel):
    """Query parameter validation for delete_games_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
