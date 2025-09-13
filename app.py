"""
AI-Powered Email Outreach Dashboard
Flask web application for monitoring campaigns and managing leads
"""
import os
import json
import threading
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_cors import CORS
import sqlite3
from loguru import logger
from contextlib import contextmanager

# Import our custom modules
from outlook_client import OutlookClient
from ai_email_generator import AIEmailGenerator
from google_sheets_crm import GoogleSheetsCRM
from lead_scoring import LeadScoringEngine
from simple_config import settings

app = Flask(__name__)
app.secret_key = settings.SECRET_KEY
CORS(app)

# Database lock for thread safety
db_lock = threading.Lock()

@contextmanager
def get_db_connection():
    """Context manager for database connections with proper isolation and thread safety"""
    conn = None
    with db_lock:  # Ensure only one thread accesses the database at a time
        try:
            # Use WAL mode for better concurrency and longer timeout
            conn = sqlite3.connect('email_outreach.db', timeout=60.0, isolation_level=None)
            conn.row_factory = sqlite3.Row
            # Enable WAL mode for better concurrency
            conn.execute('PRAGMA journal_mode=WAL')
            conn.execute('PRAGMA synchronous=NORMAL')
            conn.execute('PRAGMA cache_size=10000')
            conn.execute('PRAGMA temp_store=MEMORY')
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()

# Initialize components (in demo mode)
try:
    outlook_client = OutlookClient()
    ai_generator = AIEmailGenerator()
    sheets_crm = GoogleSheetsCRM()
    scoring_engine = LeadScoringEngine()
except Exception as e:
    print(f"Warning: Running in demo mode due to configuration issues: {e}")
    outlook_client = None
    ai_generator = None
    sheets_crm = None
    scoring_engine = None


@app.route('/')
def dashboard():
    """Main dashboard page"""
    try:
        # Get campaign statistics
        campaigns = get_campaigns()
        total_campaigns = len(campaigns)
        
        # Get recent activity
        recent_emails = get_recent_emails(limit=10)
        
        # Get lead statistics
        lead_stats = get_lead_statistics()
        
        # Get analytics
        analytics = get_analytics()
        
        return render_template('dashboard.html',
                             campaigns=campaigns,
                             total_campaigns=total_campaigns,
                             recent_emails=recent_emails,
                             lead_stats=lead_stats,
                             analytics=analytics)
    
    except Exception as e:
        logger.error(f"Error loading dashboard: {str(e)}")
        # Provide default values for demo mode
        default_campaigns = []
        default_recent_emails = []
        default_lead_stats = {
            'total_leads': 0,
            'status_counts': {'hot': 0, 'warm': 0, 'cold': 0},
            'avg_lead_score': 0,
            'avg_engagement_score': 0
        }
        default_analytics = {
            'total_emails_sent': 0,
            'open_rate': 0.0,
            'click_rate': 0.0,
            'reply_rate': 0.0,
            'conversion_rate': 0.0
        }
        
        return render_template('dashboard.html',
                             campaigns=default_campaigns,
                             total_campaigns=0,
                             recent_emails=default_recent_emails,
                             lead_stats=default_lead_stats,
                             analytics=default_analytics,
                             demo_mode=True,
                             error=str(e))


@app.route('/campaigns')
def campaigns():
    """Campaigns management page"""
    try:
        campaigns = get_campaigns()
        return render_template('campaigns.html', campaigns=campaigns)
    
    except Exception as e:
        logger.error(f"Error loading campaigns: {str(e)}")
        flash(f"Error loading campaigns: {str(e)}", 'error')
        return render_template('campaigns.html', campaigns=[])


@app.route('/campaigns/create', methods=['GET', 'POST'])
def create_campaign():
    """Create a new campaign"""
    if request.method == 'POST':
        try:
            # Get form data
            campaign_name = request.form.get('campaign_name')
            subject_line = request.form.get('subject_line', f'Quick question about {campaign_name}')
            email_template = request.form.get('email_template', 'cold_outreach')
            target_audience = request.form.get('target_industry', 'all')
            
            if not campaign_name:
                flash('Campaign name is required', 'error')
                return redirect(url_for('create_campaign'))
            
            # Create campaign in database
            if outlook_client is not None:
                campaign_id = outlook_client.create_campaign(campaign_name)
            else:
                # Demo mode - create in database directly
                try:
                    with get_db_connection() as conn:
                        cursor = conn.cursor()
                        cursor.execute('''
                            INSERT INTO email_campaigns (name, subject_line, email_template, target_audience, status)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (campaign_name, subject_line, email_template, target_audience, 'draft'))
                        campaign_id = cursor.lastrowid
                        conn.commit()
                except Exception as db_error:
                    logger.error(f"Database error creating campaign: {str(db_error)}")
                    flash(f'Database error: {str(db_error)}', 'error')
                    return redirect(url_for('create_campaign'))
            
            # Create campaign in Google Sheets
            if sheets_crm is not None:
                campaign_data = {
                    'id': campaign_id,
                    'campaign_name': campaign_name,
                    'status': 'active'
                }
                sheets_crm.add_campaign(campaign_data)
            
            flash(f'Campaign "{campaign_name}" created successfully!', 'success')
            return redirect(url_for('campaigns'))
        
        except Exception as e:
            logger.error(f"Error creating campaign: {str(e)}")
            flash(f'Error creating campaign: {str(e)}', 'error')
    
    return render_template('create_campaign.html')


@app.route('/leads')
def leads():
    """Leads management page"""
    try:
        # Get filter parameters
        status_filter = request.args.get('status', 'all')
        industry_filter = request.args.get('industry', 'all')
        min_score = request.args.get('min_score', 0, type=float)
        
        # Get leads with filters
        leads = get_leads(status_filter, industry_filter, min_score)
        
        # Get unique industries for filter dropdown
        industries = get_unique_industries()
        
        return render_template('leads.html', 
                             leads=leads, 
                             industries=industries,
                             current_filters={
                                 'status': status_filter,
                                 'industry': industry_filter,
                                 'min_score': min_score
                             })
    
    except Exception as e:
        logger.error(f"Error loading leads: {str(e)}")
        flash(f"Error loading leads: {str(e)}", 'error')
        # Provide default values for demo mode
        default_leads = []
        default_industries = ['technology', 'healthcare', 'finance', 'retail']
        default_filters = {
            'status': 'all',
            'industry': 'all',
            'min_score': 0
        }
        
        return render_template('leads.html', 
                             leads=default_leads, 
                             industries=default_industries,
                             current_filters=default_filters,
                             error=str(e))


@app.route('/leads/add', methods=['GET', 'POST'])
def add_lead():
    """Add a new lead"""
    if request.method == 'POST':
        try:
            # Get form data
            lead_data = {
                'email': request.form.get('email'),
                'first_name': request.form.get('first_name'),
                'last_name': request.form.get('last_name'),
                'company': request.form.get('company'),
                'title': request.form.get('title'),
                'industry': request.form.get('industry'),
                'company_size': request.form.get('company_size')
            }
            
            # Validate required fields
            if not lead_data['email']:
                flash('Email is required', 'error')
                return redirect(url_for('add_lead'))
            
            # Add lead to database
            if outlook_client is not None:
                lead_id = outlook_client.add_lead(**lead_data)
            else:
                # Demo mode - add to database directly
                try:
                    with get_db_connection() as conn:
                        cursor = conn.cursor()
                        
                        # Check if lead with this email already exists
                        cursor.execute('SELECT id FROM leads WHERE email = ?', (lead_data['email'],))
                        existing_lead = cursor.fetchone()
                        
                        if existing_lead:
                            flash(f'Lead with email {lead_data["email"]} already exists!', 'warning')
                            return redirect(url_for('add_lead'))
                        
                        cursor.execute('''
                            INSERT INTO leads (first_name, last_name, email, company, job_title, industry, phone, linkedin_url, lead_score, engagement_score, status, source, notes)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (lead_data['first_name'], lead_data['last_name'], lead_data['email'], 
                              lead_data['company'], lead_data['title'], lead_data['industry'], 
                              '', '', 0, 0, 'new', 'manual', ''))
                        lead_id = cursor.lastrowid
                        conn.commit()
                        
                except Exception as db_error:
                    logger.error(f"Database error adding lead: {str(db_error)}")
                    flash(f'Database error: {str(db_error)}', 'error')
                    return redirect(url_for('add_lead'))
            
            # Calculate lead score
            if scoring_engine is not None:
                scoring_result = scoring_engine.calculate_lead_score(lead_data)
                lead_data['scoring'] = scoring_result
            else:
                # Demo mode - simple scoring
                scoring_result = {'total_score': 50, 'breakdown': {}}
                lead_data['scoring'] = scoring_result
            
            # Add to Google Sheets
            if sheets_crm is not None:
                lead_data['id'] = lead_id
                lead_data['lead_score'] = scoring_result['total_score']
                lead_data['status'] = scoring_result.get('priority', 'new')
                sheets_crm.add_lead(lead_data)
            
            flash(f'Lead {lead_data["email"]} added successfully!', 'success')
            return redirect(url_for('leads'))
        
        except Exception as e:
            logger.error(f"Error adding lead: {str(e)}")
            flash(f'Error adding lead: {str(e)}', 'error')
    
    return render_template('add_lead.html')


@app.route('/leads/<int:lead_id>/score')
def score_lead(lead_id):
    """Score a specific lead"""
    try:
        # Get lead data
        lead = get_lead_by_id(lead_id)
        if not lead:
            flash('Lead not found', 'error')
            return redirect(url_for('leads'))
        
        # Calculate score
        scoring_result = scoring_engine.calculate_lead_score(lead)
        
        return jsonify({
            'success': True,
            'scoring': scoring_result
        })
    
    except Exception as e:
        logger.error(f"Error scoring lead: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/email/compose/<int:lead_id>')
def compose_email(lead_id):
    """Compose email for a specific lead"""
    try:
        # Get lead data
        lead = get_lead_by_id(lead_id)
        if not lead:
            flash('Lead not found', 'error')
            return redirect(url_for('leads'))
        
        # Generate personalized email
        if ai_generator is not None:
            email_content = ai_generator.generate_personalized_email(lead, 'initial_outreach')
        else:
            # Demo mode - generate simple email
            email_content = {
                'subject': f'Quick question about {lead.get("company", "your company")}',
                'body': f'''Hi {lead.get("first_name", "there")},

I noticed {lead.get("company", "your company")} is doing great work in {lead.get("industry", "your industry")}. I'd love to share how we've helped similar companies.

Would you be open to a quick 15-minute call this week?

Best regards,
Your Name''',
                'personalization_score': 75,
                'ai_insights': ['Company name mentioned', 'Industry-specific approach', 'Clear call-to-action']
            }
        
        return render_template('compose_email.html', 
                             lead=lead, 
                             email_content=email_content)
    
    except Exception as e:
        logger.error(f"Error composing email: {str(e)}")
        flash(f'Error composing email: {str(e)}', 'error')
        return redirect(url_for('leads'))


@app.route('/callback')
def callback():
    """Handle OAuth callback from Microsoft Graph"""
    try:
        # Get authorization code from callback
        code = request.args.get('code')
        if not code:
            flash('Authorization failed: No code received', 'error')
            return redirect(url_for('dashboard'))
        
        # Exchange code for token (this would be handled by outlook_client)
        if outlook_client is not None:
            success = outlook_client.handle_callback(code)
            if success:
                flash('Successfully connected to Microsoft Graph!', 'success')
            else:
                flash('Failed to connect to Microsoft Graph', 'error')
        else:
            flash('Outlook client not initialized', 'error')
        
        return redirect(url_for('dashboard'))
    
    except Exception as e:
        logger.error(f"Error in callback: {str(e)}")
        flash(f'Callback error: {str(e)}', 'error')
        return redirect(url_for('dashboard'))


@app.route('/email/send', methods=['POST'])
def send_email():
    """Send email to a lead"""
    try:
        # Get form data
        lead_id = request.form.get('lead_id', type=int)
        campaign_id = request.form.get('campaign_id', type=int)
        subject = request.form.get('subject')
        body = request.form.get('body')
        email_type = request.form.get('email_type', 'outreach')
        
        # Get lead data
        lead = get_lead_by_id(lead_id)
        if not lead:
            return jsonify({'success': False, 'error': 'Lead not found'})
        
        # Send email
        if outlook_client is not None:
            success = outlook_client.send_email(
                to_email=lead['email'],
                subject=subject,
                body=body,
                lead_id=lead_id,
                campaign_id=campaign_id,
                email_type=email_type
            )
        else:
            # Demo mode - just log to database
            success = True
            try:
                with get_db_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO email_logs (lead_id, campaign_id, email_type, subject, content, status)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (lead_id, campaign_id, email_type, subject, body, 'sent'))
                    conn.commit()
            except Exception as db_error:
                logger.error(f"Database error logging email: {str(db_error)}")
                success = False
        
        if success:
            # Log email in Google Sheets
            if sheets_crm is not None:
                email_data = {
                    'lead_id': lead_id,
                    'campaign_id': campaign_id,
                    'email_type': email_type,
                    'subject': subject,
                    'status': 'sent'
                }
                sheets_crm.log_email(email_data)
            
            return jsonify({'success': True, 'message': 'Email sent successfully!'})
        else:
            return jsonify({'success': False, 'error': 'Failed to send email'})
    
    except Exception as e:
        logger.error(f"Error sending email: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})


@app.route('/analytics')
def analytics():
    """Analytics and reporting page"""
    try:
        # Get campaign analytics
        campaign_analytics = sheets_crm.get_campaign_analytics()
        
        # Get lead scoring report
        all_leads = get_leads()
        scored_leads = [lead for lead in all_leads if 'scoring' in lead]
        lead_report = scoring_engine.generate_lead_report(scored_leads)
        
        # Get email performance
        email_performance = get_email_performance()
        
        return render_template('analytics.html',
                             campaign_analytics=campaign_analytics,
                             lead_report=lead_report,
                             email_performance=email_performance)
    
    except Exception as e:
        logger.error(f"Error loading analytics: {str(e)}")
        flash(f"Error loading analytics: {str(e)}", 'error')
        return render_template('analytics.html', error=str(e))


@app.route('/api/campaigns')
def api_campaigns():
    """API endpoint for campaigns data"""
    try:
        campaigns = get_campaigns()
        return jsonify(campaigns)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/leads')
def api_leads():
    """API endpoint for leads data"""
    try:
        status_filter = request.args.get('status', 'all')
        industry_filter = request.args.get('industry', 'all')
        min_score = request.args.get('min_score', 0, type=float)
        
        leads = get_leads(status_filter, industry_filter, min_score)
        return jsonify(leads)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/analytics')
def api_analytics():
    """API endpoint for analytics data"""
    try:
        analytics = get_analytics()
        return jsonify(analytics)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Helper functions
def get_campaigns():
    """Get all campaigns from database"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM email_campaigns ORDER BY created_at DESC')
            campaigns = [dict(row) for row in cursor.fetchall()]
            return campaigns
    except Exception as e:
        logger.error(f"Error getting campaigns: {str(e)}")
        return []


def get_leads(status_filter='all', industry_filter='all', min_score=0):
    """Get leads with optional filtering"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            query = 'SELECT * FROM leads WHERE 1=1'
            params = []
            
            if status_filter != 'all':
                query += ' AND status = ?'
                params.append(status_filter)
            
            if industry_filter != 'all':
                query += ' AND industry = ?'
                params.append(industry_filter)
            
            if min_score > 0:
                query += ' AND lead_score >= ?'
                params.append(min_score)
            
            query += ' ORDER BY lead_score DESC, created_at DESC'
            
            cursor.execute(query, params)
            leads = [dict(row) for row in cursor.fetchall()]
            
            return leads
    except Exception as e:
        logger.error(f"Error getting leads: {str(e)}")
        return []


def get_lead_by_id(lead_id):
    """Get a specific lead by ID"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM leads WHERE id = ?', (lead_id,))
            row = cursor.fetchone()
            
            if row:
                return dict(row)
            return None
    except Exception as e:
        logger.error(f"Error getting lead by ID: {str(e)}")
        return None


def get_recent_emails(limit=10):
    """Get recent email activity"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT el.*, l.email, l.first_name, l.last_name, l.company
                FROM email_logs el
                JOIN leads l ON el.lead_id = l.id
                ORDER BY el.sent_at DESC
                LIMIT ?
            ''', (limit,))
            emails = [dict(row) for row in cursor.fetchall()]
            return emails
    except Exception as e:
        logger.error(f"Error getting recent emails: {str(e)}")
        return []


def get_lead_statistics():
    """Get lead statistics"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Total leads
            cursor.execute('SELECT COUNT(*) FROM leads')
            total_leads = cursor.fetchone()[0]
            
            # Leads by status
            cursor.execute('SELECT status, COUNT(*) FROM leads GROUP BY status')
            status_counts = dict(cursor.fetchall())
            
            # Average lead score
            cursor.execute('SELECT AVG(lead_score) FROM leads WHERE lead_score > 0')
            avg_score = cursor.fetchone()[0] or 0
            
            return {
                'total_leads': total_leads,
                'status_counts': status_counts,
                'average_score': round(avg_score, 2)
            }
    except Exception as e:
        logger.error(f"Error getting lead statistics: {str(e)}")
        return {
            'total_leads': 0,
            'status_counts': {},
            'average_score': 0
        }


def get_demo_analytics():
    """Get demo analytics from database"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Get campaign statistics
            cursor.execute('SELECT COUNT(*) FROM email_campaigns')
            total_campaigns = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM email_logs')
            total_emails_sent = cursor.fetchone()[0]
            
            # Calculate rates (demo data)
            open_rate = 0.25  # 25% open rate
            click_rate = 0.05  # 5% click rate
            reply_rate = 0.02  # 2% reply rate
            conversion_rate = 0.01  # 1% conversion rate
            
            return {
                'total_campaigns': total_campaigns,
                'total_emails_sent': total_emails_sent,
                'open_rate': open_rate,
                'click_rate': click_rate,
                'reply_rate': reply_rate,
                'conversion_rate': conversion_rate
            }
    except Exception as e:
        logger.error(f"Error getting demo analytics: {str(e)}")
        return {
            'total_campaigns': 0,
            'total_emails_sent': 0,
            'open_rate': 0.0,
            'click_rate': 0.0,
            'reply_rate': 0.0,
            'conversion_rate': 0.0
        }


def get_analytics():
    """Get overall analytics"""
    try:
        # Get campaign analytics from Google Sheets
        if sheets_crm is not None:
            campaign_analytics = sheets_crm.get_campaign_analytics()
        else:
            # Demo mode - get analytics from database
            campaign_analytics = get_demo_analytics()
        
        # Get lead statistics
        lead_stats = get_lead_statistics()
        
        # Get recent activity
        recent_emails = get_recent_emails(limit=5)
        
        return {
            'campaign_analytics': campaign_analytics,
            'lead_stats': lead_stats,
            'recent_activity': recent_emails
        }
    
    except Exception as e:
        logger.error(f"Error getting analytics: {str(e)}")
        return {}


def get_unique_industries():
    """Get unique industries for filter dropdown"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT DISTINCT industry FROM leads WHERE industry IS NOT NULL AND industry != ""')
            industries = [row[0] for row in cursor.fetchall()]
            return industries
    except Exception as e:
        logger.error(f"Error getting unique industries: {str(e)}")
        return ['technology', 'healthcare', 'finance', 'retail']


def get_email_performance():
    """Get email performance metrics"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Get email statistics
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_emails,
                    COUNT(CASE WHEN opened_at IS NOT NULL THEN 1 END) as opened_emails,
                    COUNT(CASE WHEN replied_at IS NOT NULL THEN 1 END) as replied_emails
                FROM email_logs
            ''')
            
            stats = cursor.fetchone()
            
            if stats[0] > 0:
                return {
                    'total_emails': stats[0],
                    'opened_emails': stats[1],
                    'replied_emails': stats[2],
                    'open_rate': round((stats[1] / stats[0]) * 100, 2),
                    'reply_rate': round((stats[2] / stats[0]) * 100, 2)
                }
            
            return {
                'total_emails': 0,
                'opened_emails': 0,
                'replied_emails': 0,
                'open_rate': 0,
                'reply_rate': 0
            }
    except Exception as e:
        logger.error(f"Error getting email performance: {str(e)}")
        return {
            'total_emails': 0,
            'opened_emails': 0,
            'replied_emails': 0,
            'open_rate': 0,
            'reply_rate': 0
        }


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    app.run(debug=settings.DEBUG, host='0.0.0.0', port=5000)
