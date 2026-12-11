# -*- coding: utf-8 -*-
"""Actualiza el SEO materializado y el sitemap tras la auditoría v20."""
from odoo import SUPERUSER_ID, api

from odoo.addons.pdev_website.hooks import clear_sitemap_cache, setup_seo_metadata


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    setup_seo_metadata(env)
    clear_sitemap_cache(env)
