"""Desinstala lo que el sitio no usa: tienda, ventas, inventario, contabilidad, pagos, mass mailing.

El sitio solo publica páginas y blog; la venta vivirá en otro proyecto. Se corre con
`odoo shell -d <db> < tools/quitar_tienda.py` con el sitio detenido. Aborta sin cambios si hay
documentos (pedidos, asientos, movimientos, pagos, envíos de correo) o si la desinstalación
arrastraría un módulo fuera de la lista. Los "bad query" del log al desinstalar son normales.
"""

QUITAR = {
    # Tienda
    "website_sale", "website_sale_comparison", "website_sale_comparison_wishlist",
    "website_sale_mass_mailing", "website_sale_stock", "website_sale_stock_wishlist",
    "website_sale_wishlist", "spreadsheet_dashboard_website_sale",
    # Ventas
    "sale", "sale_edi_ubl", "sale_sms", "sale_stock", "spreadsheet_dashboard_sale",
    "sales_team", "mass_mailing_sale",
    # Inventario y envíos
    "stock", "stock_account", "stock_delivery", "stock_sms", "spreadsheet_dashboard_stock_account",
    "barcodes", "barcodes_gs1_nomenclature", "delivery",
    # Pagos y contabilidad
    "payment", "payment_custom", "website_payment", "account_payment", "onboarding",
    "account", "account_add_gln", "account_edi_ubl_cii", "l10n_mx", "snailmail_account",
    "spreadsheet_account", "spreadsheet_dashboard_account", "analytic",
    # Catálogo
    "product", "uom",
    # Hojas de cálculo
    "spreadsheet", "spreadsheet_dashboard",
    # Mass mailing y enlaces
    "mass_mailing", "mass_mailing_themes", "website_mass_mailing", "link_tracker", "website_links",
    # Calificaciones
    "rating", "portal_rating",
}

# Documentos que no deben existir para desinstalar sin perder información.
DOCUMENTOS = ["sale.order", "account.move", "stock.picking", "payment.transaction", "mailing.mailing"]

Module = env["ir.module.module"]
mods = Module.search([("name", "in", sorted(QUITAR)), ("state", "=", "installed")])
if not mods:
    print("Estado: nada que desinstalar")
else:
    con_datos = {m: env[m].sudo().with_context(active_test=False).search_count([])
                 for m in DOCUMENTOS if m in env}
    con_datos = {m: n for m, n in con_datos.items() if n}
    fuera = (mods | mods.downstream_dependencies()).filtered(lambda m: m.name not in QUITAR)
    if con_datos:
        print("Estado: ABORTO, hay documentos:", con_datos)
    elif fuera:
        print("Estado: ABORTO, arrastraría módulos fuera de la lista:", sorted(fuera.mapped("name")))
    else:
        print("Desinstalando %d módulos: %s" % (len(mods), " ".join(sorted(mods.mapped("name")))))
        mods.button_immediate_uninstall()
        env.cr.commit()
        quedan = Module.search([("name", "in", sorted(QUITAR)), ("state", "!=", "uninstalled")])
        print("Estado: quedan %d de la lista %s; instalados en total %d" % (
            len(quedan), sorted(quedan.mapped("name")),
            Module.search_count([("state", "=", "installed")])))
