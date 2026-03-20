{
    'name': 'Sale Discount Approval Workflow',
    'version': '19.0.1.0.0',
    'category': 'Sales',
    'summary': 'Three-level sequential approval workflow when discount exceeds threshold',
    'depends': ['sale_management', 'mail'],
    'data': [
        'security/security_groups.xml',
        'security/ir.model.access.csv',
        'data/mail_template.xml',
        'views/res_config.xml',
        'views/sale_order_view.xml',
    ],
    'installable': True,
    'license': 'LGPL-3',
}