"""
Microsoft Outlook API Integration for AI-Powered Email Outreach
Handles authentication, email sending, and engagement tracking
"""
import json
import time
import base64
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import requests
from msal import ConfidentialClientApplication
from loguru import logger
import sqlite3
from simple_config import settings


class OutlookClient:
    """Microsoft Graph API client for Outlook email operations"""
    
    def __init__(self):
        self.client_id = settings.CLIENT_ID
        self.client_secret = settings.CLIENT_SECRET
        self.tenant_id = settings.TENANT_ID
        self.redirect_uri = settings.REDIRECT_URI
        self.scope = ["https://graph.microsoft.com/.default"]
        
        # Initialize MSAL app
        self.app = ConfidentialClientApplication(
            client_id=self.client_id,
            client_credential=self.client_secret,
            authority=f"https://login.microsoftonline.com/{self.tenant_id}"
        )
        
        self.access_token = None
        self.token_expires_at = None
        
        # Initialize database
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database for tracking emails and engagement"""
        conn = sqlite3.connect('email_outreach.db')
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS email_campaigns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaign_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active',
                total_emails INTEGER DEFAULT 0,
                sent_emails INTEGER DEFAULT 0,
                opened_emails INTEGER DEFAULT 0,
                replied_emails INTEGER DEFAULT 0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                first_name TEXT,
                last_name TEXT,
                company TEXT,
                title TEXT,
                industry TEXT,
                company_size TEXT,
                lead_score INTEGER DEFAULT 0,
                status TEXT DEFAULT 'new',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_contacted TIMESTAMP,
                engagement_score REAL DEFAULT 0.0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS email_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id INTEGER,
                campaign_id INTEGER,
                email_type TEXT,
                subject TEXT,
                sent_at TIMESTAMP,
                opened_at TIMESTAMP,
                replied_at TIMESTAMP,
                link_clicked_at TIMESTAMP,
                status TEXT DEFAULT 'sent',
                FOREIGN KEY (lead_id) REFERENCES leads (id),
                FOREIGN KEY (campaign_id) REFERENCES email_campaigns (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def authenticate(self) -> bool:
        """Authenticate with Microsoft Graph API"""
        try:
            result = self.app.acquire_token_silent(self.scope, account=None)
            
            if not result:
                logger.info("No cached token found, acquiring new token...")
                result = self.app.acquire_token_for_client(scopes=self.scope)
            
            if "access_token" in result:
                self.access_token = result["access_token"]
                self.token_expires_at = datetime.now() + timedelta(seconds=result.get("expires_in", 3600))
                logger.success("Successfully authenticated with Microsoft Graph API")
                return True
            else:
                logger.error(f"Authentication failed: {result.get('error_description', 'Unknown error')}")
                return False
                
        except Exception as e:
            logger.error(f"Authentication error: {str(e)}")
            return False
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers for API requests"""
        if not self.access_token or (self.token_expires_at and datetime.now() >= self.token_expires_at):
            if not self.authenticate():
                raise Exception("Failed to authenticate with Microsoft Graph API")
        
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    def send_email(self, to_email: str, subject: str, body: str, 
                   lead_id: int = None, campaign_id: int = None, 
                   email_type: str = "outreach") -> bool:
        """Send email via Microsoft Graph API"""
        try:
            headers = self._get_headers()
            
            # Create email message
            message = {
                "message": {
                    "subject": subject,
                    "body": {
                        "contentType": "HTML",
                        "content": body
                    },
                    "toRecipients": [
                        {
                            "emailAddress": {
                                "address": to_email
                            }
                        }
                    ]
                },
                "saveToSentItems": True
            }
            
            # Send email
            url = f"https://graph.microsoft.com/v1.0/users/{settings.SENDER_EMAIL}/sendMail"
            response = requests.post(url, headers=headers, json=message)
            
            if response.status_code == 202:
                # Log email in database
                self._log_email(lead_id, campaign_id, email_type, subject, to_email)
                logger.success(f"Email sent successfully to {to_email}")
                return True
            else:
                logger.error(f"Failed to send email: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return False
    
    def _log_email(self, lead_id: int, campaign_id: int, email_type: str, 
                   subject: str, to_email: str):
        """Log email in database"""
        conn = sqlite3.connect('email_outreach.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO email_logs (lead_id, campaign_id, email_type, subject, sent_at, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (lead_id, campaign_id, email_type, subject, datetime.now(), 'sent'))
        
        # Update lead's last contacted time
        if lead_id:
            cursor.execute('''
                UPDATE leads SET last_contacted = ? WHERE id = ?
            ''', (datetime.now(), lead_id))
        
        # Update campaign stats
        if campaign_id:
            cursor.execute('''
                UPDATE email_campaigns SET sent_emails = sent_emails + 1 WHERE id = ?
            ''', (campaign_id,))
        
        conn.commit()
        conn.close()
    
    def get_email_engagement(self, message_id: str) -> Dict[str, Any]:
        """Get email engagement data (opens, clicks, replies)"""
        try:
            headers = self._get_headers()
            
            # Get message details
            url = f"https://graph.microsoft.com/v1.0/me/messages/{message_id}"
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                message = response.json()
                
                # Extract engagement data
                engagement = {
                    "is_read": message.get("isRead", False),
                    "received_datetime": message.get("receivedDateTime"),
                    "has_attachments": message.get("hasAttachments", False),
                    "importance": message.get("importance", "normal"),
                    "internet_message_id": message.get("internetMessageId")
                }
                
                return engagement
            else:
                logger.error(f"Failed to get email engagement: {response.status_code}")
                return {}
                
        except Exception as e:
            logger.error(f"Error getting email engagement: {str(e)}")
            return {}
    
    def create_campaign(self, campaign_name: str) -> int:
        """Create a new email campaign"""
        conn = sqlite3.connect('email_outreach.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO email_campaigns (campaign_name)
            VALUES (?)
        ''', (campaign_name,))
        
        campaign_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Created campaign: {campaign_name} (ID: {campaign_id})")
        return campaign_id
    
    def add_lead(self, email: str, first_name: str = None, last_name: str = None,
                 company: str = None, title: str = None, industry: str = None,
                 company_size: str = None) -> int:
        """Add a new lead to the database"""
        conn = sqlite3.connect('email_outreach.db')
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO leads 
                (email, first_name, last_name, company, title, industry, company_size)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (email, first_name, last_name, company, title, industry, company_size))
            
            lead_id = cursor.lastrowid
            conn.commit()
            
            logger.info(f"Added lead: {email} (ID: {lead_id})")
            return lead_id
            
        except Exception as e:
            logger.error(f"Error adding lead: {str(e)}")
            return None
        finally:
            conn.close()
    
    def get_leads_for_campaign(self, campaign_id: int, limit: int = 50) -> List[Dict]:
        """Get leads for a specific campaign"""
        conn = sqlite3.connect('email_outreach.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT l.*, 
                   COUNT(el.id) as email_count,
                   MAX(el.sent_at) as last_email_sent
            FROM leads l
            LEFT JOIN email_logs el ON l.id = el.lead_id AND el.campaign_id = ?
            WHERE l.status = 'new' OR l.status = 'active'
            GROUP BY l.id
            ORDER BY l.lead_score DESC, l.created_at ASC
            LIMIT ?
        ''', (campaign_id, limit))
        
        columns = [description[0] for description in cursor.description]
        leads = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        return leads
    
    def update_lead_engagement(self, lead_id: int, engagement_type: str, 
                              engagement_value: float = 1.0):
        """Update lead engagement score"""
        conn = sqlite3.connect('email_outreach.db')
        cursor = conn.cursor()
        
        # Get current engagement score
        cursor.execute('SELECT engagement_score FROM leads WHERE id = ?', (lead_id,))
        current_score = cursor.fetchone()[0] or 0.0
        
        # Calculate new score based on engagement type
        weight = settings.ENGAGEMENT_WEIGHTS.get(engagement_type, 1.0)
        new_score = current_score + (weight * engagement_value)
        
        # Update engagement score
        cursor.execute('''
            UPDATE leads SET engagement_score = ? WHERE id = ?
        ''', (new_score, lead_id))
        
        # Update lead status based on engagement
        if new_score >= 10:
            cursor.execute('''
                UPDATE leads SET status = 'hot' WHERE id = ?
            ''', (lead_id,))
        elif new_score >= 5:
            cursor.execute('''
                UPDATE leads SET status = 'warm' WHERE id = ?
            ''', (lead_id,))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Updated engagement for lead {lead_id}: {engagement_type} (+{weight})")
    
    def get_campaign_stats(self, campaign_id: int) -> Dict[str, Any]:
        """Get campaign statistics"""
        conn = sqlite3.connect('email_outreach.db')
        cursor = conn.cursor()
        
        # Get campaign info
        cursor.execute('SELECT * FROM email_campaigns WHERE id = ?', (campaign_id,))
        campaign = cursor.fetchone()
        
        if not campaign:
            return {}
        
        # Get email statistics
        cursor.execute('''
            SELECT 
                COUNT(*) as total_emails,
                COUNT(CASE WHEN opened_at IS NOT NULL THEN 1 END) as opened_emails,
                COUNT(CASE WHEN replied_at IS NOT NULL THEN 1 END) as replied_emails,
                COUNT(CASE WHEN link_clicked_at IS NOT NULL THEN 1 END) as clicked_emails
            FROM email_logs 
            WHERE campaign_id = ?
        ''', (campaign_id,))
        
        stats = cursor.fetchone()
        
        # Get lead statistics
        cursor.execute('''
            SELECT 
                COUNT(*) as total_leads,
                COUNT(CASE WHEN status = 'hot' THEN 1 END) as hot_leads,
                COUNT(CASE WHEN status = 'warm' THEN 1 END) as warm_leads,
                AVG(engagement_score) as avg_engagement
            FROM leads l
            JOIN email_logs el ON l.id = el.lead_id
            WHERE el.campaign_id = ?
        ''', (campaign_id,))
        
        lead_stats = cursor.fetchone()
        
        conn.close()
        
        return {
            "campaign_id": campaign_id,
            "campaign_name": campaign[1],
            "total_emails": stats[0],
            "opened_emails": stats[1],
            "replied_emails": stats[2],
            "clicked_emails": stats[3],
            "open_rate": (stats[1] / stats[0] * 100) if stats[0] > 0 else 0,
            "reply_rate": (stats[2] / stats[0] * 100) if stats[0] > 0 else 0,
            "click_rate": (stats[3] / stats[0] * 100) if stats[0] > 0 else 0,
            "total_leads": lead_stats[0],
            "hot_leads": lead_stats[1],
            "warm_leads": lead_stats[2],
            "avg_engagement": lead_stats[3] or 0
        }
