"""
AI-Powered Email Generation and Personalization
Uses OpenAI GPT to create personalized cold emails and follow-ups
"""
import json
import random
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import openai
from loguru import logger
from simple_config import settings, EMAIL_TEMPLATES, INDUSTRY_INSIGHTS, LEAD_SCORING_CRITERIA


class AIEmailGenerator:
    """AI-powered email generation and personalization system"""
    
    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.GPT_MODEL
    
    def generate_personalized_email(self, lead_data: Dict[str, Any], 
                                   email_type: str = "initial_outreach",
                                   custom_context: str = None) -> Dict[str, str]:
        """
        Generate a personalized email using AI based on lead data
        
        Args:
            lead_data: Dictionary containing lead information
            email_type: Type of email (initial_outreach, follow_up_1, follow_up_2)
            custom_context: Additional context for personalization
        
        Returns:
            Dictionary with subject and body
        """
        try:
            # Get base template
            template = EMAIL_TEMPLATES.get(email_type, EMAIL_TEMPLATES["initial_outreach"])
            
            # Prepare context for AI
            context = self._prepare_ai_context(lead_data, custom_context)
            
            # Generate personalized content
            prompt = self._create_personalization_prompt(template, context, email_type)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert sales professional who writes highly personalized, engaging cold emails. Focus on value proposition, personalization, and creating genuine interest. Keep emails concise but impactful."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            ai_content = response.choices[0].message.content.strip()
            
            # Parse AI response
            subject, body = self._parse_ai_response(ai_content, template)
            
            # Apply final personalization
            subject = self._apply_personalization(subject, lead_data)
            body = self._apply_personalization(body, lead_data)
            
            logger.success(f"Generated personalized {email_type} email for {lead_data.get('email', 'unknown')}")
            
            return {
                "subject": subject,
                "body": body,
                "email_type": email_type,
                "personalization_score": self._calculate_personalization_score(lead_data, body)
            }
            
        except Exception as e:
            logger.error(f"Error generating personalized email: {str(e)}")
            # Fallback to template-based personalization
            return self._fallback_personalization(lead_data, email_type)
    
    def _prepare_ai_context(self, lead_data: Dict[str, Any], custom_context: str = None) -> Dict[str, Any]:
        """Prepare context data for AI personalization"""
        industry = lead_data.get('industry', 'technology').lower()
        industry_data = INDUSTRY_INSIGHTS.get(industry, INDUSTRY_INSIGHTS['technology'])
        
        # Select random pain point and benefit for variety
        pain_point = random.choice(industry_data['pain_points'])
        benefit = random.choice(industry_data['benefits'])
        
        # Get company insights
        company_name = lead_data.get('company', 'your company')
        recent_achievement = self._generate_company_achievement(company_name, industry)
        
        context = {
            "lead_name": f"{lead_data.get('first_name', '')} {lead_data.get('last_name', '')}".strip(),
            "first_name": lead_data.get('first_name', ''),
            "company_name": company_name,
            "title": lead_data.get('title', ''),
            "industry": industry,
            "company_size": lead_data.get('company_size', 'medium'),
            "pain_point": pain_point,
            "benefit": benefit,
            "recent_achievement": recent_achievement,
            "email_signature": settings.EMAIL_SIGNATURE,
            "custom_context": custom_context or ""
        }
        
        return context
    
    def _generate_company_achievement(self, company_name: str, industry: str) -> str:
        """Generate a realistic company achievement based on industry"""
        achievements = {
            "technology": [
                "recent product launch",
                "series funding round",
                "partnership announcement",
                "market expansion",
                "innovation in AI/ML"
            ],
            "healthcare": [
                "new clinical trial results",
                "FDA approval",
                "partnership with major hospital",
                "telemedicine expansion",
                "patient outcome improvements"
            ],
            "finance": [
                "new fintech solution",
                "regulatory compliance milestone",
                "customer growth",
                "security enhancement",
                "digital transformation"
            ],
            "retail": [
                "omnichannel expansion",
                "customer experience improvements",
                "supply chain optimization",
                "sustainability initiatives",
                "e-commerce growth"
            ]
        }
        
        industry_achievements = achievements.get(industry, achievements['technology'])
        return random.choice(industry_achievements)
    
    def _create_personalization_prompt(self, template: Dict[str, str], 
                                     context: Dict[str, Any], 
                                     email_type: str) -> str:
        """Create AI prompt for email personalization"""
        
        base_prompt = f"""
        Create a highly personalized {email_type} email using the following information:
        
        Lead Information:
        - Name: {context['lead_name']}
        - Company: {context['company_name']}
        - Title: {context['title']}
        - Industry: {context['industry']}
        - Company Size: {context['company_size']}
        
        Context:
        - Pain Point: {context['pain_point']}
        - Benefit: {context['benefit']}
        - Recent Achievement: {context['recent_achievement']}
        - Custom Context: {context['custom_context']}
        
        Base Template:
        Subject: {template['subject']}
        Body: {template['body']}
        
        Requirements:
        1. Make the email feel personal and relevant to their specific situation
        2. Reference their company and role naturally
        3. Create urgency without being pushy
        4. Focus on value proposition
        5. Keep it conversational and professional
        6. Include a clear call-to-action
        
        Please respond in this exact format:
        SUBJECT: [personalized subject line]
        BODY: [personalized email body]
        """
        
        return base_prompt
    
    def _parse_ai_response(self, ai_content: str, template: Dict[str, str]) -> tuple:
        """Parse AI response to extract subject and body"""
        try:
            lines = ai_content.split('\n')
            subject = ""
            body_lines = []
            in_body = False
            
            for line in lines:
                line = line.strip()
                if line.startswith('SUBJECT:'):
                    subject = line.replace('SUBJECT:', '').strip()
                elif line.startswith('BODY:'):
                    body_lines.append(line.replace('BODY:', '').strip())
                    in_body = True
                elif in_body and line:
                    body_lines.append(line)
            
            # If parsing failed, use template
            if not subject or not body_lines:
                return template['subject'], template['body']
            
            body = '\n'.join(body_lines)
            return subject, body
            
        except Exception as e:
            logger.error(f"Error parsing AI response: {str(e)}")
            return template['subject'], template['body']
    
    def _apply_personalization(self, text: str, lead_data: Dict[str, Any]) -> str:
        """Apply final personalization to email text"""
        replacements = {
            '{first_name}': lead_data.get('first_name', ''),
            '{last_name}': lead_data.get('last_name', ''),
            '{company_name}': lead_data.get('company', 'your company'),
            '{title}': lead_data.get('title', ''),
            '{industry}': lead_data.get('industry', 'technology'),
            '{company_size}': lead_data.get('company_size', 'medium'),
            '{email_signature}': settings.EMAIL_SIGNATURE
        }
        
        for placeholder, value in replacements.items():
            text = text.replace(placeholder, value)
        
        return text
    
    def _calculate_personalization_score(self, lead_data: Dict[str, Any], body: str) -> float:
        """Calculate how personalized the email is (0-100)"""
        score = 0.0
        
        # Check for personalization elements
        if lead_data.get('first_name') and lead_data['first_name'].lower() in body.lower():
            score += 20
        if lead_data.get('company') and lead_data['company'].lower() in body.lower():
            score += 20
        if lead_data.get('title') and lead_data['title'].lower() in body.lower():
            score += 15
        if lead_data.get('industry') and lead_data['industry'].lower() in body.lower():
            score += 15
        
        # Check for dynamic content
        if any(word in body.lower() for word in ['recent', 'latest', 'new', 'growing']):
            score += 10
        if any(word in body.lower() for word in ['specifically', 'particularly', 'especially']):
            score += 10
        if any(word in body.lower() for word in ['challenge', 'opportunity', 'solution']):
            score += 10
        
        return min(score, 100.0)
    
    def _fallback_personalization(self, lead_data: Dict[str, Any], 
                                 email_type: str) -> Dict[str, str]:
        """Fallback personalization using templates when AI fails"""
        template = EMAIL_TEMPLATES.get(email_type, EMAIL_TEMPLATES["initial_outreach"])
        
        subject = self._apply_personalization(template['subject'], lead_data)
        body = self._apply_personalization(template['body'], lead_data)
        
        return {
            "subject": subject,
            "body": body,
            "email_type": email_type,
            "personalization_score": 50.0  # Lower score for template-based
        }
    
    def generate_follow_up_sequence(self, lead_data: Dict[str, Any], 
                                   initial_email_sent: datetime) -> List[Dict[str, Any]]:
        """Generate a sequence of follow-up emails"""
        follow_ups = []
        
        # Follow-up 1 (3 days later)
        follow_up_1_date = initial_email_sent + timedelta(days=settings.FOLLOW_UP_DELAY_DAYS)
        follow_up_1 = self.generate_personalized_email(
            lead_data, 
            "follow_up_1",
            f"Following up on initial outreach sent on {initial_email_sent.strftime('%Y-%m-%d')}"
        )
        follow_up_1['scheduled_date'] = follow_up_1_date
        follow_ups.append(follow_up_1)
        
        # Follow-up 2 (7 days later)
        follow_up_2_date = initial_email_sent + timedelta(days=7)
        follow_up_2 = self.generate_personalized_email(
            lead_data,
            "follow_up_2",
            f"Final follow-up attempt after initial outreach and first follow-up"
        )
        follow_up_2['scheduled_date'] = follow_up_2_date
        follow_ups.append(follow_up_2)
        
        return follow_ups
    
    def analyze_email_performance(self, email_logs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze email performance and suggest improvements"""
        if not email_logs:
            return {"error": "No email logs provided"}
        
        total_emails = len(email_logs)
        opened_emails = sum(1 for log in email_logs if log.get('opened_at'))
        replied_emails = sum(1 for log in email_logs if log.get('replied_at'))
        
        open_rate = (opened_emails / total_emails * 100) if total_emails > 0 else 0
        reply_rate = (replied_emails / total_emails * 100) if total_emails > 0 else 0
        
        # Analyze subject line performance
        subjects = [log.get('subject', '') for log in email_logs]
        high_performing_subjects = []
        
        for subject in subjects:
            if any(word in subject.lower() for word in ['question', 'quick', 'help', 'solution']):
                high_performing_subjects.append(subject)
        
        # Generate AI insights
        try:
            prompt = f"""
            Analyze these email performance metrics and provide insights:
            
            Total Emails: {total_emails}
            Open Rate: {open_rate:.1f}%
            Reply Rate: {reply_rate:.1f}%
            
            Sample Subject Lines:
            {subjects[:5]}
            
            Please provide:
            1. Performance assessment
            2. Improvement suggestions
            3. Best practices for this industry
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an email marketing expert who analyzes campaign performance and provides actionable insights."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=300,
                temperature=0.5
            )
            
            ai_insights = response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating AI insights: {str(e)}")
            ai_insights = "Unable to generate AI insights at this time."
        
        return {
            "total_emails": total_emails,
            "open_rate": open_rate,
            "reply_rate": reply_rate,
            "high_performing_subjects": high_performing_subjects,
            "ai_insights": ai_insights,
            "recommendations": self._generate_recommendations(open_rate, reply_rate)
        }
    
    def _generate_recommendations(self, open_rate: float, reply_rate: float) -> List[str]:
        """Generate recommendations based on performance metrics"""
        recommendations = []
        
        if open_rate < 20:
            recommendations.extend([
                "Improve subject lines - try questions or urgency",
                "Test different send times",
                "Segment your audience better"
            ])
        elif open_rate < 40:
            recommendations.append("Subject lines are decent, focus on content quality")
        
        if reply_rate < 5:
            recommendations.extend([
                "Make emails more personal and relevant",
                "Improve value proposition clarity",
                "Add social proof or case studies"
            ])
        elif reply_rate < 15:
            recommendations.append("Good reply rate, optimize for conversions")
        
        return recommendations
