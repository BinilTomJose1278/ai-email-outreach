"""
Configuration settings for AI-Powered Email Outreach System
"""
import os
from typing import List, Dict, Any
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application configuration settings"""
    
    # Microsoft Graph API Configuration
    CLIENT_ID: str = Field("demo_client_id", env="MICROSOFT_CLIENT_ID")
    CLIENT_SECRET: str = Field("demo_client_secret", env="MICROSOFT_CLIENT_SECRET")
    TENANT_ID: str = Field("demo_tenant_id", env="MICROSOFT_TENANT_ID")
    REDIRECT_URI: str = Field("http://localhost:8080/callback", env="REDIRECT_URI")
    
    # OpenAI Configuration
    OPENAI_API_KEY: str = Field("demo_openai_key", env="OPENAI_API_KEY")
    GPT_MODEL: str = Field("gpt-4", env="GPT_MODEL")
    
    # Google Sheets Configuration
    GOOGLE_CREDENTIALS_FILE: str = Field("credentials.json", env="GOOGLE_CREDENTIALS_FILE")
    SPREADSHEET_ID: str = Field("demo_spreadsheet_id", env="SPREADSHEET_ID")
    
    # Email Configuration
    SENDER_EMAIL: str = Field("demo@company.com", env="SENDER_EMAIL")
    COMPANY_NAME: str = Field("Your Company", env="COMPANY_NAME")
    EMAIL_SIGNATURE: str = Field("Best regards,\nYour Name", env="EMAIL_SIGNATURE")
    
    # Campaign Settings
    MAX_EMAILS_PER_DAY: int = Field(50, env="MAX_EMAILS_PER_DAY")
    FOLLOW_UP_DELAY_DAYS: int = Field(3, env="FOLLOW_UP_DELAY_DAYS")
    MAX_FOLLOW_UPS: int = Field(3, env="MAX_FOLLOW_UPS")
    
    # Lead Scoring Configuration
    HIGH_PRIORITY_KEYWORDS: List[str] = Field(
        default=["CEO", "CTO", "Founder", "Director", "VP", "President"]
    )
    ENGAGEMENT_WEIGHTS: Dict[str, float] = Field(
        default={
            "email_open": 1.0,
            "link_click": 3.0,
            "reply": 10.0,
            "meeting_scheduled": 25.0,
            "conversion": 50.0
        }
    )
    
    # Database Configuration
    DATABASE_URL: str = Field("sqlite:///./email_outreach.db", env="DATABASE_URL")
    
    # Flask Configuration
    SECRET_KEY: str = Field("your-secret-key-here", env="SECRET_KEY")
    DEBUG: bool = Field(False, env="DEBUG")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Email templates with AI personalization placeholders
EMAIL_TEMPLATES = {
    "initial_outreach": {
        "subject": "Quick question about {company_name}'s {pain_point}",
        "body": """
Hi {first_name},

I noticed {company_name} is in the {industry} space. I've been following your work on {recent_achievement} - impressive stuff!

I'm reaching out because I've helped similar companies in {industry} solve {pain_point} challenges, often resulting in {benefit}.

Would you be open to a brief 15-minute call this week to discuss how {company_name} might benefit from this approach?

{email_signature}
        """.strip()
    },
    
    "follow_up_1": {
        "subject": "Following up on {pain_point} solution",
        "body": """
Hi {first_name},

I wanted to follow up on my previous email about {pain_point} solutions for {company_name}.

I understand you're probably busy, but I thought you might be interested in this case study from a similar {industry} company that achieved {benefit} using our approach.

Would you like me to send over the details?

{email_signature}
        """.strip()
    },
    
    "follow_up_2": {
        "subject": "Last attempt - {company_name}",
        "body": """
Hi {first_name},

I know you're swamped, so I'll keep this brief.

I've been working with {industry} companies to solve {pain_point}, and the results have been remarkable.

If this isn't the right time, no worries at all. I'll remove you from my follow-up list.

But if you're curious about how we've helped companies like {company_name} achieve {benefit}, I'd love to share a quick 5-minute overview.

{email_signature}
        """.strip()
    }
}

# Industry-specific pain points and benefits for AI personalization
INDUSTRY_INSIGHTS = {
    "technology": {
        "pain_points": [
            "scaling development teams efficiently",
            "reducing time-to-market for new products",
            "improving code quality and reducing bugs",
            "managing technical debt",
            "optimizing cloud infrastructure costs"
        ],
        "benefits": [
            "40% faster development cycles",
            "60% reduction in production bugs",
            "30% cost savings on infrastructure",
            "50% improvement in team productivity"
        ]
    },
    "healthcare": {
        "pain_points": [
            "patient data management and compliance",
            "streamlining administrative processes",
            "improving patient outcomes",
            "reducing operational costs",
            "enhancing care coordination"
        ],
        "benefits": [
            "25% reduction in administrative overhead",
            "40% improvement in patient satisfaction",
            "30% faster diagnosis times",
            "20% cost reduction in operations"
        ]
    },
    "finance": {
        "pain_points": [
            "fraud detection and prevention",
            "regulatory compliance management",
            "customer onboarding automation",
            "risk assessment and management",
            "operational efficiency improvements"
        ],
        "benefits": [
            "90% reduction in false positives",
            "50% faster compliance reporting",
            "70% improvement in onboarding speed",
            "35% reduction in operational costs"
        ]
    },
    "retail": {
        "pain_points": [
            "inventory management optimization",
            "customer experience personalization",
            "supply chain visibility",
            "demand forecasting accuracy",
            "omnichannel integration"
        ],
        "benefits": [
            "30% reduction in stockouts",
            "45% increase in customer engagement",
            "25% improvement in forecast accuracy",
            "40% boost in cross-channel sales"
        ]
    }
}

# Lead scoring criteria
LEAD_SCORING_CRITERIA = {
    "company_size": {
        "startup": 1,
        "small": 2,
        "medium": 3,
        "large": 4,
        "enterprise": 5
    },
    "role_seniority": {
        "intern": 1,
        "junior": 2,
        "mid": 3,
        "senior": 4,
        "executive": 5,
        "c_level": 6
    },
    "industry_match": {
        "exact": 3,
        "related": 2,
        "different": 1
    },
    "engagement_level": {
        "none": 0,
        "low": 1,
        "medium": 2,
        "high": 3,
        "very_high": 4
    }
}

settings = Settings()
