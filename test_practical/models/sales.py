from odoo import models, fields, api, _
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def action_split_by_category(self):

        self.ensure_one()

        if self.state not in ('draft', 'sent'):
            raise UserError(
                _("Only quotations (Draft / Sent) can be split. "
                  "Confirm the order first or reset it to draft.")
            )

        lines_by_category = {}
        for line in self.order_line:
            cat = line.product_category_type
            lines_by_category.setdefault(cat, self.env['sale.order.line'])
            lines_by_category[cat] |= line

        if len(lines_by_category) < 2:
            category_label = dict(
                self.env['sale.order.line']._fields['product_category_type'].selection
            ).get(list(lines_by_category.keys())[0], '')
            raise UserError(
                _("All lines belong to the same category (%s). "
                  "Nothing to split.", category_label)
            )

        new_orders = self.env['sale.order']

        for category, lines in lines_by_category.items():
            category_label = dict(
                self.env['sale.order.line']._fields['product_category_type'].selection
            ).get(category, category)

            new_so = self.copy({
                'origin': f"{self.name} (Split – {category_label})",
                'client_order_ref': self.client_order_ref,
                'order_line': [],
            })

            for line in lines:
                line.copy({'order_id': new_so.id})

            new_orders |= new_so

        self.action_cancel()

        return {
            'name': _('Split Orders'),
            'type': 'ir.actions.act_window',
            'res_model': 'sale.order',
            'view_mode': 'list,form',
            'domain': [('id', 'in', new_orders.ids)],
            'target': 'current',
            'context': dict(self.env.context),
        }
