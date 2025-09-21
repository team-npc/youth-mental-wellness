"""
Crisis Detection and Emergency Response System
Advanced crisis detection with immediate intervention protocols
"""

import re
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta
import json

from .emotion_analysis import EmotionAnalysis, EmotionType, IntensityLevel

logger = logging.getLogger(__name__)

class CrisisLevel(Enum):
    NO_CRISIS = "no_crisis"
    MILD_CONCERN = "mild_concern"
    MODERATE_RISK = "moderate_risk"
    HIGH_RISK = "high_risk"
    IMMINENT_DANGER = "imminent_danger"

class CrisisType(Enum):
    SUICIDE_IDEATION = "suicide_ideation"
    SELF_HARM = "self_harm"
    SEVERE_DEPRESSION = "severe_depression"
    PANIC_ATTACK = "panic_attack"
    ABUSE_DISCLOSURE = "abuse_disclosure"
    SUBSTANCE_ABUSE = "substance_abuse"
    PSYCHOTIC_EPISODE = "psychotic_episode"
    EATING_DISORDER = "eating_disorder"

@dataclass
class CrisisAssessment:
    """Comprehensive crisis assessment result"""
    crisis_level: CrisisLevel
    crisis_types: List[CrisisType]
    confidence_score: float
    immediate_risk_factors: List[str]
    protective_factors: List[str]
    recommended_actions: List[str]
    emergency_contacts: List[Dict[str, str]]
    safety_plan_elements: List[str]
    follow_up_required: bool
    assessment_timestamp: datetime

class CrisisDetectionEngine:
    """Advanced crisis detection system for mental health emergencies"""
    
    def __init__(self):
        self.crisis_patterns = self._load_crisis_patterns()
        self.protective_indicators = self._load_protective_indicators()
        self.emergency_protocols = self._load_emergency_protocols()
        
    def _load_crisis_patterns(self) -> Dict[CrisisType, Dict[str, List[str]]]:
        """Load comprehensive crisis detection patterns"""
        return {
            CrisisType.SUICIDE_IDEATION: {
                "direct": [
                    r"want to die|wish I was dead|better off dead",
                    r"kill myself|suicide|end it all|can't go on",
                    r"no point in living|life is meaningless|why bother",
                    r"everyone would be better without me|burden",
                    r"planning to|going to kill|going to die",
                    r"mar jaana chahta hun|zindagi se tang|jeena nahi chahta",
                    r"khatam kar dena chahta hun|maut aa jaye"
                ],
                "indirect": [
                    r"nothing matters anymore|what's the point",
                    r"final goodbye|last time|saying bye",
                    r"giving away|donating|taking care of",
                    r"sorry for everything|forgive me",
                    r"tired of fighting|can't do this anymore",
                    r"darkness|empty|hollow|void",
                    r"sab kuch khatam|koi umeed nahi"
                ],
                "behavioral": [
                    r"making final arrangements|writing letters",
                    r"researching methods|looking up ways",
                    r"sudden mood improvement after depression",
                    r"withdrawing from everyone|isolating completely"
                ]
            },
            
            CrisisType.SELF_HARM: {
                "direct": [
                    r"cut myself|cutting|razor|blade",
                    r"hurt myself|harm myself|punish myself",
                    r"burning|scratching|hitting myself",
                    r"deserve pain|need to hurt|pain helps",
                    r"khud ko nuksan|apne aap ko maarna"
                ],
                "indirect": [
                    r"scars|marks|wounds|injuries",
                    r"hiding arms|long sleeves|covering up",
                    r"blood|bleeding|bandages",
                    r"release|relief through pain|numbness"
                ]
            },
            
            CrisisType.SEVERE_DEPRESSION: {
                "direct": [
                    r"completely hopeless|no hope left|hopeless",
                    r"worthless|useless|failure|mistake",
                    r"can't function|can't get out of bed",
                    r"sleeping all day|can't sleep at all",
                    r"lost interest in everything|nothing enjoyable",
                    r"bilkul nirash|koi faayda nahi|bekar"
                ],
                "physical": [
                    r"no appetite|can't eat|lost weight",
                    r"exhausted|no energy|too tired",
                    r"headaches|body aches|physical pain",
                    r"concentration problems|can't focus"
                ]
            },
            
            CrisisType.PANIC_ATTACK: {
                "direct": [
                    r"can't breathe|suffocating|choking",
                    r"heart racing|chest pain|chest tight",
                    r"dizzy|lightheaded|fainting",
                    r"panic attack|anxiety attack|losing control",
                    r"going crazy|losing mind|not real",
                    r"ghabrahat|sans nahi aa raha|dil zor se dhadak raha"
                ],
                "immediate": [
                    r"happening now|right now|currently",
                    r"help me|need help immediately|emergency"
                ]
            },
            
            CrisisType.ABUSE_DISCLOSURE: {
                "direct": [
                    r"someone hurt me|abused|molested|raped",
                    r"touching inappropriately|sexual abuse",
                    r"hitting me|beating me|physical abuse",
                    r"threats|threatening me|scared of",
                    r"unsafe at home|afraid to go home"
                ],
                "indirect": [
                    r"something happened|someone did something",
                    r"can't tell anyone|secret|ashamed",
                    r"it's my fault|I deserved it|I should have"
                ]
            },
            
            CrisisType.SUBSTANCE_ABUSE: {
                "direct": [
                    r"overdose|too many pills|took everything",
                    r"drinking too much|drunk|alcohol problem",
                    r"drugs|substance|addiction|dependent",
                    r"can't stop|need help stopping|withdrawal"
                ],
                "concern": [
                    r"mixing with|combining|taking with alcohol",
                    r"don't remember|blackout|lost time",
                    r"hiding from family|lying about"
                ]
            }
        }
    
    def _load_protective_indicators(self) -> List[str]:
        """Load protective factors that reduce crisis risk"""
        return [
            "family support", "close friends", "religious beliefs", "spiritual connection",
            "therapy", "counseling", "medication", "doctor", "treatment",
            "goals", "plans", "future", "hope", "dreams", "aspirations",
            "pets", "animals", "responsibility", "people depend on me",
            "getting better", "improving", "healing", "recovery",
            "support group", "community", "help", "reaching out",
            "coping strategies", "breathing", "meditation", "exercise",
            "creative outlets", "art", "music", "writing", "hobbies"
        ]
    
    def _load_emergency_protocols(self) -> Dict[CrisisLevel, Dict[str, any]]:
        """Load emergency response protocols"""
        return {
            CrisisLevel.IMMINENT_DANGER: {
                "immediate_actions": [
                    "Provide crisis hotline numbers immediately",
                    "Encourage calling emergency services (102)",
                    "Suggest contacting trusted person immediately",
                    "Stay with the person until help arrives (if possible)",
                    "Do not leave person alone"
                ],
                "response_priority": "EMERGENCY",
                "professional_referral": "IMMEDIATE",
                "follow_up": "WITHIN_HOURS",
                "safety_measures": [
                    "Remove means of self-harm if possible",
                    "Ensure someone stays with the person",
                    "Call emergency services if necessary"
                ]
            },
            
            CrisisLevel.HIGH_RISK: {
                "immediate_actions": [
                    "Provide crisis resources and hotlines",
                    "Encourage professional help within 24 hours",
                    "Help create safety plan",
                    "Identify support network",
                    "Schedule follow-up conversation"
                ],
                "response_priority": "URGENT",
                "professional_referral": "WITHIN_24_HOURS",
                "follow_up": "WITHIN_DAY",
                "safety_measures": [
                    "Create detailed safety plan",
                    "Identify warning signs",
                    "List coping strategies"
                ]
            },
            
            CrisisLevel.MODERATE_RISK: {
                "immediate_actions": [
                    "Provide support resources",
                    "Encourage professional consultation",
                    "Offer coping strategies",
                    "Check protective factors",
                    "Plan regular check-ins"
                ],
                "response_priority": "IMPORTANT",
                "professional_referral": "WITHIN_WEEK",
                "follow_up": "WITHIN_DAYS",
                "safety_measures": [
                    "Develop coping plan",
                    "Strengthen support network",
                    "Monitor symptoms"
                ]
            }
        }
    
    def assess_crisis_level(
        self, 
        user_message: str, 
        emotion_analysis: EmotionAnalysis,
        conversation_history: List[str] = None
    ) -> CrisisAssessment:
        """Comprehensive crisis assessment"""
        
        try:
            # Detect crisis types and severity
            crisis_types = self._detect_crisis_types(user_message)
            crisis_level = self._determine_crisis_level(user_message, emotion_analysis, crisis_types)
            
            # Calculate confidence score
            confidence = self._calculate_confidence(user_message, crisis_types, emotion_analysis)
            
            # Identify risk and protective factors
            risk_factors = self._identify_risk_factors(user_message, emotion_analysis)
            protective_factors = self._identify_protective_factors(user_message)
            
            # Generate recommendations
            recommended_actions = self._generate_recommendations(crisis_level, crisis_types)
            emergency_contacts = self._get_emergency_contacts(crisis_level)
            safety_plan = self._create_safety_plan(crisis_level, protective_factors)
            
            # Determine follow-up needs
            follow_up_required = crisis_level.value in ["moderate_risk", "high_risk", "imminent_danger"]
            
            return CrisisAssessment(
                crisis_level=crisis_level,
                crisis_types=crisis_types,
                confidence_score=confidence,
                immediate_risk_factors=risk_factors,
                protective_factors=protective_factors,
                recommended_actions=recommended_actions,
                emergency_contacts=emergency_contacts,
                safety_plan_elements=safety_plan,
                follow_up_required=follow_up_required,
                assessment_timestamp=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Error in crisis assessment: {e}")
            # Return safe default for errors
            return CrisisAssessment(
                crisis_level=CrisisLevel.MODERATE_RISK,  # Err on side of caution
                crisis_types=[],
                confidence_score=0.5,
                immediate_risk_factors=["Unable to assess - technical error"],
                protective_factors=[],
                recommended_actions=["Seek professional help immediately"],
                emergency_contacts=self._get_emergency_contacts(CrisisLevel.HIGH_RISK),
                safety_plan_elements=["Contact crisis helpline", "Reach out to trusted person"],
                follow_up_required=True,
                assessment_timestamp=datetime.now()
            )
    
    def _detect_crisis_types(self, message: str) -> List[CrisisType]:
        """Detect specific types of crisis from message"""
        detected_types = []
        message_lower = message.lower()
        
        for crisis_type, pattern_categories in self.crisis_patterns.items():
            crisis_detected = False
            
            for category, patterns in pattern_categories.items():
                for pattern in patterns:
                    if re.search(pattern, message_lower):
                        crisis_detected = True
                        break
                if crisis_detected:
                    break
            
            if crisis_detected:
                detected_types.append(crisis_type)
        
        return detected_types
    
    def _determine_crisis_level(
        self, 
        message: str, 
        emotion_analysis: EmotionAnalysis,
        crisis_types: List[CrisisType]
    ) -> CrisisLevel:
        """Determine overall crisis level"""
        
        if not crisis_types and emotion_analysis.intensity != IntensityLevel.SEVERE:
            return CrisisLevel.NO_CRISIS
        
        message_lower = message.lower()
        
        # Imminent danger indicators
        imminent_indicators = [
            r"right now|today|tonight|planning to",
            r"have the pills|have the rope|have the gun",
            r"saying goodbye|this is it|final message",
            r"ab bas|abhi kar rahe hain|aaj hi"
        ]
        
        for indicator in imminent_indicators:
            if re.search(indicator, message_lower):
                return CrisisLevel.IMMINENT_DANGER
        
        # High risk indicators
        if CrisisType.SUICIDE_IDEATION in crisis_types:
            high_risk_patterns = [
                r"have a plan|know how|researched|decided",
                r"no hope|no reason|nothing left",
                r"failed everyone|burden|mistake"
            ]
            for pattern in high_risk_patterns:
                if re.search(pattern, message_lower):
                    return CrisisLevel.HIGH_RISK
        
        # Check emotion analysis severity
        if emotion_analysis.intensity == IntensityLevel.SEVERE:
            if emotion_analysis.crisis_indicators:
                return CrisisLevel.HIGH_RISK
            else:
                return CrisisLevel.MODERATE_RISK
        
        # Moderate risk for multiple crisis types or concerning patterns
        if len(crisis_types) > 1 or emotion_analysis.intensity == IntensityLevel.HIGH:
            return CrisisLevel.MODERATE_RISK
        
        # Mild concern for single crisis type or moderate intensity
        if crisis_types or emotion_analysis.intensity == IntensityLevel.MODERATE:
            return CrisisLevel.MILD_CONCERN
        
        return CrisisLevel.NO_CRISIS
    
    def _calculate_confidence(
        self, 
        message: str, 
        crisis_types: List[CrisisType],
        emotion_analysis: EmotionAnalysis
    ) -> float:
        """Calculate confidence in crisis assessment"""
        confidence = 0.5  # Base confidence
        
        # Higher confidence for direct crisis indicators
        if crisis_types:
            confidence += 0.2 * len(crisis_types)
        
        # Higher confidence for severe emotions
        if emotion_analysis.intensity == IntensityLevel.SEVERE:
            confidence += 0.2
        
        # Higher confidence for clear language patterns
        message_lower = message.lower()
        clear_indicators = [
            "want to die", "kill myself", "suicide", "can't go on",
            "end it all", "no hope", "better off dead"
        ]
        
        for indicator in clear_indicators:
            if indicator in message_lower:
                confidence += 0.1
                break
        
        # Higher confidence for emotional consistency
        if emotion_analysis.confidence > 0.7:
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _identify_risk_factors(self, message: str, emotion_analysis: EmotionAnalysis) -> List[str]:
        """Identify immediate risk factors"""
        risk_factors = []
        message_lower = message.lower()
        
        risk_indicators = {
            "isolation": ["alone", "no friends", "nobody", "isolated", "akela"],
            "hopelessness": ["no hope", "hopeless", "pointless", "meaningless"],
            "severe_distress": ["can't cope", "overwhelmed", "breaking point"],
            "impulsivity": ["right now", "immediately", "can't wait"],
            "substance_use": ["drunk", "high", "pills", "alcohol"],
            "recent_loss": ["died", "lost", "breakup", "failed", "rejected"],
            "access_to_means": ["pills", "rope", "bridge", "weapons"]
        }
        
        for factor, keywords in risk_indicators.items():
            if any(keyword in message_lower for keyword in keywords):
                risk_factors.append(factor.replace("_", " ").title())
        
        # Add emotion-based risk factors
        if emotion_analysis.intensity == IntensityLevel.SEVERE:
            risk_factors.append("Severe emotional distress")
        
        if emotion_analysis.crisis_indicators:
            risk_factors.append("Direct crisis indicators present")
        
        return risk_factors
    
    def _identify_protective_factors(self, message: str) -> List[str]:
        """Identify protective factors present"""
        protective_factors = []
        message_lower = message.lower()
        
        for factor in self.protective_indicators:
            if factor in message_lower:
                protective_factors.append(factor.title())
        
        return protective_factors
    
    def _generate_recommendations(self, crisis_level: CrisisLevel, crisis_types: List[CrisisType]) -> List[str]:
        """Generate specific recommendations based on crisis assessment"""
        if crisis_level in self.emergency_protocols:
            return self.emergency_protocols[crisis_level]["immediate_actions"]
        
        return [
            "Seek professional mental health support",
            "Contact crisis helpline if needed",
            "Reach out to trusted friends or family",
            "Use coping strategies and self-care"
        ]
    
    def _get_emergency_contacts(self, crisis_level: CrisisLevel) -> List[Dict[str, str]]:
        """Get appropriate emergency contacts based on crisis level"""
        contacts = []
        
        if crisis_level in [CrisisLevel.HIGH_RISK, CrisisLevel.IMMINENT_DANGER]:
            contacts.extend([
                {"name": "National Emergency", "number": "102", "type": "emergency"},
                {"name": "Vandrevala Foundation 24/7", "number": "1860-2662-345", "type": "crisis_hotline"},
                {"name": "AASRA Suicide Prevention", "number": "022-27546669", "type": "crisis_hotline"},
                {"name": "Sneha Suicide Prevention", "number": "044-24640050", "type": "crisis_hotline"}
            ])
        
        if crisis_level in [CrisisLevel.MODERATE_RISK, CrisisLevel.MILD_CONCERN]:
            contacts.extend([
                {"name": "iCALL Counseling", "number": "022-25521111", "type": "counseling"},
                {"name": "Fortis Stress Helpline", "number": "8376804102", "type": "support"}
            ])
        
        return contacts
    
    def _create_safety_plan(self, crisis_level: CrisisLevel, protective_factors: List[str]) -> List[str]:
        """Create personalized safety plan elements"""
        safety_plan = []
        
        if crisis_level in [CrisisLevel.HIGH_RISK, CrisisLevel.IMMINENT_DANGER]:
            safety_plan.extend([
                "Stay with trusted person - do not remain alone",
                "Remove any means of self-harm from immediate environment",
                "Have crisis hotline numbers readily available",
                "Create list of warning signs to watch for",
                "Identify safe spaces and people to contact"
            ])
        
        if crisis_level in [CrisisLevel.MODERATE_RISK, CrisisLevel.MILD_CONCERN]:
            safety_plan.extend([
                "Practice grounding techniques when distressed",
                "Maintain regular contact with support network",
                "Use healthy coping strategies daily",
                "Monitor mood and seek help if worsening"
            ])
        
        # Add protective factor-based elements
        if "family support" in [pf.lower() for pf in protective_factors]:
            safety_plan.append("Communicate regularly with supportive family members")
        
        if "therapy" in [pf.lower() for pf in protective_factors]:
            safety_plan.append("Maintain regular therapy appointments")
        
        return safety_plan
    
    def format_crisis_response(self, assessment: CrisisAssessment) -> str:
        """Format crisis response for immediate display"""
        
        if assessment.crisis_level == CrisisLevel.IMMINENT_DANGER:
            response = """
            🚨 **IMMEDIATE EMERGENCY - PLEASE GET HELP NOW** 🚨
            
            I'm very concerned about your safety right now. Please:
            
            **RIGHT NOW:**
            • Call 102 (Emergency) or go to nearest hospital
            • Call crisis hotline: 1860-2662-345 (Vandrevala Foundation)
            • Contact someone you trust immediately
            • Do not stay alone
            
            **Emergency Contacts:**
            """
            
            for contact in assessment.emergency_contacts:
                response += f"📞 {contact['name']}: {contact['number']}\n"
            
            response += "\n**Your life has value. Help is available. You are not alone.**"
            
        elif assessment.crisis_level == CrisisLevel.HIGH_RISK:
            response = """
            ⚠️ **I'm concerned about you - Let's get you help** ⚠️
            
            What you're experiencing sounds very difficult. Please consider:
            
            **Within 24 hours:**
            • Contact a mental health professional
            • Call crisis support: 1860-2662-345
            • Talk to someone you trust
            
            **Right now, you can:**
            • Use grounding techniques (5-4-3-2-1 method)
            • Stay with friends/family if possible
            • Remove anything that might harm you
            
            **Crisis Support:**
            """
            
            for contact in assessment.emergency_contacts[:3]:
                response += f"📞 {contact['name']}: {contact['number']}\n"
        
        elif assessment.crisis_level == CrisisLevel.MODERATE_RISK:
            response = """
            💙 **I hear you and I'm here to help** 💙
            
            It sounds like you're going through a really tough time. Let's work on getting you some support:
            
            **Consider reaching out to:**
            • A counselor or therapist
            • Trusted friend or family member
            • Support hotline for guidance
            
            **Some immediate strategies:**
            • Practice deep breathing
            • Try grounding exercises
            • Engage in a safe, comforting activity
            
            **Support Resources:**
            📞 iCALL: 022-25521111
            📞 Fortis Helpline: 8376804102
            """
        
        else:
            response = """
            💚 **Thank you for sharing - you're taking an important step** 💚
            
            It sounds like you're dealing with some challenges. Here are some ways to take care of yourself:
            
            • Connect with friends or family
            • Try relaxation techniques
            • Consider talking to a counselor
            • Use healthy coping strategies
            
            Remember: Asking for help is a sign of strength, not weakness.
            """
        
        return response