# -*- coding: utf-8 -*-
"""Sitio sin Theme Prime: encabezado y pie propios del módulo.

- Valores de estilo: plantillas de encabezado y pie nativas y sin opciones del tema.
- Traducción EN del pie nuevo.
- Homepage: si la vista genérica y la del sitio son idénticas, una actualización de
  website vacía las dos; la genérica queda como la de Odoo y la del sitio se marca
  como personalizada.
"""
import logging

from odoo import SUPERUSER_ID, api

from odoo.addons.pdev_website.hooks import HOMEPAGE_ARCH, load_content_translations, setup_header_options

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    env["website.assets"].make_scss_customization(
        "/website/static/src/scss/options/user_values.scss",
        {
            "header-template": "'default'",
            "footer-template": "'default'",
            "tp-back-to-top": "null",
            "btn-ripple": "null",
        },
    )

    for website in env["website"].search([]):
        Views = env["ir.ui.view"].with_context(active_test=False)
        generic = Views.search([("key", "=", "website.homepage"), ("website_id", "=", False)], limit=1)
        specific = Views.search([("key", "=", "website.homepage"), ("website_id", "=", website.id)], limit=1)
        if not generic or not specific:
            continue
        if generic.arch_db == specific.arch_db:
            generic.with_context(no_cow=True).write({"arch_db": HOMEPAGE_ARCH % ""})
            _logger.info("pdev_website: homepage genérica %s separada de la del sitio %s.", generic.id, specific.id)
        if not specific.arch_updated:
            specific.with_context(no_cow=True).write({"arch_updated": True})

    setup_header_options(env)
    load_content_translations(env)
