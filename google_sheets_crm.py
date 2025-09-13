"""
Google Sheets Integration for CRM Functionality
Acts as a lightweight CRM system for lead management and campaign tracking
"""
import os
import json
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import pandas as pd
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from loguru import logger
from simple_config import settings


class GoogleSheetsCRM:
    """Google Sheets-based CRM system for lead management"""
    
    # Google Sheets API scopes
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    
    def __init__(self):
        self.spreadsheet_id = settings.SPREADSHEET_ID
        self.credentials_file = settings.GOOGLE_CREDENTIALS_FILE
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API"""
        creds = None
        token_file = 'token.json'
        
        # Load existing credentials
        if os.path.exists(token_file):
            creds = Credentials.from_authorized_user_file(token_file, self.SCOPES)
        
        # If no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    logger.error(f"Credentials file not found: {self.credentials_file}")
                    return
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(token_file, 'w') as token:
                token.write(creds.to_json())
        
        try:
            self.service = build('sheets', 'v4', credentials=creds)
            logger.success("Successfully authenticated with Google Sheets API")
        except Exception as e:
            logger.error(f"Failed to authenticate with Google Sheets: {str(e)}")
    
    def create_crm_sheets(self):
        """Create the initial CRM sheet structure"""
        try:
            # Create main sheets
            sheet_requests = [
                {
                    'addSheet': {
                        'properties': {
                            'title': 'Leads',
                            'gridProperties': {'rowCount': 1000, 'columnCount': 20}
                        }
                    }
                },
                {
                    'addSheet': {
                        'properties': {
                            'title': 'Campaigns',
                            'gridProperties': {'rowCount': 100, 'columnCount': 15}
                        }
                    }
                },
                {
                    'addSheet': {
                        'properties': {
                            'title': 'Email_Logs',
                            'gridProperties': {'rowCount': 5000, 'columnCount': 12}
                        }
                    }
                },
                {
                    'addSheet': {
                        'properties': {
                            'title': 'Analytics',
                            'gridProperties': {'rowCount': 100, 'columnCount': 10}
                        }
                    }
                }
            ]
            
            body = {'requests': sheet_requests}
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id, body=body).execute()
            
            # Set up headers and formatting
            self._setup_sheet_headers()
            self._setup_sheet_formatting()
            
            logger.success("Created CRM sheet structure successfully")
            
        except HttpError as e:
            logger.error(f"Error creating CRM sheets: {str(e)}")
    
    def _setup_sheet_headers(self):
        """Set up headers for all sheets"""
        headers = {
            'Leads': [
                'ID', 'Email', 'First Name', 'Last Name', 'Company', 'Title',
                'Industry', 'Company Size', 'Lead Score', 'Status', 'Engagement Score',
                'Created Date', 'Last Contacted', 'Source', 'Notes'
            ],
            'Campaigns': [
                'ID', 'Campaign Name', 'Created Date', 'Status', 'Total Emails',
                'Sent Emails', 'Opened Emails', 'Replied Emails', 'Open Rate',
                'Reply Rate', 'Hot Leads', 'Warm Leads', 'Cold Leads'
            ],
            'Email_Logs': [
                'ID', 'Lead ID', 'Campaign ID', 'Email Type', 'Subject',
                'Sent Date', 'Opened Date', 'Replied Date', 'Status',
                'Personalization Score', 'Engagement Type'
            ],
            'Analytics': [
                'Date', 'Campaign', 'Emails Sent', 'Open Rate', 'Reply Rate',
                'Click Rate', 'Hot Leads', 'Conversion Rate', 'Revenue'
            ]
        }
        
        for sheet_name, header_row in headers.items():
            try:
                range_name = f'{sheet_name}!A1:{chr(65 + len(header_row) - 1)}1'
                body = {'values': [header_row]}
                self.service.spreadsheets().values().update(
                    spreadsheetId=self.spreadsheet_id,
                    range=range_name,
                    valueInputOption='RAW',
                    body=body
                ).execute()
            except HttpError as e:
                logger.error(f"Error setting headers for {sheet_name}: {str(e)}")
    
    def _setup_sheet_formatting(self):
        """Set up formatting for sheets"""
        try:
            # Format headers (bold, background color)
            header_format = {
                'requests': [
                    {
                        'repeatCell': {
                            'range': {
                                'sheetId': 0,  # Leads sheet
                                'startRowIndex': 0,
                                'endRowIndex': 1
                            },
                            'cell': {
                                'userEnteredFormat': {
                                    'backgroundColor': {'red': 0.2, 'green': 0.4, 'blue': 0.8},
                                    'textFormat': {'bold': True, 'foregroundColor': {'red': 1, 'green': 1, 'blue': 1}}
                                }
                            },
                            'fields': 'userEnteredFormat(backgroundColor,textFormat)'
                        }
                    }
                ]
            }
            
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id, body=header_format).execute()
            
        except HttpError as e:
            logger.error(f"Error setting up formatting: {str(e)}")
    
    def add_lead(self, lead_data: Dict[str, Any]) -> bool:
        """Add a new lead to the CRM"""
        try:
            # Prepare lead data
            lead_row = [
                lead_data.get('id', ''),
                lead_data.get('email', ''),
                lead_data.get('first_name', ''),
                lead_data.get('last_name', ''),
                lead_data.get('company', ''),
                lead_data.get('title', ''),
                lead_data.get('industry', ''),
                lead_data.get('company_size', ''),
                lead_data.get('lead_score', 0),
                lead_data.get('status', 'new'),
                lead_data.get('engagement_score', 0.0),
                lead_data.get('created_date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                lead_data.get('last_contacted', ''),
                lead_data.get('source', 'manual'),
                lead_data.get('notes', '')
            ]
            
            # Append to Leads sheet
            range_name = 'Leads!A:O'
            body = {'values': [lead_row]}
            
            self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=range_name,
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body=body
            ).execute()
            
            logger.success(f"Added lead to CRM: {lead_data.get('email', 'unknown')}")
            return True
            
        except HttpError as e:
            logger.error(f"Error adding lead to CRM: {str(e)}")
            return False
    
    def update_lead(self, lead_id: str, updates: Dict[str, Any]) -> bool:
        """Update an existing lead in the CRM"""
        try:
            # Find the lead row
            lead_row = self._find_lead_row(lead_id)
            if not lead_row:
                logger.error(f"Lead not found: {lead_id}")
                return False
            
            # Update specific fields
            for field, value in updates.items():
                column_index = self._get_column_index('Leads', field)
                if column_index is not None:
                    range_name = f'Leads!{chr(65 + column_index)}{lead_row}'
                    body = {'values': [[value]]}
                    
                    self.service.spreadsheets().values().update(
                        spreadsheetId=self.spreadsheet_id,
                        range=range_name,
                        valueInputOption='RAW',
                        body=body
                    ).execute()
            
            logger.success(f"Updated lead {lead_id} in CRM")
            return True
            
        except HttpError as e:
            logger.error(f"Error updating lead in CRM: {str(e)}")
            return False
    
    def _find_lead_row(self, lead_id: str) -> Optional[int]:
        """Find the row number for a lead ID"""
        try:
            range_name = 'Leads!A:A'
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id, range=range_name).execute()
            
            values = result.get('values', [])
            for i, row in enumerate(values):
                if row and row[0] == str(lead_id):
                    return i + 1  # +1 because sheets are 1-indexed
            
            return None
            
        except HttpError as e:
            logger.error(f"Error finding lead row: {str(e)}")
            return None
    
    def _get_column_index(self, sheet_name: str, field_name: str) -> Optional[int]:
        """Get column index for a field name"""
        field_mapping = {
            'Leads': {
                'id': 0, 'email': 1, 'first_name': 2, 'last_name': 3,
                'company': 4, 'title': 5, 'industry': 6, 'company_size': 7,
                'lead_score': 8, 'status': 9, 'engagement_score': 10,
                'created_date': 11, 'last_contacted': 12, 'source': 13, 'notes': 14
            }
        }
        
        return field_mapping.get(sheet_name, {}).get(field_name)
    
    def get_leads(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Get leads from CRM with optional filtering"""
        try:
            range_name = 'Leads!A:O'
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id, range=range_name).execute()
            
            values = result.get('values', [])
            if not values:
                return []
            
            # Skip header row
            headers = values[0]
            leads = []
            
            for row in values[1:]:
                # Pad row with empty strings if needed
                while len(row) < len(headers):
                    row.append('')
                
                lead = dict(zip(headers, row))
                leads.append(lead)
            
            # Apply filters if provided
            if filters:
                leads = self._apply_filters(leads, filters)
            
            return leads
            
        except HttpError as e:
            logger.error(f"Error getting leads from CRM: {str(e)}")
            return []
    
    def _apply_filters(self, leads: List[Dict[str, Any]], 
                      filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Apply filters to leads list"""
        filtered_leads = leads
        
        for field, value in filters.items():
            if field == 'status':
                filtered_leads = [lead for lead in filtered_leads 
                                if lead.get('Status', '').lower() == value.lower()]
            elif field == 'industry':
                filtered_leads = [lead for lead in filtered_leads 
                                if lead.get('Industry', '').lower() == value.lower()]
            elif field == 'min_score':
                filtered_leads = [lead for lead in filtered_leads 
                                if int(lead.get('Lead Score', 0)) >= value]
            elif field == 'hot_leads':
                filtered_leads = [lead for lead in filtered_leads 
                                if lead.get('Status', '').lower() == 'hot']
        
        return filtered_leads
    
    def add_campaign(self, campaign_data: Dict[str, Any]) -> bool:
        """Add a new campaign to the CRM"""
        try:
            campaign_row = [
                campaign_data.get('id', ''),
                campaign_data.get('campaign_name', ''),
                campaign_data.get('created_date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                campaign_data.get('status', 'active'),
                campaign_data.get('total_emails', 0),
                campaign_data.get('sent_emails', 0),
                campaign_data.get('opened_emails', 0),
                campaign_data.get('replied_emails', 0),
                campaign_data.get('open_rate', 0.0),
                campaign_data.get('reply_rate', 0.0),
                campaign_data.get('hot_leads', 0),
                campaign_data.get('warm_leads', 0),
                campaign_data.get('cold_leads', 0)
            ]
            
            range_name = 'Campaigns!A:M'
            body = {'values': [campaign_row]}
            
            self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=range_name,
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body=body
            ).execute()
            
            logger.success(f"Added campaign to CRM: {campaign_data.get('campaign_name', 'unknown')}")
            return True
            
        except HttpError as e:
            logger.error(f"Error adding campaign to CRM: {str(e)}")
            return False
    
    def log_email(self, email_data: Dict[str, Any]) -> bool:
        """Log an email to the CRM"""
        try:
            email_row = [
                email_data.get('id', ''),
                email_data.get('lead_id', ''),
                email_data.get('campaign_id', ''),
                email_data.get('email_type', ''),
                email_data.get('subject', ''),
                email_data.get('sent_date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                email_data.get('opened_date', ''),
                email_data.get('replied_date', ''),
                email_data.get('status', 'sent'),
                email_data.get('personalization_score', 0.0),
                email_data.get('engagement_type', '')
            ]
            
            range_name = 'Email_Logs!A:K'
            body = {'values': [email_row]}
            
            self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=range_name,
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body=body
            ).execute()
            
            return True
            
        except HttpError as e:
            logger.error(f"Error logging email to CRM: {str(e)}")
            return False
    
    def get_campaign_analytics(self, campaign_id: str = None) -> Dict[str, Any]:
        """Get campaign analytics from CRM"""
        try:
            # Get campaign data
            campaigns_range = 'Campaigns!A:M'
            campaigns_result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id, range=campaigns_range).execute()
            
            campaigns = campaigns_result.get('values', [])
            if not campaigns:
                return {}
            
            # Get email logs
            logs_range = 'Email_Logs!A:K'
            logs_result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id, range=logs_range).execute()
            
            logs = logs_result.get('values', [])
            
            # Calculate analytics
            analytics = self._calculate_analytics(campaigns, logs, campaign_id)
            
            return analytics
            
        except HttpError as e:
            logger.error(f"Error getting campaign analytics: {str(e)}")
            return {}
    
    def _calculate_analytics(self, campaigns: List[List], logs: List[List], 
                           campaign_id: str = None) -> Dict[str, Any]:
        """Calculate analytics from campaign and log data"""
        if not campaigns or len(campaigns) < 2:  # Skip header
            return {}
        
        headers = campaigns[0]
        campaign_data = campaigns[1:]
        
        # Filter by campaign if specified
        if campaign_id:
            campaign_data = [camp for camp in campaign_data 
                           if len(camp) > 0 and camp[0] == campaign_id]
        
        total_campaigns = len(campaign_data)
        total_emails = sum(int(camp[4]) if len(camp) > 4 and camp[4] else 0 for camp in campaign_data)
        total_opens = sum(int(camp[6]) if len(camp) > 6 and camp[6] else 0 for camp in campaign_data)
        total_replies = sum(int(camp[7]) if len(camp) > 7 and camp[7] else 0 for camp in campaign_data)
        
        avg_open_rate = (total_opens / total_emails * 100) if total_emails > 0 else 0
        avg_reply_rate = (total_replies / total_emails * 100) if total_emails > 0 else 0
        
        # Calculate trends (last 7 days)
        recent_logs = self._filter_recent_logs(logs, days=7)
        recent_emails = len(recent_logs)
        recent_opens = sum(1 for log in recent_logs if len(log) > 7 and log[7])
        recent_replies = sum(1 for log in recent_logs if len(log) > 8 and log[8])
        
        return {
            'total_campaigns': total_campaigns,
            'total_emails_sent': total_emails,
            'total_emails_opened': total_opens,
            'total_emails_replied': total_replies,
            'average_open_rate': round(avg_open_rate, 2),
            'average_reply_rate': round(avg_reply_rate, 2),
            'recent_emails_7d': recent_emails,
            'recent_opens_7d': recent_opens,
            'recent_replies_7d': recent_replies,
            'recent_open_rate_7d': round((recent_opens / recent_emails * 100) if recent_emails > 0 else 0, 2),
            'recent_reply_rate_7d': round((recent_replies / recent_emails * 100) if recent_emails > 0 else 0, 2)
        }
    
    def _filter_recent_logs(self, logs: List[List], days: int = 7) -> List[List]:
        """Filter logs to recent entries"""
        if not logs or len(logs) < 2:
            return []
        
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_logs = []
        
        for log in logs[1:]:  # Skip header
            if len(log) > 5 and log[5]:  # Check sent_date
                try:
                    sent_date = datetime.strptime(log[5], '%Y-%m-%d %H:%M:%S')
                    if sent_date >= cutoff_date:
                        recent_logs.append(log)
                except ValueError:
                    continue
        
        return recent_logs
    
    def export_to_csv(self, sheet_name: str, filename: str = None) -> str:
        """Export a sheet to CSV format"""
        try:
            if not filename:
                filename = f"{sheet_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            # Get all data from sheet
            range_name = f'{sheet_name}!A:Z'
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id, range=range_name).execute()
            
            values = result.get('values', [])
            if not values:
                return None
            
            # Convert to DataFrame and save as CSV
            df = pd.DataFrame(values[1:], columns=values[0])
            df.to_csv(filename, index=False)
            
            logger.success(f"Exported {sheet_name} to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error exporting to CSV: {str(e)}")
            return None
