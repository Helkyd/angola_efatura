import frappe


def execute():
    """O NIF do cliente passa a ser só o Tax ID: passa o valor de nif_angola para lá e apaga o campo."""
    if frappe.db.has_column("Books Party", "nif_angola"):
        frappe.db.sql(
            """
            UPDATE `tabBooks Party`
            SET tax_id = nif_angola
            WHERE (tax_id IS NULL OR tax_id = '')
              AND nif_angola IS NOT NULL AND nif_angola != ''
            """
        )

    if frappe.db.exists("Custom Field", "Books Party-nif_angola"):
        frappe.delete_doc("Custom Field", "Books Party-nif_angola", force=True)
