{
    "name": "ProcureFlow Purchase",
    "version": "20.0.1.0",
    "summary": "Internal Purchase Requests and Approvals",
    "author": "Awadh Balhool",
    "category": "Purchases",
    "license": "LGPL-3",
    "depends": [
        "base",
        "mail",
        "hr",
        "product",
  
    ],
    "data": [
        "security/groups.xml",
        "security/ir.access.csv",
        "views/purchase_request_views.xml",
        "views/menus.xml",
        "data/sequence.xml",
        "wizard/rejection_wizard_views.xml"
       
    ],
    "installable": True,
    "application": True,
}
