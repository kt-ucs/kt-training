from odoo import models, fields


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    product_category_type = fields.Selection(
        selection=[
            ('readymade', 'Readymade Product'),
            ('kit', 'Kit Product'),
        ],
        string='Category',
        default='readymade',
        required=True,
    )