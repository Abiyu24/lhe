from odoo import models,fields, api, _
from odoo.exceptions import UserError
from datetime import datetime
from dateutil.relativedelta import relativedelta

class ExpenseApprovalRule(models.Model):
    _name = 'expense.approval.rule'
    _description = 'Expense Approval Rule'

    user_id = fields.Many2one('res.users', string='User', required=True)
    company_id = fields.Many2one('res.company', string='Company', required=True)
    category_id = fields.Many2one('product.category', string='Expense Category')
    max_amount = fields.Float(string='Max. Expense Amount')
    max_monthly = fields.Float(string='Max. Monthly Amount')
    max_quarterly = fields.Float(string='Max. Quarterly Amount')
    max_yearly = fields.Float(string='Max. Yearly Amount')

class ExpenseSheet(models.Model):
    _inherit = 'hr.expense.sheet'

    def action_submit_sheet(self):
        for sheet in self:
            if not self._check_approval_rules(sheet):
                raise UserError(_('Expense report does not meet approval rules. Please transfer to a higher-level approver.'))
        return super().action_submit_sheet()

    def _check_approval_rules(self, sheet):
        user = self.env.user
        if user.expense_approval_role == 'expense_manager':
            return True  # Managers approve all
        rules = self.env['expense.approval.rule'].search([('user_id', '=', user.id), ('company_id', '=', sheet.company_id.id)])
        for expense in sheet.expense_line_ids:
            for rule in rules:
                # Category check
                if rule.category_id and expense.product_id.categ_id != rule.category_id and expense.total_amount > 30:
                    return False
                # Amount check
                if rule.max_amount and expense.total_amount > rule.max_amount:
                    return False
                # Periodic checks
                if rule.max_monthly:
                    monthly_sum = self._get_periodic_sum(user, 'month')
                    if monthly_sum + expense.total_amount > rule.max_monthly:
                        return False
                if rule.max_quarterly:
                    quarterly_sum = self._get_periodic_sum(user, 'quarter')
                    if quarterly_sum + expense.total_amount > rule.max_quarterly:
                        return False
                if rule.max_yearly:
                    yearly_sum = self._get_periodic_sum(user, 'year')
                    if yearly_sum + expense.total_amount > rule.max_yearly:
                        return False
        return True

    def _get_periodic_sum(self, user, period):
        domain = [('user_id', '=', user.id), ('state', '=', 'done')]
        today = datetime.today()
        if period == 'month':
            start = today.replace(day=1)
        elif period == 'quarter':
            start = today - relativedelta(months=3)
        else:  # year
            start = today.replace(month=1, day=1)
        domain.append(('date', '>=', start))
        return sum(self.env['hr.expense'].search(domain).mapped('total_amount'))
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