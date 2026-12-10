# -*- coding: utf-8 -*-
"""Pie: "Consultoría IT" en inglés (IT Consulting)."""
from odoo import SUPERUSER_ID, api

from odoo.addons.pdev_website.hooks import load_content_translations


def migrate(cr, version):
    load_content_translations(api.Environment(cr, SUPERUSER_ID, {}))
