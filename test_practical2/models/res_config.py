from odoo import models, fields

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    sale_max_discount_pct = fields.Float(
        string='Maximum Allowed Discount (%)',
        config_parameter='sale_discount_approval.max_discount_pct',
        digits=(5, 2),
        default=0.0,
    )