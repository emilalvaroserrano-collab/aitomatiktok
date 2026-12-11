from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, HttpUrl, StringConstraints, field_validator

Key = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Score = Annotated[float, Field(ge=0, le=100, allow_inf_nan=False)]


class AccountInput(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    username: str = Field(default="", pattern=r"^@?[\w.]{0,35}$")
    market: str = Field(default="PH", pattern=r"^[A-Z]{2}$")
    kind: Literal["Affiliate Creator", "Seller", "Seller and Creator"] = "Affiliate Creator"
    profile_url: HttpUrl | Literal[""] = ""
    showcase_url: HttpUrl | Literal[""] = ""


WEIGHTS = {"video": 30, "product": 25, "creative": 20, "affiliate": 15, "competition": 10}


class Preferences(BaseModel):
    daily_target: int = Field(default=20, ge=1, le=20)
    max_backlog: int = Field(default=30, ge=1, le=120)
    research_time: str = Field(default="08:00", pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
    monthly_target: int = Field(default=5000, ge=0, le=10_000_000)
    weights: dict[str, int] = Field(default_factory=lambda: WEIGHTS.copy())

    @field_validator("weights")
    @classmethod
    def check_weights(cls, value):
        if value.keys() != WEIGHTS.keys() or min(value.values()) < 0 or sum(value.values()) != 100:
            raise ValueError("Provide all five nonnegative weights totaling 100.")
        return value


class CredentialInput(BaseModel):
    app_key: str = Field(default="", max_length=512)
    app_secret: str = Field(default="", max_length=512)
    access_token: str = Field(default="", max_length=4096)
    refresh_token: str = Field(default="", max_length=4096)
    shop_cipher: str = Field(default="", max_length=1024)
    shop_id: str = Field(default="", max_length=100)
    creator_id: str = Field(default="", max_length=100)


class DeveloperCredentialInput(BaseModel):
    client_key: str = Field(default="", max_length=512)
    client_secret: str = Field(default="", max_length=512)


class ProviderInput(BaseModel):
    url: HttpUrl
    model: str = Field(default="", max_length=200)


class Evidence(BaseModel):
    id: Key
    creator: str = Field(default="", max_length=150)
    observed_at: datetime
    url: HttpUrl | None = None
    observation: str = Field(min_length=5, max_length=400)
    views: int | None = Field(default=None, ge=0)
    traffic: Literal["organic", "paid", "unknown"] = "unknown"
    format: str = Field(default="", max_length=80)

    @field_validator("observed_at")
    @classmethod
    def require_timezone(cls, value):
        if value.utcoffset() is None:
            raise ValueError("Evidence timestamps must include a timezone.")
        return value


class Candidate(BaseModel):
    product_id: Key
    title: str = Field(min_length=2, max_length=90)
    seller: str = Field(min_length=1, max_length=100)
    category: Key
    topic: Key
    problem: str = Field(min_length=5, max_length=120)
    verified_fact: str = Field(min_length=5, max_length=75)
    source_label: Key
    product_url: HttpUrl | None = None
    price: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    currency: Literal["PHP", "USD"] = "PHP"
    commission_rate: float | None = Field(default=None, ge=0, le=100, allow_inf_nan=False)
    in_stock: bool | None = None
    eligible: bool | None = None
    evidence: list[Evidence] = Field(default_factory=list, max_length=15)
    video: Score | None = None
    product: Score | None = None
    creative: Score | None = None
    affiliate: Score | None = None
    competition: Score | None = None


class EvidenceImport(BaseModel):
    candidates: list[Candidate] = Field(min_length=1, max_length=200)

    @field_validator("candidates")
    @classmethod
    def unique_products(cls, items):
        if len({item.product_id for item in items}) != len(items):
            raise ValueError("Each product must appear once in a report.")
        return items


class BlueprintEdit(BaseModel):
    caption: str = Field(min_length=1, max_length=1400)


class ManualPublication(BaseModel):
    video_url: HttpUrl
    product_anchor_checked: Literal[True]


class Schedule(BaseModel):
    at: datetime
