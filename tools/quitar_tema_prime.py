"""Quita Theme Prime del sitio y desinstala theme_prime y droggol_theme_common.

Correr con `odoo shell` DESPUÉS de actualizar pdev_website a 19.0.1.1.0 (que ya no
depende del tema y trae su propio encabezado y pie):

    odoo shell -c /tmp/odoo-runtime.conf -d <base> --no-http < tools/quitar_tema_prime.py

Al quitar un tema Odoo reinicia la configuración de estilo; por eso se vuelven a
aplicar paleta, tipografía, plantillas nativas y opciones del encabezado.
"""
from odoo.addons.pdev_website.hooks import (
    apply_style_values,
    load_content_translations,
    setup_header_options,
)

website = env["website"].search([], limit=1)
theme = env["ir.module.module"].search([("name", "=", "theme_prime")])
print("Tema actual:", website.theme_id.name or "(ninguno)")
if website.theme_id:
    theme.with_context(website_id=website.id)._theme_remove(website)
apply_style_values(env)
setup_header_options(env)
env.cr.commit()

modules = env["ir.module.module"].search(
    [("name", "in", ["theme_prime", "droggol_theme_common"]), ("state", "=", "installed")]
)
print("Desinstalando:", modules.mapped("name"))
modules.button_immediate_uninstall()
env.cr.commit()

load_content_translations(env)
env.cr.commit()
print("Estado:", [(m.name, m.state) for m in env["ir.module.module"].search(
    [("name", "in", ["theme_prime", "droggol_theme_common", "pdev_website", "pdev_blog"])])])
