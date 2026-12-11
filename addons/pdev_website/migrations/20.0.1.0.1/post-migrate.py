# -*- coding: utf-8 -*-
"""Reaplica las traducciones materializadas después de actualizar vistas."""
from odoo import SUPERUSER_ID, api

from odoo.addons.pdev_website.hooks import (
    load_content_translations,
    load_record_translations,
    setup_seo_metadata,
    setup_website_menu,
)


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    setup_website_menu(env)
    load_record_translations(env)
    load_content_translations(env)
    setup_seo_metadata(env)
