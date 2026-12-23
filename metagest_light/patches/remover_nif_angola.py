import frappe


def execute():
    """O NIF do cliente passa a ser só o Tax ID: passa o valor de nif_angola para lá e apaga o campo."""
    if frappe.db.has_column("Books Party", "nif_angola"):
        conflitos = frappe.db.sql(
            """
            SELECT name, tax_id, nif_angola FROM `tabBooks Party`
            WHERE tax_id IS NOT NULL AND tax_id != ''
              AND nif_angola IS NOT NULL AND nif_angola != ''
              AND tax_id != nif_angola
            """,
            as_dict=True,
        )
        if conflitos:
            frappe.log_error(
                title="remover_nif_angola: Tax ID e NIF diferentes (mantido o Tax ID)",
                message="\n".join(f"{c.name}: tax_id={c.tax_id} nif_angola={c.nif_angola}" for c in conflitos),
            )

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
