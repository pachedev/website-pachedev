# -*- coding: utf-8 -*-
"""Legal pages.

El módulo `account` registra un controlador para `/terms` que sombrea
cualquier `website.page` con esa URL: con `terms_type = html` renderiza los
términos por defecto de Odoo (con otro estilo). Sobrescribimos ese controlador
para servir nuestra propia página `pdev_website.page_terminos`, manteniendo la
URL `/terms` y el estilo del resto de páginas legales (/cookies, /privacy-policy).

Si `account` no está instalado, no hay controlador que sombree y la
`website.page` /terms se sirve normalmente.
"""
from odoo import http
from odoo.http import request

try:
    from odoo.addons.account.controllers.terms import TermsController
except ImportError:  # account no instalado: la website.page /terms sirve sola
    TermsController = None


if TermsController is not None:

    class PdevTermsController(TermsController):

        @http.route()
        def terms_conditions(self, **kwargs):
            return request.render("pdev_website.page_terminos", {})


class PdevLegacyLegalController(http.Controller):
    """Canonicaliza las páginas legales genéricas que crea Odoo al iniciar."""

    @http.route("/privacy", type="http", auth="public", website=True, sitemap=False)
    def legacy_privacy(self, **kwargs):
        return request.redirect("/privacy-policy", code=301)
