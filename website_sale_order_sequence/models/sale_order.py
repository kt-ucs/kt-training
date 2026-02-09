from odoo import api, models,_

class SaleOrder(models.Model):
    _inherit = "sale.order"

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("name") or vals["name"] == "New":
                sequence_code = "sale.order"  # default

                website_id = vals.get("website_id")
                if website_id:
                    website = self.env["website"].browse(website_id)
                    if website.sale_order_sequence_id:
                        vals["name"] = website.sale_order_sequence_id.next_by_id()
                        continue
                vals["name"] = self.env["ir.sequence"].next_by_code(sequence_code)
        return super().create(vals_list)

