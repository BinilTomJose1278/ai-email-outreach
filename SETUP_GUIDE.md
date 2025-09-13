# 🚀 AI-Powered Email Outreach System - Setup Guide

## 🎯 **Current Status: DEMO MODE RUNNING**

Your system is successfully running in demo mode! You can access it at:
- **Local**: http://127.0.0.1:5000
- **Network**: http://192.168.0.93:5000

## 📋 **Required API Keys for Full Functionality**

### **1. Microsoft Graph API (Outlook Integration)**

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to **Azure Active Directory** > **App registrations**
3. Click **New registration**
4. Fill in:
   - **Name**: AI Email Outreach
   - **Supported account types**: Accounts in this organizational directory only
   - **Redirect URI**: `http://localhost:8080/callback`
5. After creation, note down:
   - **Application (client) ID**
   - **Directory (tenant) ID**
6. Go to **Certificates & secrets** > **New client secret**
7. Copy the **Value** (not the Secret ID)

### **2. OpenAI API Key**

1. Go to [OpenAI Platform](https://platform.openai.com)
2. Sign in or create an account
3. Navigate to **API Keys**
4. Click **Create new secret key**
5. Copy the generated key

### **3. Google Sheets API (Optional - for CRM)**

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project or select existing
3. Enable **Google Sheets API**
4. Go to **Credentials** > **Create Credentials** > **OAuth client ID**
5. Download the JSON file and save as `credentials.json`

## 🔧 **Configuration Steps**

### **Step 1: Create Environment File**

Create a file named `.env` in your project directory with:

```env
# Microsoft Graph API Configuration
MICROSOFT_CLIENT_ID=your_actual_client_id_here
MICROSOFT_CLIENT_SECRET=your_actual_client_secret_here
MICROSOFT_TENANT_ID=your_actual_tenant_id_here
REDIRECT_URI=http://localhost:8080/callback

# OpenAI Configuration
OPENAI_API_KEY=your_actual_openai_api_key_here
GPT_MODEL=gpt-4

# Google Sheets Configuration (Optional)
GOOGLE_CREDENTIALS_FILE=credentials.json
SPREADSHEET_ID=your_google_spreadsheet_id_here

# Email Configuration
SENDER_EMAIL=your_email@company.com
COMPANY_NAME=Your Company Name
EMAIL_SIGNATURE=Best regards,\nYour Name

# Campaign Settings
MAX_EMAILS_PER_DAY=50
FOLLOW_UP_DELAY_DAYS=3
MAX_FOLLOW_UPS=3

# Database Configuration
DATABASE_URL=sqlite:///./email_outreach.db

# Flask Configuration
SECRET_KEY=your_secret_key_here_change_this_in_production
DEBUG=True
```

### **Step 2: Restart the Application**

1. Stop the current application (Ctrl+C in terminal)
2. Run: `python app.py`
3. The system will now use your real API keys

## 🎯 **Features Available**

### **✅ Currently Working (Demo Mode)**
- Dashboard with sample data
- Campaign management interface
- Lead management interface
- Analytics and reporting
- Email composition interface
- All UI components and navigation

### **🚀 Will Work with API Keys**
- Real email sending via Outlook
- AI-powered email generation
- Google Sheets CRM integration
- Lead scoring and prioritization
- Engagement tracking
- Automated follow-ups

## 📊 **Sample Data Included**

The system comes with sample data:
- **5 Sample Leads**: John Smith (CEO), Sarah Johnson (CTO), Mike Davis (VP), Lisa Wilson (Director), David Brown (Founder)
- **3 Sample Campaigns**: Tech Startup Outreach, Healthcare Partnership, Finance Solutions
- **Sample Email Logs**: With engagement tracking
- **Analytics Data**: Open rates, click rates, reply rates

## 🔍 **Testing the System**

1. **Dashboard**: View overall statistics and performance
2. **Campaigns**: Create, edit, and manage email campaigns
3. **Leads**: Add, score, and manage leads
4. **Analytics**: View detailed performance reports
5. **Compose**: Create personalized emails with AI assistance

## 🆘 **Troubleshooting**

### **Common Issues:**

1. **"Demo mode" warning**: Normal when API keys aren't configured
2. **Database errors**: Run `python init_database.py` to reset
3. **Port already in use**: Change port in `app.py` or kill existing process
4. **API errors**: Check your API keys and permissions

### **Reset Database:**
```bash
python init_database.py
```

### **Check Dependencies:**
```bash
pip install -r requirements.txt
```

## 🎉 **You're All Set!**

Your AI-Powered Email Outreach System is ready to use! Start with the demo mode to explore features, then add your API keys for full functionality.

**Access your dashboard now**: http://127.0.0.1:5000
