# -*- coding: utf-8 -*-
"""Sustituye el override QWeb temporal de robots por el controlador seguro."""
from odoo import SUPERUSER_ID, api

from odoo.addons.pdev_website.hooks import disable_obsolete_seo_overrides


def migrate(cr, version):
    disable_obsolete_seo_overrides(api.Environment(cr, SUPERUSER_ID, {}))
