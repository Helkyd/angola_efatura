"""Séries provisórias, até a AGT atribuir as séries reais (pedidas pelo portal ou por API).

Formato do nome da série: <código><ano>-, por exemplo FT2026- (as facturas ficam FT2026-00001).
O Books não aceita "/", "." nem "#" no nome de uma série, por isso o número fiscal "FT 2026/1"
tem de ser composto à parte (nome da série e contador).
"""

import frappe
from frappe.utils import getdate, nowdate

# (código, descrição, tipo de documento no Books, campo de "Books Defaults" que a usa por defeito)
SERIES_PROVISORIAS = (
    ("FT", "Facturas", "SalesInvoice", "sales_invoice_number_series"),
    ("NC", "Notas de Crédito", "SalesInvoice", None),
    ("PP", "Proformas", "SalesQuote", "sales_quote_number_series"),
    ("FF", "Compras", "PurchaseInvoice", "purchase_invoice_number_series"),
    ("RC", "Recibos de Venda", "Payment", "payment_number_series"),
    ("RCC", "Recibos de Compra", "Payment", None),
    ("JV", "Contabilidade", "JournalEntry", "journal_entry_number_series"),
)
DIGITOS_DA_SERIE = 5
PRIMEIRO_NUMERO = 1


def prefixo_da_serie(codigo, ano):
    return f"{codigo}{ano}-"


def garantir_series_provisorias(ano=None):
    """Cria as séries que faltam. Devolve {campo de Books Defaults: nome da série} para as que são por defeito."""
    ano = ano or getdate(nowdate()).year
    por_defeito = {}

    for codigo, _descricao, tipo, campo in SERIES_PROVISORIAS:
        nome = prefixo_da_serie(codigo, ano)
        if not frappe.db.exists("Books Number Series", nome):
            serie = frappe.get_doc(
                {
                    "doctype": "Books Number Series",
                    "name": nome,
                    "reference_type": tipo,
                    "start": PRIMEIRO_NUMERO,
                    "pad_zeros": DIGITOS_DA_SERIE,
                }
            )
            serie.flags.ignore_permissions = True
            serie.insert()
        if campo:
            por_defeito[campo] = nome

    return por_defeito


def aplicar_series_nos_defaults(doc, method=None):
    """Durante o setup, os Defaults passam a usar as séries provisórias em vez de SINV-, PINV-, etc."""
    if not frappe.flags.get("metagest_em_setup"):
        return
    for campo, nome in garantir_series_provisorias().items():
        doc.set(campo, nome)
