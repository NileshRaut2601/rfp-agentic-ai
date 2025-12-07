# backend/app/agents/pricing_agent.py

from groq import Groq
import os
from dotenv import load_dotenv
import json
import re

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


class PricingAgent:
    """
    AI-powered pricing agent using Groq.
    Estimates cost, hours, manpower, effort levels based on scope items.
    """

    # --------------------------------------------------------
    # 1. MAIN PRICING FUNCTION
    # --------------------------------------------------------
    def calculate_pricing(self, scope_items):
        if not scope_items:
            return {
                "currency": "INR",
                "total_cost": 0,
                "breakdown": [],
                "message": "No scope provided, pricing unavailable."
            }

        # Prepare prompt for Groq
        prompt = f"""
        You are a Pricing Analyst. Estimate realistic pricing for the following RFP scope items.

        For EACH scope item, provide:
        - estimated_effort_hours
        - skill_required (e.g., frontend dev, backend dev, cloud engineer)
        - complexity_level (Low/Medium/High)
        - cost_in_INR

        Then summarize:
        - total_cost
        - discount (0–10%)
        - final_price_after_discount

        Return ONLY JSON in this format (NO markdown, NO code blocks):
        {{
            "items": [
                {{
                    "description": "...",
                    "complexity": "Medium",
                    "effort_hours": 40,
                    "skill": "Backend Developer",
                    "cost": 20000
                }}
            ],
            "total_cost": 50000,
            "discount": 0.05,
            "final_price": 47500
        }}

        Scope Items:
        {json.dumps(scope_items, indent=2)}
        """

        # Call Groq API
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=700,
        )

        output = response.choices[0].message.content

        # Parse JSON safely - remove markdown code blocks if present
        try:
            # Remove markdown code blocks if wrapped
            clean_output = output
            if "```json" in clean_output:
                clean_output = clean_output.split("```json")[1].split("```")[0].strip()
            elif "```" in clean_output:
                clean_output = clean_output.split("```")[1].split("```")[0].strip()
            
            pricing_data = json.loads(clean_output)
            return pricing_data
        except json.JSONDecodeError as e:
            # Fallback: try to extract JSON manually
            try:
                json_match = re.search(r'\{.*\}', output, re.DOTALL)
                if json_match:
                    pricing_data = json.loads(json_match.group())
                    return pricing_data
            except:
                pass
            
            return {
                "error": "AI pricing parsing failed",
                "raw_output": output
            }
