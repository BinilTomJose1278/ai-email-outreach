# AI-Powered Email Outreach System

A comprehensive, AI-driven email outreach platform that automates personalized cold email campaigns, tracks engagement, and manages leads through an integrated CRM system.

## 🚀 Features

### Core Functionality
- **AI-Powered Email Generation**: Uses OpenAI GPT to create personalized, context-aware cold emails
- **Microsoft Outlook Integration**: Seamless email sending through Microsoft Graph API
- **Google Sheets CRM**: Lightweight CRM system using Google Sheets for lead management
- **Lead Scoring Engine**: AI-powered lead scoring and priority flagging
- **Engagement Tracking**: Real-time email engagement monitoring and analytics
- **Web Dashboard**: Modern, responsive dashboard for campaign management

### Advanced Features
- **Automated Follow-ups**: Intelligent follow-up sequences based on engagement
- **Industry-Specific Personalization**: Tailored messaging for different industries
- **Performance Analytics**: Comprehensive reporting and insights
- **Bulk Operations**: Mass lead scoring and campaign management
- **Export Capabilities**: Data export in multiple formats

## 🛠️ Technology Stack

- **Backend**: Python 3.8+, Flask
- **AI/ML**: OpenAI GPT-4, Custom prompt engineering
- **APIs**: Microsoft Graph API, Google Sheets API
- **Database**: SQLite (local), Google Sheets (cloud)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Charts**: Chart.js for data visualization

## 📋 Prerequisites

- Python 3.8 or higher
- Microsoft 365 account with Outlook access
- Google account with Sheets API access
- OpenAI API key
- Git (for cloning the repository)

## 🔧 Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/ai-email-outreach.git
cd ai-email-outreach
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the root directory:

```env
# Microsoft Graph API Configuration
MICROSOFT_CLIENT_ID=your_client_id_here
MICROSOFT_CLIENT_SECRET=your_client_secret_here
MICROSOFT_TENANT_ID=your_tenant_id_here
REDIRECT_URI=http://localhost:8080/callback

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
GPT_MODEL=gpt-4

# Google Sheets Configuration
GOOGLE_CREDENTIALS_FILE=credentials.json
SPREADSHEET_ID=your_spreadsheet_id_here

# Email Configuration
SENDER_EMAIL=your_email@company.com
COMPANY_NAME=Your Company Name
EMAIL_SIGNATURE=Best regards,\nYour Name

# Campaign Settings
MAX_EMAILS_PER_DAY=50
FOLLOW_UP_DELAY_DAYS=3
MAX_FOLLOW_UPS=3

# Flask Configuration
SECRET_KEY=your_secret_key_here
DEBUG=False
```

## 🔑 API Setup

### Microsoft Graph API Setup
1. Go to [Azure Portal](https://portal.azure.com/)
2. Navigate to "Azure Active Directory" > "App registrations"
3. Click "New registration"
4. Configure the application:
   - Name: "AI Email Outreach"
   - Supported account types: "Accounts in this organizational directory only"
   - Redirect URI: `http://localhost:8080/callback`
5. Note down the Application (client) ID and Directory (tenant) ID
6. Go to "Certificates & secrets" and create a new client secret
7. Go to "API permissions" and add:
   - Microsoft Graph > Application permissions > Mail.Send
   - Microsoft Graph > Application permissions > Mail.ReadWrite

### Google Sheets API Setup
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the Google Sheets API
4. Create credentials (Service Account)
5. Download the JSON credentials file and save as `credentials.json`
6. Create a Google Sheet and share it with the service account email
7. Copy the Spreadsheet ID from the URL

### OpenAI API Setup
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Create an account and get your API key
3. Add billing information (required for API usage)
4. Copy your API key to the `.env` file

## 🚀 Running the Application

### 1. Initialize the Database
```bash
python -c "from outlook_client import OutlookClient; OutlookClient()._init_database()"
```

### 2. Set up Google Sheets CRM
```bash
python -c "from google_sheets_crm import GoogleSheetsCRM; GoogleSheetsCRM().create_crm_sheets()"
```

### 3. Start the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 📊 Usage Guide

### Creating Your First Campaign
1. Navigate to the Dashboard
2. Click "Create Campaign"
3. Enter campaign name and description
4. Configure campaign settings
5. Add leads to the campaign

### Adding Leads
1. Go to the Leads section
2. Click "Add Lead"
3. Fill in lead information:
   - Email (required)
   - First/Last Name
   - Company
   - Title
   - Industry
   - Company Size
4. The system will automatically score the lead

### Sending Emails
1. Select a lead from the Leads page
2. Click "Compose Email"
3. Review the AI-generated email
4. Make any necessary edits
5. Send the email

### Monitoring Performance
1. Use the Dashboard for overview metrics
2. Check the Analytics page for detailed reports
3. Monitor lead scores and engagement levels
4. Export data for further analysis

## 🎯 AI Features

### Email Personalization
The system uses advanced AI prompts to create personalized emails based on:
- Lead's company and industry
- Job title and seniority level
- Company size and recent achievements
- Industry-specific pain points and benefits

### Lead Scoring
AI-powered scoring considers:
- Company characteristics (size, industry, structure)
- Role and seniority level
- Industry relevance and market conditions
- Engagement history and behavior

### Follow-up Automation
Intelligent follow-up sequences:
- Automatic follow-up scheduling
- Context-aware messaging
- Engagement-based timing
- Maximum follow-up limits

## 📈 Analytics & Reporting

### Key Metrics
- Email open rates
- Reply rates
- Lead conversion rates
- Campaign performance
- Industry-specific insights

### Reports Available
- Campaign performance reports
- Lead scoring analytics
- Engagement tracking
- ROI analysis
- Export capabilities (CSV, PDF)

## 🔒 Security & Privacy

### Data Protection
- All API keys stored securely in environment variables
- Local SQLite database for sensitive data
- Google Sheets integration with proper permissions
- No data stored in external services without consent

### Compliance
- GDPR-compliant data handling
- Email marketing best practices
- Opt-out mechanisms
- Data retention policies

## 🛠️ Development

### Project Structure
```
ai-email-outreach/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── outlook_client.py     # Microsoft Graph API integration
├── ai_email_generator.py # AI email generation
├── google_sheets_crm.py  # Google Sheets CRM
├── lead_scoring.py       # AI lead scoring
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── campaigns.html
│   ├── leads.html
│   └── analytics.html
├── static/               # Static assets
│   ├── css/
│   └── js/
└── README.md
```

### Adding New Features
1. Create feature branch: `git checkout -b feature/new-feature`
2. Implement changes
3. Add tests if applicable
4. Update documentation
5. Submit pull request

### Testing
```bash
# Run tests
python -m pytest

# Run with coverage
python -m pytest --cov=.
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Common Issues

**Authentication Errors**
- Verify API keys are correct
- Check API permissions
- Ensure proper redirect URIs

**Email Sending Issues**
- Verify Microsoft Graph API setup
- Check email quotas and limits
- Ensure proper authentication

**Google Sheets Issues**
- Verify service account permissions
- Check spreadsheet sharing settings
- Ensure API is enabled

### Getting Help
- Check the [Issues](https://github.com/yourusername/ai-email-outreach/issues) page
- Create a new issue with detailed information
- Include error messages and logs

## 🚀 Roadmap

### Upcoming Features
- [ ] Advanced email templates
- [ ] A/B testing capabilities
- [ ] Integration with more CRM systems
- [ ] Advanced analytics dashboard
- [ ] Mobile application
- [ ] Team collaboration features
- [ ] Advanced AI models integration

### Version History
- **v1.0.0** - Initial release with core functionality
- **v1.1.0** - Added advanced analytics
- **v1.2.0** - Enhanced AI personalization
- **v2.0.0** - Complete UI overhaul and new features

## 🙏 Acknowledgments

- OpenAI for providing the GPT API
- Microsoft for the Graph API
- Google for the Sheets API
- The open-source community for various libraries and tools

---

**Built with ❤️ for sales professionals and marketers who want to leverage AI for better outreach results.**
