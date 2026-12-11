# -*- coding: utf-8 -*-
"""Alinea la visibilidad de secciones de Inicio con la referencia v19."""
from odoo import SUPERUSER_ID, api

from odoo.addons.pdev_website.hooks import setup_home_section_visibility


def migrate(cr, version):
    setup_home_section_visibility(api.Environment(cr, SUPERUSER_ID, {}))
