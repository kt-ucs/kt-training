# {
#     "name": "AI Product Description",
#     "version": "19.0.1.0.0",
#     "depends": ["product"],
#     "data": ['views/product_views.xml'],
#     "installable": True,
# }
{
    'name': 'Sale Order Split by Category',
    'version': '19.0.1.0.0',
    'category': 'Sales',
    'summary': 'Split Sale Orders by Product Category (Readymade / Kit)',
    'description': """
        Adds a Category field on each Sale Order Line and Split button on the Sale Order
    """,
    'depends': ['sale_management'],
    'data': [
        # 'security/ir.model.access.csv',
        'views/sales.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}