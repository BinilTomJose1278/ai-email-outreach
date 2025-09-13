"""
Database initialization script for AI-Powered Email Outreach System
"""
import sqlite3
import os
from datetime import datetime

def init_database():
    """Initialize the SQLite database with required tables"""
    db_path = "email_outreach.db"
    
    # Remove existing database if it exists
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"Removed existing database: {db_path}")
    
    # Create new database with WAL mode for better concurrency
    conn = sqlite3.connect(db_path, timeout=60.0)
    cursor = conn.cursor()
    
    # Enable WAL mode for better concurrency
    cursor.execute('PRAGMA journal_mode=WAL')
    cursor.execute('PRAGMA synchronous=NORMAL')
    cursor.execute('PRAGMA cache_size=10000')
    cursor.execute('PRAGMA temp_store=MEMORY')
    print("Database configured with WAL mode for better concurrency")
    
    # Create email_campaigns table
    cursor.execute('''
        CREATE TABLE email_campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            subject_line TEXT NOT NULL,
            email_template TEXT NOT NULL,
            target_audience TEXT,
            status TEXT DEFAULT 'draft',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_emails_sent INTEGER DEFAULT 0,
            open_rate REAL DEFAULT 0.0,
            click_rate REAL DEFAULT 0.0,
            reply_rate REAL DEFAULT 0.0
        )
    ''')
    
    # Create leads table
    cursor.execute('''
        CREATE TABLE leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            company TEXT,
            job_title TEXT,
            industry TEXT,
            phone TEXT,
            linkedin_url TEXT,
            lead_score INTEGER DEFAULT 0,
            engagement_score INTEGER DEFAULT 0,
            status TEXT DEFAULT 'new',
            source TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_contacted TIMESTAMP,
            campaign_id INTEGER,
            FOREIGN KEY (campaign_id) REFERENCES email_campaigns (id)
        )
    ''')
    
    # Create email_logs table
    cursor.execute('''
        CREATE TABLE email_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL,
            campaign_id INTEGER,
            email_type TEXT NOT NULL,
            subject TEXT NOT NULL,
            content TEXT NOT NULL,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'sent',
            open_count INTEGER DEFAULT 0,
            click_count INTEGER DEFAULT 0,
            reply_received BOOLEAN DEFAULT FALSE,
            FOREIGN KEY (lead_id) REFERENCES leads (id),
            FOREIGN KEY (campaign_id) REFERENCES email_campaigns (id)
        )
    ''')
    
    # Create engagement_events table
    cursor.execute('''
        CREATE TABLE engagement_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL,
            email_log_id INTEGER,
            event_type TEXT NOT NULL,
            event_data TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (lead_id) REFERENCES leads (id),
            FOREIGN KEY (email_log_id) REFERENCES email_logs (id)
        )
    ''')
    
    # Insert sample data
    insert_sample_data(cursor)
    
    conn.commit()
    conn.close()
    print(f"Database initialized successfully: {db_path}")

def insert_sample_data(cursor):
    """Insert sample data for demonstration"""
    
    # Insert sample campaigns
    campaigns = [
        ('Tech Startup Outreach', 'Quick question about your startup', 'Hi {first_name}, I noticed {company} is doing great work...', 'tech_startups', 'active'),
        ('Healthcare Partnership', 'Partnership opportunity', 'Hello {first_name}, I came across {company}...', 'healthcare', 'draft'),
        ('Finance Solutions', 'How we can help with compliance', 'Hi {first_name}, We specialize in helping finance companies...', 'finance', 'completed')
    ]
    
    cursor.executemany('''
        INSERT INTO email_campaigns (name, subject_line, email_template, target_audience, status)
        VALUES (?, ?, ?, ?, ?)
    ''', campaigns)
    
    # Insert sample leads
    leads = [
        ('John', 'Smith', 'john.smith@techcorp.com', 'TechCorp', 'CEO', 'technology', '+1-555-0123', 'https://linkedin.com/in/johnsmith', 85, 12, 'hot', 'linkedin', 'Very interested in our solution'),
        ('Sarah', 'Johnson', 'sarah.j@healthplus.com', 'HealthPlus', 'CTO', 'healthcare', '+1-555-0124', 'https://linkedin.com/in/sarahjohnson', 78, 8, 'warm', 'website', 'Looking for healthcare solutions'),
        ('Mike', 'Davis', 'mike.davis@financegroup.com', 'Finance Group', 'VP of Technology', 'finance', '+1-555-0125', 'https://linkedin.com/in/mikedavis', 72, 5, 'warm', 'referral', 'Referred by existing client'),
        ('Lisa', 'Wilson', 'lisa.wilson@retailco.com', 'RetailCo', 'Director of IT', 'retail', '+1-555-0126', 'https://linkedin.com/in/lisawilson', 65, 3, 'cold', 'cold_call', 'Not very responsive'),
        ('David', 'Brown', 'david.brown@startup.io', 'StartupIO', 'Founder', 'technology', '+1-555-0127', 'https://linkedin.com/in/davidbrown', 92, 15, 'hot', 'conference', 'Met at tech conference')
    ]
    
    cursor.executemany('''
        INSERT INTO leads (first_name, last_name, email, company, job_title, industry, phone, linkedin_url, lead_score, engagement_score, status, source, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', leads)
    
    # Insert sample email logs
    email_logs = [
        (1, 1, 'initial', 'Quick question about TechCorp', 'Hi John, I noticed TechCorp is doing great work...', 'sent', 1, 0, False),
        (2, 1, 'initial', 'Partnership opportunity with HealthPlus', 'Hello Sarah, I came across HealthPlus...', 'sent', 0, 0, False),
        (3, 2, 'follow_up', 'Following up on our conversation', 'Hi Mike, I wanted to follow up...', 'sent', 1, 1, True),
        (4, 1, 'initial', 'How we can help RetailCo', 'Hi Lisa, We specialize in helping retail companies...', 'sent', 0, 0, False),
        (5, 1, 'initial', 'Quick question about StartupIO', 'Hi David, I noticed StartupIO is doing great work...', 'sent', 2, 1, False)
    ]
    
    cursor.executemany('''
        INSERT INTO email_logs (lead_id, campaign_id, email_type, subject, content, status, open_count, click_count, reply_received)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', email_logs)
    
    # Insert sample engagement events
    engagement_events = [
        (1, 1, 'email_open', '{"timestamp": "2025-09-13T10:00:00Z"}'),
        (3, 3, 'email_open', '{"timestamp": "2025-09-13T11:00:00Z"}'),
        (3, 3, 'link_click', '{"timestamp": "2025-09-13T11:05:00Z", "link": "https://example.com/demo"}'),
        (3, 3, 'reply', '{"timestamp": "2025-09-13T14:30:00Z", "content": "Thanks for reaching out..."}'),
        (5, 5, 'email_open', '{"timestamp": "2025-09-13T15:00:00Z"}'),
        (5, 5, 'email_open', '{"timestamp": "2025-09-13T16:00:00Z"}'),
        (5, 5, 'link_click', '{"timestamp": "2025-09-13T16:05:00Z", "link": "https://example.com/pricing"}')
    ]
    
    cursor.executemany('''
        INSERT INTO engagement_events (lead_id, email_log_id, event_type, event_data)
        VALUES (?, ?, ?, ?)
    ''', engagement_events)
    
    print("Sample data inserted successfully")

if __name__ == "__main__":
    init_database()
