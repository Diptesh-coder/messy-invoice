from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

class ExpenseCategory(str, Enum):
    SOFTWARE = "Software & SaaS"
    TRAVEL = "Travel & Lodging"
    MARKETING = "Marketing & Ads"
    OFFICE = "Office Supplies"
    UNKNOWN = "Unclassified"

class ExtractedRecord(BaseModel):
    vendor_normalized: str = Field(..., description="Standardized legal/common vendor name, e.g. 'Amazon Web Services'")
    transaction_date: str = Field(..., description="ISO 8601 format YYYY-MM-DD")
    amount_usd: float = Field(..., gt=0, description="Numeric total in USD without currency symbols")
    category: ExpenseCategory
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Model certainty from 0.0 to 1.0")
    transformation_notes: List[str] = Field(
        default_factory=list,
        description="Brief notes on what was cleaned (e.g., 'converted INR to USD', 'mapped AMZN to Amazon')"
    )
    needs_human_review: bool = Field(..., description="True if data was ambiguous, illegible, or guessed")