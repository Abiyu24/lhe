{
    'name': 'Expense Approval Rules',
    'version': '1.0',
    'depends': ['hr_expense', 'product'],
    'data': [
        #'security/expense_security.xml',
        'security/ir.model.access.csv',
        'wizards/copy_rules_wizard.xml',
        'views/expense_approval_views.xml',
        'views/res_users_views.xml',
        'wizards/copy_rules_wizard.xml',
        
        'data/expense_approval_data.xml',
    ],
    'installable': True,
    'application': True,
}
