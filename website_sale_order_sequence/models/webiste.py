from odoo import models, fields

class Website(models.Model):
    _inherit = "website"

    sale_order_sequence_id = fields.Many2one(
        "ir.sequence", string="Sale Order Sequence",
        help="If set, sales orders from this website will use this sequence."
    )