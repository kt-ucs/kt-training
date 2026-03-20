from odoo import models, fields


class SaleApprovalRefuseWizard(models.TransientModel):
    _name = 'sale.approval.refuse.wizard'
    _description = 'Sale Approval Refuse Wizard'

    order_id = fields.Many2one('sale.order', string='Sale Order', required=True)
    approval_level = fields.Char(string='Approval Level')
    reason = fields.Text(string='Reason for Refusal', required=True)

    def action_confirm_refuse(self):
        self.ensure_one()
        self.order_id._do_refuse(self.approval_level, self.reason)
        return {'type': 'ir.actions.act_window_close'}