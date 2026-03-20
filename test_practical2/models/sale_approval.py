from odoo import models, fields


class SaleApprovalLog(models.Model):
    _name = 'sale.approval.log'
    _description = 'Sale Order Approval Log'
    _order = 'action_date asc'

    order_id = fields.Many2one(
        'sale.order',
        string='Sale Order',
        required=True,
        ondelete='cascade',
    )
    approval_level = fields.Selection(
        selection=[
            ('level_1', 'Level 1'),
            ('level_2', 'Level 2'),
            ('level_3', 'Level 3'),
        ],
        string='Approval Level',
        required=True,
    )
    user_id = fields.Many2one('res.users', string='Actioned By', required=True)
    action = fields.Selection(
        selection=[
            ('approved', 'Approved'),
            ('refused', 'Refused'),
            ('requested', 'Approval Requested'),
        ],
        string='Action',
        required=True,
    )
    action_date = fields.Datetime(
        string='Date & Time',
        required=True,
        default=fields.Datetime.now,
    )
    note = fields.Text(string='Note / Reason')