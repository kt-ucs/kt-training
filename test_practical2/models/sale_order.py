from odoo import models, fields, api, _
from odoo.exceptions import UserError, AccessError

LEVEL_GROUP_XML_ID = {
    'level_1': 'test_practical2.group_sale_approval_level1',
    'level_2': 'test_practical2.group_sale_approval_level2',
    'level_3': 'test_practical2.group_sale_approval_level3',
}
LEVEL_LABEL = {'level_1': 'Level 1', 'level_2': 'Level 2', 'level_3': 'Level 3'}
LEVEL_TEMPLATE_XML_ID = {
    'level_1': 'sale_discount_approval.mail_template_approval_level1',
    'level_2': 'sale_discount_approval.mail_template_approval_level2',
    'level_3': 'sale_discount_approval.mail_template_approval_level3',
}


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    approval_state = fields.Selection([
        ('none', 'No Approval Required'),
        ('pending_l1', 'Pending Level 1'),
        ('pending_l2', 'Pending Level 2'),
        ('pending_l3', 'Pending Level 3'),
        ('approved', 'Fully Approved'),
        ('refused', 'Refused'),
    ], string='Approval Status', default='none', copy=False, tracking=True)

    approval_log_ids = fields.One2many('sale.approval.log', 'order_id', string='Approval Log', copy=False)
    approval_log_count = fields.Integer(compute='_compute_approval_log_count')

    max_line_discount = fields.Float(compute='_compute_max_line_discount', store=True)

    @api.depends('order_line.discount')
    def _compute_max_line_discount(self):
        for order in self:
            discounts = order.order_line.mapped('discount')
            order.max_line_discount = max(discounts) if discounts else 0.0

    @api.depends('approval_log_ids')
    def _compute_approval_log_count(self):
        for order in self:
            order.approval_log_count = len(order.approval_log_ids)

    def _get_max_discount_threshold(self):
        param = self.env['ir.config_parameter'].sudo().get_param(
            'sale_discount_approval.max_discount_pct', default='0')
        try:
            return float(param)
        except (ValueError, TypeError):
            return 0.0

    def _needs_approval(self):
        threshold = self._get_max_discount_threshold()
        return threshold > 0 and self.max_line_discount > threshold

    def _get_level_approvers(self, level):
        group = self.env.ref(LEVEL_GROUP_XML_ID[level], raise_if_not_found=False)
        return group.users if group else self.env['res.users']

    def _send_approval_email(self, level):
        template = self.env.ref(LEVEL_TEMPLATE_XML_ID[level], raise_if_not_found=False)
        if not template:
            return
        for approver in self._get_level_approvers(level):
            template.with_context(approver_name=approver.name).send_mail(
                self.id, email_values={'email_to': approver.email}, force_send=True)

    def _log_approval_action(self, level, action, note=''):
        self.env['sale.approval.log'].create({
            'order_id': self.id,
            'approval_level': level,
            'user_id': self.env.uid,
            'action': action,
            'action_date': fields.Datetime.now(),
            'note': note,
        })

    def _check_approver_access(self, level):
        if not self.env.user.has_group(LEVEL_GROUP_XML_ID[level]):
            raise AccessError(_("You are not a member of the %s approval group.", LEVEL_LABEL[level]))

    def action_confirm(self):
        for order in self:
            if not self._context.get('skip_discount_check'):
                if order._needs_approval() and order.approval_state != 'approved':
                    order._start_approval_workflow()
                    return True
        return super().action_confirm()

    def _start_approval_workflow(self):
        self.ensure_one()
        self.approval_state = 'pending_l1'
        self._log_approval_action('level_1', 'requested',
            note=_('Workflow triggered. Max discount: %.2f%%') % self.max_line_discount)
        self._send_approval_email('level_1')

    def action_approve(self):
        self.ensure_one()
        level_map = {'pending_l1': 'level_1', 'pending_l2': 'level_2', 'pending_l3': 'level_3'}
        current_level = level_map.get(self.approval_state)
        if not current_level:
            raise UserError(_("This order is not pending any approval."))
        self._check_approver_access(current_level)
        self._log_approval_action(current_level, 'approved')

        next_state_map = {
            'level_1': ('pending_l2', 'level_2'),
            'level_2': ('pending_l3', 'level_3'),
            'level_3': ('approved', None),
        }
        next_state, next_level = next_state_map[current_level]
        self.approval_state = next_state

        if next_level:
            self._log_approval_action(next_level, 'requested',
                note=_('Escalated from %s') % LEVEL_LABEL[current_level])
            self._send_approval_email(next_level)
        else:
            self.with_context(skip_discount_check=True).action_confirm()

    def action_refuse(self):
        self.ensure_one()
        level_map = {'pending_l1': 'level_1', 'pending_l2': 'level_2', 'pending_l3': 'level_3'}
        current_level = level_map.get(self.approval_state)
        if not current_level:
            raise UserError(_("This order is not pending any approval."))
        self._check_approver_access(current_level)
        return {
            'name': _('Refuse Approval'),
            'type': 'ir.actions.act_window',
            'res_model': 'sale.approval.refuse.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_order_id': self.id, 'default_approval_level': current_level},
        }

    def _do_refuse(self, level, reason=''):
        self._log_approval_action(level, 'refused', note=reason)
        self.approval_state = 'refused'
        self.action_cancel()
        self.action_draft()