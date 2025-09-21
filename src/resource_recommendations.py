"""
Mental Health Resource Recommendation System
Intelligent system to recommend resources, coping strategies, and professional help
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
import random

from .emotion_analysis import EmotionType, IntensityLevel, EmotionAnalysis

logger = logging.getLogger(__name__)

class ResourceType(Enum):
    COPING_STRATEGY = "coping_strategy"
    PROFESSIONAL_HELP = "professional_help"
    SELF_HELP_TOOL = "self_help_tool"
    EDUCATIONAL_CONTENT = "educational_content"
    CRISIS_RESOURCE = "crisis_resource"
    COMMUNITY_SUPPORT = "community_support"
    EMERGENCY_CONTACT = "emergency_contact"

@dataclass
class MentalHealthResource:
    """Mental health resource with metadata"""
    id: str
    title: str
    description: str
    resource_type: ResourceType
    target_emotions: List[EmotionType]
    intensity_levels: List[IntensityLevel]
    cultural_relevance: float  # 0-1 score for Indian youth relevance
    accessibility: str  # "free", "paid", "subscription"
    format: str  # "text", "video", "audio", "interactive", "contact"
    estimated_time: str  # "2 minutes", "10 minutes", "ongoing"
    url: Optional[str] = None
    contact_info: Optional[str] = None
    instructions: Optional[str] = None
    safety_level: str = "safe"  # "safe", "supervised", "emergency"

class IndianMentalHealthResourceDB:
    """Database of mental health resources for Indian youth"""
    
    def __init__(self):
        self.resources = self._load_resources()
        self.coping_strategies = self._load_coping_strategies()
        self.professional_contacts = self._load_professional_contacts()
        
    def _load_resources(self) -> List[MentalHealthResource]:
        """Load comprehensive mental health resources"""
        resources = [
            # Crisis Resources
            MentalHealthResource(
                id="crisis_vandrevala",
                title="Vandrevala Foundation 24/7 Helpline",
                description="Free, confidential 24/7 crisis support in multiple Indian languages",
                resource_type=ResourceType.CRISIS_RESOURCE,
                target_emotions=[EmotionType.SADNESS, EmotionType.FEAR, EmotionType.OVERWHELM],
                intensity_levels=[IntensityLevel.SEVERE, IntensityLevel.HIGH],
                cultural_relevance=1.0,
                accessibility="free",
                format="contact",
                estimated_time="immediate",
                contact_info="1860-2662-345 / 1800-2333-330",
                safety_level="emergency"
            ),
            
            MentalHealthResource(
                id="crisis_aasra",
                title="AASRA Suicide Prevention",
                description="Mumbai-based 24/7 suicide prevention helpline",
                resource_type=ResourceType.CRISIS_RESOURCE,
                target_emotions=[EmotionType.SADNESS, EmotionType.NUMBNESS],
                intensity_levels=[IntensityLevel.SEVERE],
                cultural_relevance=0.9,
                accessibility="free",
                format="contact",
                estimated_time="immediate",
                contact_info="022-27546669",
                safety_level="emergency"
            ),
            
            # Professional Help
            MentalHealthResource(
                id="prof_practo",
                title="Practo Online Therapy",
                description="Connect with licensed therapists online - convenient for students",
                resource_type=ResourceType.PROFESSIONAL_HELP,
                target_emotions=[EmotionType.ANXIETY, EmotionType.SADNESS, EmotionType.OVERWHELM],
                intensity_levels=[IntensityLevel.MODERATE, IntensityLevel.HIGH],
                cultural_relevance=0.8,
                accessibility="paid",
                format="video",
                estimated_time="45-60 minutes per session",
                url="https://www.practo.com/consult/therapy",
                safety_level="supervised"
            ),
            
            MentalHealthResource(
                id="prof_betterhelp_india",
                title="Local Psychology Centers",
                description="Find local psychologists and counselors in your city",
                resource_type=ResourceType.PROFESSIONAL_HELP,
                target_emotions=[EmotionType.ANXIETY, EmotionType.SADNESS, EmotionType.CONFUSION],
                intensity_levels=[IntensityLevel.MODERATE, IntensityLevel.HIGH, IntensityLevel.SEVERE],
                cultural_relevance=1.0,
                accessibility="paid",
                format="in-person",
                estimated_time="ongoing",
                instructions="Search for 'psychologist near me' or ask for referrals from your doctor",
                safety_level="supervised"
            ),
            
            # Self-Help Tools
            MentalHealthResource(
                id="tool_breathing",
                title="4-7-8 Breathing Technique",
                description="Simple breathing exercise to calm anxiety and stress",
                resource_type=ResourceType.SELF_HELP_TOOL,
                target_emotions=[EmotionType.ANXIETY, EmotionType.FEAR, EmotionType.OVERWHELM],
                intensity_levels=[IntensityLevel.LOW, IntensityLevel.MODERATE, IntensityLevel.HIGH],
                cultural_relevance=1.0,
                accessibility="free",
                format="interactive",
                estimated_time="5 minutes",
                instructions="Breathe in for 4 counts, hold for 7, exhale for 8. Repeat 4 times.",
                safety_level="safe"
            ),
            
            MentalHealthResource(
                id="tool_journaling",
                title="Gratitude Journaling",
                description="Daily practice to shift focus to positive aspects of life",
                resource_type=ResourceType.SELF_HELP_TOOL,
                target_emotions=[EmotionType.SADNESS, EmotionType.LONELINESS, EmotionType.OVERWHELM],
                intensity_levels=[IntensityLevel.LOW, IntensityLevel.MODERATE],
                cultural_relevance=0.9,
                accessibility="free",
                format="text",
                estimated_time="10 minutes daily",
                instructions="Write 3 things you're grateful for each day, however small",
                safety_level="safe"
            ),
            
            MentalHealthResource(
                id="tool_meditation",
                title="Mindfulness Meditation",
                description="Guided meditation specifically for Indian youth",
                resource_type=ResourceType.SELF_HELP_TOOL,
                target_emotions=[EmotionType.ANXIETY, EmotionType.OVERWHELM, EmotionType.ANGER],
                intensity_levels=[IntensityLevel.MODERATE, IntensityLevel.HIGH],
                cultural_relevance=1.0,
                accessibility="free",
                format="audio",
                estimated_time="10-20 minutes",
                url="https://www.headspace.com/meditation/anxiety",
                safety_level="safe"
            ),
            
            # Educational Content
            MentalHealthResource(
                id="edu_anxiety_understanding",
                title="Understanding Anxiety in Indian Students",
                description="Educational content about anxiety specific to academic pressure",
                resource_type=ResourceType.EDUCATIONAL_CONTENT,
                target_emotions=[EmotionType.ANXIETY, EmotionType.FEAR],
                intensity_levels=[IntensityLevel.LOW, IntensityLevel.MODERATE],
                cultural_relevance=1.0,
                accessibility="free",
                format="text",
                estimated_time="15 minutes",
                url="https://www.nimhans.ac.in/",
                safety_level="safe"
            ),
            
            # Community Support
            MentalHealthResource(
                id="community_7cups",
                title="7 Cups - Anonymous Peer Support",
                description="Connect with trained listeners for emotional support",
                resource_type=ResourceType.COMMUNITY_SUPPORT,
                target_emotions=[EmotionType.LONELINESS, EmotionType.SADNESS, EmotionType.CONFUSION],
                intensity_levels=[IntensityLevel.LOW, IntensityLevel.MODERATE],
                cultural_relevance=0.7,
                accessibility="free",
                format="text",
                estimated_time="ongoing",
                url="https://www.7cups.com/",
                safety_level="safe"
            ),
            
            MentalHealthResource(
                id="community_reddit_india",
                title="r/MentalHealthIndia Community",
                description="Reddit community for mental health discussions in Indian context",
                resource_type=ResourceType.COMMUNITY_SUPPORT,
                target_emotions=[EmotionType.LONELINESS, EmotionType.CONFUSION],
                intensity_levels=[IntensityLevel.LOW, IntensityLevel.MODERATE],
                cultural_relevance=1.0,
                accessibility="free",
                format="text",
                estimated_time="ongoing",
                url="https://www.reddit.com/r/MentalHealthIndia/",
                safety_level="safe"
            )
        ]
        
        return resources
    
    def _load_coping_strategies(self) -> Dict[str, List[str]]:
        """Load situation-specific coping strategies"""
        return {
            "academic_stress": [
                "Break large tasks into smaller, manageable chunks",
                "Use the Pomodoro Technique (25-minute focused study sessions)",
                "Create a realistic study schedule with breaks",
                "Practice saying 'I am doing my best' instead of 'I must be perfect'",
                "Talk to teachers or counselors about deadline extensions if needed",
                "Remember: Your worth is not determined by your grades"
            ],
            
            "family_pressure": [
                "Have an honest conversation with family about your feelings",
                "Set small, achievable goals to show progress",
                "Find one family member who might be more understanding",
                "Practice assertive communication: 'I understand your concerns, and here's how I'm addressing them'",
                "Remember that disappointing others sometimes is part of growing up",
                "Seek support from friends who understand similar pressures"
            ],
            
            "social_anxiety": [
                "Start with small social interactions (greeting a classmate)",
                "Practice deep breathing before social situations",
                "Prepare conversation topics in advance",
                "Focus on listening rather than trying to impress others",
                "Join clubs or activities aligned with your interests",
                "Remember: Most people are focused on themselves, not judging you"
            ],
            
            "relationship_issues": [
                "Give yourself time to process emotions after conflicts",
                "Practice 'I' statements when communicating ('I feel...' instead of 'You always...')",
                "Set healthy boundaries in relationships",
                "Remember that some relationships are seasonal - and that's okay",
                "Focus on quality friendships over popularity",
                "Don't lose yourself trying to please others"
            ],
            
            "future_anxiety": [
                "Focus on what you can control today",
                "Create a flexible plan rather than rigid expectations",
                "Talk to professionals in fields you're interested in",
                "Remember that career paths are rarely linear",
                "Develop skills that are transferable across industries",
                "Practice self-compassion: your timeline is your own"
            ],
            
            "loneliness": [
                "Reach out to one person each day, even with a simple message",
                "Join online communities related to your interests",
                "Volunteer for causes you care about",
                "Try new activities where you might meet like-minded people",
                "Practice self-companionship: do things you enjoy alone",
                "Remember: feeling lonely doesn't mean you're alone"
            ]
        }
    
    def _load_professional_contacts(self) -> Dict[str, List[Dict[str, str]]]:
        """Load professional mental health contacts by city"""
        return {
            "mumbai": [
                {"name": "Mpower Centre", "phone": "1800-120-820050", "speciality": "Youth mental health"},
                {"name": "Fortis Hospital - Psychiatry", "phone": "022-6754-4444", "speciality": "General psychiatry"},
            ],
            "delhi": [
                {"name": "VIMHANS Hospital", "phone": "011-4211-1000", "speciality": "Mental health & neurosciences"},
                {"name": "Apollo Hospital - Psychology", "phone": "011-2692-5858", "speciality": "Clinical psychology"},
            ],
            "bangalore": [
                {"name": "NIMHANS", "phone": "080-2699-5000", "speciality": "Premier mental health institute"},
                {"name": "Cadabams Hospital", "phone": "097414-88888", "speciality": "Mental health & addiction"},
            ],
            "chennai": [
                {"name": "Sneha Suicide Prevention", "phone": "044-2464-0050", "speciality": "Crisis intervention"},
                {"name": "Apollo Hospital - Psychiatry", "phone": "044-2829-3333", "speciality": "General psychiatry"},
            ],
            "pune": [
                {"name": "Sahyadri Hospital - Mental Health", "phone": "020-6796-0000", "speciality": "Mental health services"},
                {"name": "Ruby Hall Clinic - Psychology", "phone": "020-2611-2299", "speciality": "Clinical psychology"},
            ]
        }

class ResourceRecommendationEngine:
    """Intelligent resource recommendation engine"""
    
    def __init__(self):
        self.resource_db = IndianMentalHealthResourceDB()
        
    def recommend_resources(
        self, 
        emotion_analysis: EmotionAnalysis,
        cultural_markers: List[str] = None,
        user_preferences: Dict[str, any] = None,
        max_recommendations: int = 5
    ) -> List[Tuple[MentalHealthResource, float]]:
        """
        Recommend appropriate resources based on emotion analysis
        Returns list of (resource, relevance_score) tuples
        """
        recommendations = []
        
        for resource in self.resource_db.resources:
            relevance_score = self._calculate_relevance_score(
                resource, emotion_analysis, cultural_markers, user_preferences
            )
            
            if relevance_score > 0.3:  # Minimum threshold
                recommendations.append((resource, relevance_score))
        
        # Sort by relevance score
        recommendations.sort(key=lambda x: x[1], reverse=True)
        
        # Return top recommendations
        return recommendations[:max_recommendations]
    
    def _calculate_relevance_score(
        self,
        resource: MentalHealthResource,
        emotion_analysis: EmotionAnalysis,
        cultural_markers: List[str] = None,
        user_preferences: Dict[str, any] = None
    ) -> float:
        """Calculate relevance score for a resource"""
        score = 0.0
        
        # Emotion matching (40% weight)
        if emotion_analysis.primary_emotion in resource.target_emotions:
            score += 0.4
        
        # Secondary emotion matching (20% weight)
        secondary_emotions = [emotion for emotion, _ in emotion_analysis.secondary_emotions]
        for emotion in secondary_emotions:
            if emotion in resource.target_emotions:
                score += 0.1
                break
        
        # Intensity level matching (20% weight)
        if emotion_analysis.intensity in resource.intensity_levels:
            score += 0.2
        
        # Cultural relevance (10% weight)
        score += resource.cultural_relevance * 0.1
        
        # Crisis priority (emergency boost)
        if emotion_analysis.crisis_indicators and resource.resource_type == ResourceType.CRISIS_RESOURCE:
            score += 0.5
        
        # User preferences (10% weight)
        if user_preferences:
            if user_preferences.get("accessibility") == resource.accessibility:
                score += 0.05
            if user_preferences.get("format") == resource.format:
                score += 0.05
        
        return min(score, 1.0)
    
    def get_coping_strategies(self, cultural_markers: List[str], emotion_type: EmotionType) -> List[str]:
        """Get relevant coping strategies based on cultural context"""
        strategies = []
        
        # Map cultural markers to strategy categories
        marker_to_strategy = {
            "family_pressure": "family_pressure",
            "academic_stress": "academic_stress", 
            "social_pressure": "social_anxiety",
            "relationship_stress": "relationship_issues",
            "career_anxiety": "future_anxiety"
        }
        
        # Get strategies based on cultural markers
        for marker in cultural_markers:
            strategy_category = marker_to_strategy.get(marker)
            if strategy_category and strategy_category in self.resource_db.coping_strategies:
                strategies.extend(self.resource_db.coping_strategies[strategy_category])
        
        # Get general strategies based on emotion
        emotion_to_strategy = {
            EmotionType.LONELINESS: "loneliness",
            EmotionType.ANXIETY: "social_anxiety",
            EmotionType.OVERWHELM: "academic_stress"
        }
        
        if emotion_type in emotion_to_strategy:
            strategy_category = emotion_to_strategy[emotion_type]
            if strategy_category in self.resource_db.coping_strategies:
                strategies.extend(self.resource_db.coping_strategies[strategy_category])
        
        # Remove duplicates and randomize
        unique_strategies = list(set(strategies))
        random.shuffle(unique_strategies)
        
        return unique_strategies[:3]  # Return top 3 strategies
    
    def get_professional_help(self, city: str = None) -> List[Dict[str, str]]:
        """Get professional help contacts based on location"""
        if city and city.lower() in self.resource_db.professional_contacts:
            return self.resource_db.professional_contacts[city.lower()]
        
        # Return general contacts if city not found
        all_contacts = []
        for contacts in self.resource_db.professional_contacts.values():
            all_contacts.extend(contacts)
        
        return all_contacts[:5]  # Return top 5 general contacts
    
    def format_recommendations(self, recommendations: List[Tuple[MentalHealthResource, float]]) -> str:
        """Format recommendations for display"""
        if not recommendations:
            return "I'd like to help you find some resources. Could you tell me more about what you're experiencing?"
        
        formatted = "Here are some resources that might help you:\n\n"
        
        for i, (resource, score) in enumerate(recommendations, 1):
            formatted += f"**{i}. {resource.title}**\n"
            formatted += f"{resource.description}\n"
            
            if resource.contact_info:
                formatted += f"📞 Contact: {resource.contact_info}\n"
            
            if resource.url:
                formatted += f"🔗 Link: {resource.url}\n"
            
            if resource.instructions:
                formatted += f"💡 How to use: {resource.instructions}\n"
            
            formatted += f"⏱️ Time needed: {resource.estimated_time}\n"
            formatted += f"💰 Cost: {resource.accessibility.title()}\n\n"
        
        formatted += "Remember: These resources are suggestions. Choose what feels right for you, and don't hesitate to seek professional help if you need it."
        
        return formatted
    
    def get_emergency_resources(self) -> str:
        """Get immediate emergency resources"""
        emergency_text = """
        🚨 **IMMEDIATE HELP IS AVAILABLE** 🚨
        
        If you're having thoughts of suicide or self-harm, please contact:
        
        **24/7 Crisis Hotlines:**
        📞 Vandrevala Foundation: 1860-2662-345 / 1800-2333-330
        📞 AASRA: 022-27546669  
        📞 Sneha: 044-24640050
        📞 iCALL: 022-25521111
        📞 Fortis Stress Helpline: 8376804102
        
        **Text/WhatsApp:**
        📱 +91 9152987821 (Vandrevala Foundation)
        
        **Emergency Services:**
        🚑 Call 102 (National Emergency Number)
        🏥 Go to nearest hospital emergency room
        👨‍👩‍👧‍👦 Contact a trusted friend or family member immediately
        
        **Remember:** You are not alone. These feelings are temporary, but help is permanent. Your life has value and meaning.
        """
        
        return emergency_text