# backend/app/agents/technical_agent.py

from groq import Groq
import os
from dotenv import load_dotenv
import json
import re

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

class TechnicalAgent:
    """
    AI-powered technical agent using Groq.
    Extracts scope, modules, architecture, and tech stack.
    """

    # --------------------------------------------------------
    # 1. Technical Scope Extraction
    # --------------------------------------------------------
    def extract_scope(self, text: str):
        if not text:
            return ["No scope extracted"]

        prompt = f"""
        You are a Technical Analyst. Read the following RFP text and extract TECHNICAL SCOPE ITEMS only.

        Return ONLY a JSON array of strings (NO markdown code blocks).

        Example:
        [
            "Develop web portal with role-based access",
            "Integrate payment gateway",
            "Provide admin dashboard and reporting system"
        ]

        RFP TEXT:
        {text[:6000]}
        """

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
        )

        try:
            output = response.choices[0].message.content
            
            # Clean markdown code blocks if present
            if "```json" in output:
                output = output.split("```json")[1].split("```")[0].strip()
            elif "```" in output:
                output = output.split("```")[1].split("```")[0].strip()
            
            result = json.loads(output)
            return result if isinstance(result, list) else [str(result)]
        except json.JSONDecodeError:
            # Try regex extraction as fallback
            try:
                json_match = re.search(r'\[.*\]', response.choices[0].message.content, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            except:
                pass
            
            return ["AI scope extraction failed", response.choices[0].message.content]


    # --------------------------------------------------------
    # 2. Technical Requirement Analysis
    # --------------------------------------------------------
    def analyze_technical_requirements(self, text: str):
        """
        Returns structured technical analysis:
        - modules
        - architecture
        - functional requirements
        - tech stack suggestions
        """

        prompt = f"""
        You are an expert Technical Architect. Read the RFP text and extract the following:

        Return ONLY JSON (NO markdown code blocks):
        {{
            "modules": ["module1", "module2"],
            "architecture": "Suggested system architecture",
            "functional_requirements": ["req1", "req2"],
            "recommended_tech_stack": ["tech1", "tech2"]
        }}

        RFP TEXT:
        {text[:6000]}
        """

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800,
        )

        try:
            output = response.choices[0].message.content
            
            # Clean markdown code blocks if present
            if "```json" in output:
                output = output.split("```json")[1].split("```")[0].strip()
            elif "```" in output:
                output = output.split("```")[1].split("```")[0].strip()
            
            return json.loads(output)
        except json.JSONDecodeError:
            # Try regex extraction as fallback
            try:
                json_match = re.search(r'\{.*\}', response.choices[0].message.content, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            except:
                pass
            
            return {
                "error": "AI parsing failed",
                "raw_output": response.choices[0].message.content
            }
