from odoo import api, fields, models
from odoo import http
from odoo.http import request

# class ResPartner(models.Model):
#     _inherit = 'res.partner'

#     @api.model
#     def create(self, vals):
#         partner = super().create(vals)
#         website_name = False
#         # 1. If created from CRM Lead (lead → partner convert)
#         if (
#             self.env.context.get("active_model") == "crm.lead" 
#             and self.env.context.get("active_id")
#         ):
#             lead = self.env["crm.lead"].browse(self.env.context["active_id"])
#             if lead and lead.website_name:
#                 website_name = lead.website_name

#         # 2. If created directly from Website form
#         if not website_name and request and hasattr(request, "website") and request.website:
#             website_name = request.website.name

#         # 3. Assign Tag (if website_name available)
#         if website_name:
#             tag = self.env["res.partner.category"].search([("name", "=", website_name)], limit=1)
#             if not tag:
#                 tag = self.env["res.partner.category"].create({"name": website_name})
#             partner.category_id = [(4, tag.id)]
#         return partner

class ResPartner(models.Model):
    _inherit = "res.partner"

    @api.model
    def create(self, vals):
        website_name = False

        # From CRM lead
        if self.env.context.get("active_model") == "crm.lead":
            lead = self.env["crm.lead"].browse(self.env.context.get("active_id"))
            website_name = lead.website_name

        # From website context
        if not website_name:
            website_id = self.env.context.get("website_id")
            if website_id:
                website_name = self.env["website"].browse(website_id).name

        partner = super().create(vals)

        if website_name:
            tag = self.env["res.partner.category"].search(
                [("name", "=", website_name)], limit=1
            )
            if not tag:
                tag = self.env["res.partner.category"].create({"name": website_name})

            partner.category_id = [(4, tag.id)]

        return partner



# class CrmLead(models.Model):
#     _inherit = "crm.lead"

#     website_name = fields.Char("Website Name")

#     @api.model
#     def create(self, vals):
#         lead = super().create(vals)
#         # If created from website
#         if request and hasattr(request, "website") and request.website:
#             lead.website_name = request.website.name

#         return lead
class CrmLead(models.Model):
    _inherit = "crm.lead"

    website_name = fields.Char()

    @api.model
    def create(self, vals):
        website_id = self.env.context.get("website_id")
        if website_id and not vals.get("website_name"):
            website = self.env["website"].browse(website_id)
            vals["website_name"] = website.name
        return super().create(vals)
