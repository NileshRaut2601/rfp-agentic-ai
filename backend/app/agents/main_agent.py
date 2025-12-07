from groq import Groq
import os
from dotenv import load_dotenv
import json

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


class MainAgent:
    """
    AI-powered summarization agent using Groq.
    Generates executive summaries, key insights, and critical requirements from RFP text.
    """

    def create_summary(self, text: str):
        """
        Uses Groq AI to create an intelligent summary of the RFP.
        Returns structured summary with key points, challenges, and timeline.
        """
        if not text or len(text.strip()) < 50:
            return {
                "summary_text": "Insufficient text for summarization",
                "key_points": [],
                "critical_requirements": [],
                "estimated_timeline": "Not determined",
                "complexity": "Unknown"
            }

        prompt = f"""
        You are an RFP Summary Expert. Read the following RFP text and create a comprehensive executive summary.

        Return ONLY valid JSON with this exact structure:
        {{
            "summary_text": "Brief 2-3 sentence overview of the RFP",
            "key_points": ["point1", "point2", "point3"],
            "critical_requirements": ["requirement1", "requirement2"],
            "estimated_timeline": "timeframe in months/weeks",
            "complexity": "Low/Medium/High",
            "business_opportunity": "Brief description of why this RFP is important"
        }}

        RFP TEXT:
        {text[:8000]}
        """

        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=800,
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
        except json.JSONDecodeError:
            return {
                "summary_text": text[:300] + "..." if len(text) > 300 else text,
                "key_points": ["AI parsing failed"],
                "critical_requirements": [],
                "estimated_timeline": "Unknown",
                "complexity": "Unknown",
                "error": "Failed to parse AI response"
            }
        except Exception as e:
            return {
                "summary_text": text[:300] + "..." if len(text) > 300 else text,
                "key_points": ["AI summarization failed"],
                "critical_requirements": [],
                "estimated_timeline": "Unknown",
                "complexity": "Unknown",
                "error": str(e)
            }
