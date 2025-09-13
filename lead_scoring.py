"""
AI-Powered Lead Scoring and Priority Flagging System
Analyzes leads and assigns scores based on multiple criteria
"""
import json
import re
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import openai
from loguru import logger
from simple_config import settings, LEAD_SCORING_CRITERIA, INDUSTRY_INSIGHTS


class LeadScoringEngine:
    """AI-powered lead scoring and priority flagging system"""
    
    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.GPT_MODEL
    
    def calculate_lead_score(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate comprehensive lead score based on multiple criteria
        
        Args:
            lead_data: Dictionary containing lead information
        
        Returns:
            Dictionary with score breakdown and recommendations
        """
        try:
            # Calculate individual score components
            company_score = self._score_company(lead_data)
            role_score = self._score_role(lead_data)
            industry_score = self._score_industry(lead_data)
            engagement_score = self._score_engagement(lead_data)
            ai_insights = self._get_ai_insights(lead_data)
            
            # Calculate weighted total score
            weights = {
                'company': 0.25,
                'role': 0.30,
                'industry': 0.20,
                'engagement': 0.25
            }
            
            total_score = (
                company_score['score'] * weights['company'] +
                role_score['score'] * weights['role'] +
                industry_score['score'] * weights['industry'] +
                engagement_score['score'] * weights['engagement']
            )
            
            # Determine priority level
            priority = self._determine_priority(total_score)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                lead_data, company_score, role_score, industry_score, engagement_score
            )
            
            return {
                'total_score': round(total_score, 2),
                'priority': priority,
                'score_breakdown': {
                    'company': company_score,
                    'role': role_score,
                    'industry': industry_score,
                    'engagement': engagement_score
                },
                'ai_insights': ai_insights,
                'recommendations': recommendations,
                'calculated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error calculating lead score: {str(e)}")
            return {
                'total_score': 0,
                'priority': 'low',
                'error': str(e)
            }
    
    def _score_company(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Score based on company characteristics"""
        score = 0
        factors = []
        
        # Company size scoring
        company_size = lead_data.get('company_size', '').lower()
        size_scores = {
            'startup': 1,
            'small': 2,
            'medium': 3,
            'large': 4,
            'enterprise': 5
        }
        
        if company_size in size_scores:
            score += size_scores[company_size] * 2
            factors.append(f"Company size: {company_size} (+{size_scores[company_size] * 2})")
        
        # Company name analysis
        company_name = lead_data.get('company', '').lower()
        if company_name:
            # Check for high-value indicators
            high_value_indicators = [
                'inc', 'corp', 'llc', 'ltd', 'group', 'holdings',
                'technologies', 'solutions', 'systems', 'services'
            ]
            
            if any(indicator in company_name for indicator in high_value_indicators):
                score += 2
                factors.append("Professional company structure (+2)")
            
            # Check for tech companies
            tech_indicators = ['tech', 'software', 'digital', 'data', 'ai', 'cloud']
            if any(indicator in company_name for indicator in tech_indicators):
                score += 1
                factors.append("Technology-focused company (+1)")
        
        # Industry match scoring
        industry = lead_data.get('industry', '').lower()
        if industry in ['technology', 'software', 'fintech', 'healthtech']:
            score += 3
            factors.append(f"High-value industry: {industry} (+3)")
        elif industry in ['healthcare', 'finance', 'retail', 'manufacturing']:
            score += 2
            factors.append(f"Good industry: {industry} (+2)")
        else:
            score += 1
            factors.append(f"Standard industry: {industry} (+1)")
        
        return {
            'score': min(score, 10),  # Cap at 10
            'max_score': 10,
            'factors': factors
        }
    
    def _score_role(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Score based on role and seniority"""
        score = 0
        factors = []
        
        title = lead_data.get('title', '').lower()
        
        # Executive level scoring
        c_level_titles = ['ceo', 'cto', 'cfo', 'coo', 'cmo', 'cpo', 'president', 'founder']
        if any(c_title in title for c_title in c_level_titles):
            score += 6
            factors.append("C-level executive (+6)")
        
        # VP level scoring
        vp_titles = ['vp', 'vice president', 'director', 'head of']
        if any(vp_title in title for vp_title in vp_titles):
            score += 4
            factors.append("VP/Director level (+4)")
        
        # Manager level scoring
        manager_titles = ['manager', 'lead', 'senior', 'principal']
        if any(mgr_title in title for mgr_title in manager_titles):
            score += 3
            factors.append("Manager/Senior level (+3)")
        
        # Decision-making indicators
        decision_makers = ['decision', 'budget', 'purchase', 'procurement', 'strategy']
        if any(dm in title for dm in decision_makers):
            score += 2
            factors.append("Decision-making role (+2)")
        
        # Technology roles
        tech_roles = ['engineer', 'developer', 'architect', 'analyst', 'scientist']
        if any(tech_role in title for tech_role in tech_roles):
            score += 1
            factors.append("Technical role (+1)")
        
        # Department scoring
        high_value_departments = ['engineering', 'product', 'strategy', 'operations']
        for dept in high_value_departments:
            if dept in title:
                score += 1
                factors.append(f"High-value department: {dept} (+1)")
                break
        
        return {
            'score': min(score, 10),  # Cap at 10
            'max_score': 10,
            'factors': factors
        }
    
    def _score_industry(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Score based on industry relevance and market conditions"""
        score = 0
        factors = []
        
        industry = lead_data.get('industry', '').lower()
        
        # High-growth industries
        high_growth = ['technology', 'fintech', 'healthtech', 'edtech', 'saas']
        if industry in high_growth:
            score += 4
            factors.append(f"High-growth industry: {industry} (+4)")
        
        # Stable, high-value industries
        stable_high_value = ['healthcare', 'finance', 'retail', 'manufacturing']
        if industry in stable_high_value:
            score += 3
            factors.append(f"Stable high-value industry: {industry} (+3)")
        
        # Emerging industries
        emerging = ['ai', 'blockchain', 'iot', 'cybersecurity', 'clean energy']
        if any(em in industry for em in emerging):
            score += 2
            factors.append(f"Emerging industry: {industry} (+2)")
        
        # Market size consideration
        large_market_industries = ['healthcare', 'finance', 'retail', 'technology']
        if industry in large_market_industries:
            score += 1
            factors.append(f"Large market industry: {industry} (+1)")
        
        return {
            'score': min(score, 10),  # Cap at 10
            'max_score': 10,
            'factors': factors
        }
    
    def _score_engagement(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Score based on engagement history and behavior"""
        score = 0
        factors = []
        
        # Current engagement score
        current_engagement = lead_data.get('engagement_score', 0)
        if current_engagement > 0:
            score += min(current_engagement / 2, 5)  # Convert to 0-5 scale
            factors.append(f"Existing engagement: {current_engagement} (+{min(current_engagement / 2, 5)})")
        
        # Email interaction history
        email_count = lead_data.get('email_count', 0)
        if email_count > 0:
            score += min(email_count, 2)
            factors.append(f"Email interactions: {email_count} (+{min(email_count, 2)})")
        
        # Response history
        replied = lead_data.get('replied', False)
        if replied:
            score += 3
            factors.append("Has replied to emails (+3)")
        
        # Meeting scheduled
        meeting_scheduled = lead_data.get('meeting_scheduled', False)
        if meeting_scheduled:
            score += 4
            factors.append("Meeting scheduled (+4)")
        
        # Website activity (if available)
        website_visits = lead_data.get('website_visits', 0)
        if website_visits > 0:
            score += min(website_visits / 5, 2)
            factors.append(f"Website activity: {website_visits} visits (+{min(website_visits / 5, 2)})")
        
        return {
            'score': min(score, 10),  # Cap at 10
            'max_score': 10,
            'factors': factors
        }
    
    def _get_ai_insights(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get AI-powered insights about the lead"""
        try:
            prompt = f"""
            Analyze this lead and provide insights:
            
            Company: {lead_data.get('company', 'Unknown')}
            Industry: {lead_data.get('industry', 'Unknown')}
            Title: {lead_data.get('title', 'Unknown')}
            Company Size: {lead_data.get('company_size', 'Unknown')}
            Engagement Score: {lead_data.get('engagement_score', 0)}
            
            Please provide:
            1. Likelihood to convert (1-10)
            2. Best approach strategy
            3. Key pain points they likely face
            4. Optimal timing for outreach
            5. Red flags to watch for
            
            Respond in JSON format.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a sales intelligence expert who analyzes leads and provides actionable insights for sales teams."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=300,
                temperature=0.3
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # Try to parse JSON response
            try:
                insights = json.loads(ai_response)
            except json.JSONDecodeError:
                # Fallback to structured response
                insights = {
                    "conversion_likelihood": 5,
                    "approach_strategy": "Standard outreach with value proposition",
                    "pain_points": ["Efficiency", "Cost optimization", "Growth"],
                    "optimal_timing": "Tuesday-Thursday, 10-11 AM or 2-3 PM",
                    "red_flags": ["No clear decision maker", "Budget constraints"]
                }
            
            return insights
            
        except Exception as e:
            logger.error(f"Error getting AI insights: {str(e)}")
            return {
                "conversion_likelihood": 5,
                "approach_strategy": "Standard outreach",
                "pain_points": ["General business challenges"],
                "optimal_timing": "Business hours",
                "red_flags": ["None identified"]
            }
    
    def _determine_priority(self, total_score: float) -> str:
        """Determine priority level based on total score"""
        if total_score >= 8:
            return "hot"
        elif total_score >= 6:
            return "warm"
        elif total_score >= 4:
            return "medium"
        else:
            return "cold"
    
    def _generate_recommendations(self, lead_data: Dict[str, Any], 
                                company_score: Dict, role_score: Dict,
                                industry_score: Dict, engagement_score: Dict) -> List[str]:
        """Generate actionable recommendations for the lead"""
        recommendations = []
        
        # Company-based recommendations
        if company_score['score'] >= 7:
            recommendations.append("High-value company - prioritize for executive outreach")
        elif company_score['score'] <= 3:
            recommendations.append("Smaller company - focus on cost-effective solutions")
        
        # Role-based recommendations
        if role_score['score'] >= 7:
            recommendations.append("Senior decision maker - prepare executive-level materials")
        elif role_score['score'] <= 3:
            recommendations.append("Individual contributor - focus on personal productivity benefits")
        
        # Industry-based recommendations
        industry = lead_data.get('industry', '').lower()
        if industry in ['technology', 'fintech']:
            recommendations.append("Tech-savvy audience - emphasize innovation and ROI")
        elif industry in ['healthcare', 'finance']:
            recommendations.append("Compliance-focused - highlight security and regulatory features")
        
        # Engagement-based recommendations
        if engagement_score['score'] >= 7:
            recommendations.append("Highly engaged - move to sales qualification")
        elif engagement_score['score'] <= 3:
            recommendations.append("Low engagement - try different messaging or timing")
        
        # General recommendations
        if lead_data.get('engagement_score', 0) > 10:
            recommendations.append("Hot lead - schedule immediate follow-up call")
        
        if not recommendations:
            recommendations.append("Standard outreach approach recommended")
        
        return recommendations
    
    def batch_score_leads(self, leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Score multiple leads in batch"""
        scored_leads = []
        
        for lead in leads:
            try:
                score_result = self.calculate_lead_score(lead)
                lead['scoring'] = score_result
                scored_leads.append(lead)
                
                logger.info(f"Scored lead {lead.get('email', 'unknown')}: {score_result['total_score']}")
                
            except Exception as e:
                logger.error(f"Error scoring lead {lead.get('email', 'unknown')}: {str(e)}")
                lead['scoring'] = {'error': str(e), 'total_score': 0}
                scored_leads.append(lead)
        
        # Sort by score
        scored_leads.sort(key=lambda x: x.get('scoring', {}).get('total_score', 0), reverse=True)
        
        return scored_leads
    
    def get_high_priority_leads(self, leads: List[Dict[str, Any]], 
                              min_score: float = 7.0) -> List[Dict[str, Any]]:
        """Get leads above a certain score threshold"""
        high_priority = []
        
        for lead in leads:
            scoring = lead.get('scoring', {})
            if scoring.get('total_score', 0) >= min_score:
                high_priority.append(lead)
        
        return high_priority
    
    def update_lead_priority_flags(self, leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Update priority flags for leads based on scoring"""
        for lead in leads:
            scoring = lead.get('scoring', {})
            priority = scoring.get('priority', 'cold')
            
            # Update lead status based on priority
            if priority == 'hot':
                lead['status'] = 'hot'
                lead['priority_flag'] = True
            elif priority == 'warm':
                lead['status'] = 'warm'
                lead['priority_flag'] = False
            else:
                lead['status'] = 'cold'
                lead['priority_flag'] = False
        
        return leads
    
    def generate_lead_report(self, leads: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate a comprehensive lead scoring report"""
        if not leads:
            return {"error": "No leads provided"}
        
        # Calculate statistics
        total_leads = len(leads)
        scored_leads = [lead for lead in leads if 'scoring' in lead and 'total_score' in lead['scoring']]
        
        if not scored_leads:
            return {"error": "No scored leads found"}
        
        scores = [lead['scoring']['total_score'] for lead in scored_leads]
        priorities = [lead['scoring'].get('priority', 'cold') for lead in scored_leads]
        
        # Priority distribution
        priority_dist = {}
        for priority in priorities:
            priority_dist[priority] = priority_dist.get(priority, 0) + 1
        
        # Industry distribution
        industries = {}
        for lead in scored_leads:
            industry = lead.get('industry', 'Unknown')
            industries[industry] = industries.get(industry, 0) + 1
        
        # Top performing leads
        top_leads = sorted(scored_leads, key=lambda x: x['scoring']['total_score'], reverse=True)[:10]
        
        return {
            'summary': {
                'total_leads': total_leads,
                'scored_leads': len(scored_leads),
                'average_score': round(sum(scores) / len(scores), 2),
                'max_score': max(scores),
                'min_score': min(scores)
            },
            'priority_distribution': priority_dist,
            'industry_distribution': industries,
            'top_leads': [
                {
                    'email': lead.get('email', 'Unknown'),
                    'company': lead.get('company', 'Unknown'),
                    'score': lead['scoring']['total_score'],
                    'priority': lead['scoring'].get('priority', 'cold')
                }
                for lead in top_leads
            ],
            'recommendations': self._generate_report_recommendations(priority_dist, industries)
        }
    
    def _generate_report_recommendations(self, priority_dist: Dict, 
                                       industries: Dict) -> List[str]:
        """Generate recommendations based on lead distribution"""
        recommendations = []
        
        # Priority-based recommendations
        hot_count = priority_dist.get('hot', 0)
        warm_count = priority_dist.get('warm', 0)
        cold_count = priority_dist.get('cold', 0)
        
        if hot_count > 0:
            recommendations.append(f"Focus on {hot_count} hot leads for immediate outreach")
        
        if warm_count > warm_count + cold_count:
            recommendations.append("Good warm lead ratio - continue current strategy")
        elif cold_count > warm_count + hot_count:
            recommendations.append("High cold lead ratio - improve targeting and messaging")
        
        # Industry-based recommendations
        top_industry = max(industries.items(), key=lambda x: x[1]) if industries else None
        if top_industry:
            recommendations.append(f"Focus on {top_industry[0]} industry (largest segment)")
        
        return recommendations
