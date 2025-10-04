from odoo import models, fields, api

class CopyRulesWizard(models.TransientModel):
    _name = 'expense.copy.rules.wizard'
    _description = 'Copy Expense Approval Rules'

    user_id = fields.Many2one('res.users', string='Target User', required=True)
    company_id = fields.Many2one('res.company', string='Company', required=True)
    markup_percentage = fields.Float(string='Markup Max Expenses Amount', default=100.0)

    def action_copy_rules(self):
        source_user_id = self.env.context.get('active_id')
        source_rules = self.env['expense.approval.rule'].search([('user_id', '=', source_user_id), ('company_id', '=', self.company_id.id)])
        for rule in source_rules:
            rule.copy({
                'user_id': self.user_id.id,
                'max_amount': rule.max_amount * (1 + self.markup_percentage / 100),
                'max_monthly': rule.max_monthly * (1 + self.markup_percentage / 100),
                'max_quarterly': rule.max_quarterly * (1 + self.markup_percentage / 100),
                'max_yearly': rule.max_yearly * (1 + self.markup_percentage / 100),
            })
        return {'type': 'ir.actions.act_window_close'}