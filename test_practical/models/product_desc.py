import requests
from odoo import models, fields, api

class ProductTemplate(models.Model):
    _inherit = "product.template"

    ai_description = fields.Text(string="AI Description")

    def action_generate_ai_description(self):
        for record in self:
            prompt = f"Write a professional product description for {record.name}"

            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "gemma:2b",
                    "prompt": prompt,
                    "stream": False
                }
            )

            data = response.json()

            record.ai_description = data.get("response")