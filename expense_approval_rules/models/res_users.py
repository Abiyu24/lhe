from odoo import fields, models

class ResUsers(models.Model):
    _inherit = 'res.users'

    expense_approval_role = fields.Selection([
        ('team_approver', 'Team Approver'),
        ('all_approver', 'All Approver'),
        ('expense_manager', 'Expense Manager'),
    ], string='Expense Approval Role', default=False)

    expense_approval_rule_ids = fields.One2many(
        'expense.approval.rule', 'user_id', string='Expense Approval Rules'
    )

    def write(self, vals):
        res = super().write(vals)
        if 'expense_approval_role' in vals:
            self._sync_expense_groups()
        return res

    def _sync_expense_groups(self):
        group_map = {
            'team_approver': self.env.ref('hr_expense.group_hr_expense_team_approver'),
            'all_approver': self.env.ref('hr_expense.group_hr_expense_user'),
            'expense_manager': self.env.ref('hr_expense.group_hr_expense_manager'),
        }
        for user in self:
            role = user.expense_approval_role
            groups = group_map.get(role, False)
            if groups:
                user.groups_id = [(6, 0, [groups.id])]
            else:
                user.groups_id = [(5,)]  # Clear groups if no role