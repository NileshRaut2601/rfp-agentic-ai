from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

class SalesAgent:
    """
    AI-powered Sales Agent using Groq (FREE)
    Extracts scope items, recommends SKUs, and generates pricing.
    """

    def extract_scope(self, rfp_text: str):
        """
        Uses Llama 3.1 (8B) to read the RFP and extract structured scope.
        """

        prompt = f"""
        Read the following RFP text and extract key scope items.
        Return ONLY a JSON array of objects.
        
        Example format:
        [
          {{
            "item_id": 1,
            "description": "Web application development",
            "category": "Software Development"
          }},
          {{
            "item_id": 2,
            "description": "Cloud hosting on AWS",
            "category": "Cloud Services"
          }}
        ]

        RFP TEXT:
        {rfp_text[:6000]}
        """

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800,
        )

        try:
            import json
            return json.loads(response.choices[0].message.content)
        except:
            return [{"error": "AI parsing failed", "raw": response.choices[0].message.content}]

    def recommend_products(self, scope_items):
        """
        Very simple dynamic SKU mapping using AI.
        """

        recommendations = []

        for i, item in enumerate(scope_items, start=1):
            prompt = f"""
            Recommend the 3 best product SKUs for this scope item:

            Scope Item:
            {item}

            Return ONLY JSON like:
            {{
              "top_3_products": [
                {{"sku": "SKU-123", "spec_match": 92}},
                {{"sku": "SKU-456", "spec_match": 85}},
                {{"sku": "SKU-789", "spec_match": 78}}
              ],
              "best_product": {{"sku": "SKU-123", "spec_match": 92}}
            }}
            """

            res = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
            )

            try:
                import json
                data = json.loads(res.choices[0].message.content)
            except:
                data = {"error": "AI SKU parsing failed"}

            recommendations.append({
                "rfp_item": item,
                **data
            })

        return recommendations

    def generate_pricing(self, recommendations):
        """
        Simple formula-based pricing:
        - Best SKU = choose best_product
        - unit_price = AI decides or default = 50
        """

        pricing = []

        for rec in recommendations:
            best = rec.get("best_product", {})
            sku = best.get("sku", "UNKNOWN-SKU")

            line_item = {
                "sku": sku,
                "qty": 1,
                "unit_price": 50,  # static for now
                "line_total": 50
            }

            pricing.append(line_item)

        total_material_price = sum(p["line_total"] for p in pricing)

        return pricing, total_material_price
