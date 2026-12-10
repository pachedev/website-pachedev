# -*- coding: utf-8 -*-
"""Compatibilidad de assets del Website Builder en Odoo 20.

Odoo 20 guarda las rutas de los bundles sin una barra inicial. El builder
genera las personalizaciones con una barra en ``ir.asset.target``; tras quitar
un tema, el resolvedor no encuentra el archivo base y deja todo el sitio en
error 500. Normalizamos el target recién creado para que sea resoluble tanto
con el tema como sin él.
"""
from odoo import api, models


class WebsiteAssets(models.AbstractModel):
    _inherit = "website.assets"

    @api.model
    def save_asset(self, url, bundle, content, file_type):
        result = super().save_asset(url, bundle, content, file_type)
        custom_url = self._make_custom_asset_url(url, bundle)
        domain = [("path", "=", custom_url)]
        if self.env.website:
            domain.append(("website_id", "=", self.env.website.id))
        assets = self.env["ir.asset"].search(domain)
        if assets:
            assets.write({"target": url.lstrip("/")})
        return result
