# -*- coding: utf-8 -*-
"""Completa los objetos SEO que Website administra en sus paneles."""
from odoo import SUPERUSER_ID, api

from odoo.addons.pdev_website.hooks import setup_controller_seo_metadata, setup_seo_metadata


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    setup_seo_metadata(env)
    setup_controller_seo_metadata(env)
