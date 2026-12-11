# -*- coding: utf-8 -*-
"""Recarga el contenido y sus traducciones al actualizar las vistas del blog."""
from odoo import SUPERUSER_ID, api

from odoo.addons.pdev_blog.hooks import load_blog_posts


def migrate(cr, version):
    load_blog_posts(api.Environment(cr, SUPERUSER_ID, {}))
