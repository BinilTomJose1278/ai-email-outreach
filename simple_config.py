"""
Simple configuration for AI-Powered Email Outreach System
"""
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    """Application configuration settings"""
    
    # Microsoft Graph API Configuration
    CLIENT_ID: str = os.getenv("MICROSOFT_CLIENT_ID", "demo_client_id")
    CLIENT_SECRET: str = os.getenv("MICROSOFT_CLIENT_SECRET", "demo_client_secret")
    TENANT_ID: str = os.getenv("MICROSOFT_TENANT_ID", "demo_tenant_id")
    REDIRECT_URI: str = os.getenv("REDIRECT_URI", "http://localhost:5000/callback")
    
    # OpenAI Configuration
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "demo_openai_key")
    GPT_MODEL: str = os.getenv("GPT_MODEL", "gpt-4")
    
    # Google Sheets Configuration
    GOOGLE_CREDENTIALS_FILE: str = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")
    SPREADSHEET_ID: str = os.getenv("SPREADSHEET_ID", "demo_spreadsheet_id")
    
    # Email Configuration
    SENDER_EMAIL: str = os.getenv("SENDER_EMAIL", "demo@company.com")
    COMPANY_NAME: str = os.getenv("COMPANY_NAME", "Your Company")
    EMAIL_SIGNATURE: str = os.getenv("EMAIL_SIGNATURE", "Best regards,\nYour Name")
    
    # Campaign Settings
    MAX_EMAILS_PER_DAY: int = 50
    FOLLOW_UP_DELAY_DAYS: int = 3
    MAX_FOLLOW_UPS: int = 3
    
    # Lead Scoring Configuration
    HIGH_PRIORITY_KEYWORDS: List[str] = ["CEO", "CTO", "Founder", "Director", "VP", "President"]
    ENGAGEMENT_WEIGHTS: Dict[str, float] = {
        "email_open": 1.0,
        "link_click": 3.0,
        "reply": 10.0,
        "meeting_scheduled": 25.0,
        "conversion": 50.0
    }
    
    # Database Configuration
    DATABASE_URL: str = "sqlite:///./email_outreach.db"
    
    # Flask Configuration
    SECRET_KEY: str = "your-secret-key-here"
    DEBUG: bool = True
    
    # Override with environment variables if they exist
    def __init__(self):
        self.CLIENT_ID = os.getenv("MICROSOFT_CLIENT_ID", self.CLIENT_ID)
        self.CLIENT_SECRET = os.getenv("MICROSOFT_CLIENT_SECRET", self.CLIENT_SECRET)
        self.TENANT_ID = os.getenv("MICROSOFT_TENANT_ID", self.TENANT_ID)
        self.REDIRECT_URI = os.getenv("REDIRECT_URI", self.REDIRECT_URI)
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", self.OPENAI_API_KEY)
        self.GPT_MODEL = os.getenv("GPT_MODEL", self.GPT_MODEL)
        self.GOOGLE_CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS_FILE", self.GOOGLE_CREDENTIALS_FILE)
        self.SPREADSHEET_ID = os.getenv("SPREADSHEET_ID", self.SPREADSHEET_ID)
        self.SENDER_EMAIL = os.getenv("SENDER_EMAIL", self.SENDER_EMAIL)
        self.COMPANY_NAME = os.getenv("COMPANY_NAME", self.COMPANY_NAME)
        self.EMAIL_SIGNATURE = os.getenv("EMAIL_SIGNATURE", self.EMAIL_SIGNATURE)
        self.MAX_EMAILS_PER_DAY = int(os.getenv("MAX_EMAILS_PER_DAY", self.MAX_EMAILS_PER_DAY))
        self.FOLLOW_UP_DELAY_DAYS = int(os.getenv("FOLLOW_UP_DELAY_DAYS", self.FOLLOW_UP_DELAY_DAYS))
        self.MAX_FOLLOW_UPS = int(os.getenv("MAX_FOLLOW_UPS", self.MAX_FOLLOW_UPS))
        self.DATABASE_URL = os.getenv("DATABASE_URL", self.DATABASE_URL)
        self.SECRET_KEY = os.getenv("SECRET_KEY", self.SECRET_KEY)
        self.DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# Email Templates
EMAIL_TEMPLATES = {
    "cold_outreach": {
        "subject_templates": [
            "Quick question about {company_name}",
            "Partnership opportunity with {company_name}",
            "How {company_name} can help with {pain_point}",
            "Quick question about your {industry} challenges"
        ],
        "body_templates": [
            "Hi {first_name},\n\nI noticed {company_name} is doing great work in {industry}. I'd love to share how we've helped similar companies with {pain_point}.\n\nWould you be open to a quick 15-minute call this week?\n\nBest regards,\n{your_name}",
            "Hello {first_name},\n\nI came across {company_name} and was impressed by your recent {company_news}. We've been helping companies in {industry} solve {pain_point}.\n\nWould you be interested in a brief conversation about how we might help {company_name}?\n\nBest,\n{your_name}"
        ]
    },
    "follow_up": {
        "subject_templates": [
            "Following up on {original_subject}",
            "Quick follow-up about {company_name}",
            "Still interested in helping {company_name}?"
        ],
        "body_templates": [
            "Hi {first_name},\n\nI wanted to follow up on my previous email about helping {company_name} with {pain_point}.\n\nI understand you're busy, but I believe we could provide significant value. Would you be open to a brief call?\n\nBest regards,\n{your_name}",
            "Hello {first_name},\n\nI hope this email finds you well. I wanted to reach out again regarding the opportunity to help {company_name} with {pain_point}.\n\nIf you're not interested, no worries at all. Just let me know and I'll remove you from my follow-up list.\n\nBest,\n{your_name}"
        ]
    }
}

# Industry Insights
INDUSTRY_INSIGHTS = {
    "technology": {
        "pain_points": ["scalability", "security", "digital transformation", "cloud migration"],
        "trends": ["AI adoption", "remote work", "cybersecurity", "automation"],
        "keywords": ["innovation", "efficiency", "growth", "digital"]
    },
    "healthcare": {
        "pain_points": ["patient care", "compliance", "cost reduction", "data management"],
        "trends": ["telemedicine", "AI diagnostics", "patient engagement", "interoperability"],
        "keywords": ["quality", "safety", "outcomes", "efficiency"]
    },
    "finance": {
        "pain_points": ["regulatory compliance", "fraud prevention", "customer experience", "risk management"],
        "trends": ["fintech", "blockchain", "open banking", "AI-powered analytics"],
        "keywords": ["security", "compliance", "growth", "innovation"]
    },
    "retail": {
        "pain_points": ["customer experience", "inventory management", "omnichannel", "competition"],
        "trends": ["e-commerce", "personalization", "sustainability", "social commerce"],
        "keywords": ["growth", "customer satisfaction", "efficiency", "innovation"]
    }
}

# Lead Scoring Criteria
LEAD_SCORING_CRITERIA = {
    "company_size": {
        "startup": 1,
        "small": 2,
        "medium": 3,
        "large": 4,
        "enterprise": 5
    },
    "job_title": {
        "CEO": 10,
        "CTO": 9,
        "Founder": 9,
        "VP": 8,
        "Director": 7,
        "Manager": 5,
        "Other": 3
    },
    "industry": {
        "technology": 5,
        "healthcare": 4,
        "finance": 4,
        "retail": 3,
        "manufacturing": 3,
        "other": 2
    },
    "engagement": {
        "email_open": 1,
        "link_click": 3,
        "reply": 10,
        "meeting_scheduled": 25,
        "conversion": 50
    }
}

# Create settings instance
settings = Settings()
