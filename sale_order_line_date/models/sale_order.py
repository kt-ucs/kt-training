# © 2016 OdooMRP team
# © 2016 AvanzOSC
# © 2016 Serv. Tecnol. Avanzados - Pedro M. Baeza
# © 2016 ForgeFlow S.L. (https://forgeflow.com)
# Copyright 2017 Serpent Consulting Services Pvt. Ltd.
# Copyright 2018 Camptocamp SA
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)

from odoo import api, models, _, fields


class SaleOrder(models.Model):
    _inherit = "sale.order"

    @api.onchange("commitment_date")
    def _onchange_commitment_date(self):
        """Update empty commitment date order lines
        with commitment date from sale order"""
        result = super()._onchange_commitment_date() or {}
        if "warning" not in result:
            for line in self.order_line:
                if not line.commitment_date:
                    line.commitment_date = self.commitment_date
        return result


    max_commitment_date = fields.Datetime(string="Max Commitment Date", compute="_compute_max_commitment_date")
    def _compute_max_commitment_date(self):
        for so in self:
            if not so.order_line:
                so.max_commitment_date = False
                break
            
            order_lines = so.order_line.filtered(lambda sol:sol.display_type not in ['line_section','line_note'] and sol.delivery_dates)
            if not order_lines:
                so.max_commitment_date = False
                break
            
            max_delivery_date_line = max(order_lines, key=lambda l: l.delivery_dates)
            so.max_commitment_date = max_delivery_date_line.delivery_dates
            so.commitment_date = max_delivery_date_line.delivery_dates