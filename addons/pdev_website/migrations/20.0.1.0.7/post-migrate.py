# -*- coding: utf-8 -*-
"""Completa los metadatos de registros inactivos sin alterar su publicación."""
from odoo import SUPERUSER_ID, api

from odoo.addons.pdev_website.hooks import setup_seo_metadata


def migrate(cr, version):
    setup_seo_metadata(api.Environment(cr, SUPERUSER_ID, {}))
