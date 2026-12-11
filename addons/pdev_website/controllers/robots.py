# -*- coding: utf-8 -*-
"""Salida canónica de robots.txt detrás del proxy TLS."""
from odoo import http
from odoo.addons.website.controllers.main import Website
from odoo.http import request


class PdevWebsiteRobots(Website):
    @http.route()
    def robots(self, **kwargs):
        """Evita que el salto HTTP interno aparezca en la URL del sitemap."""
        return request.render(
            "website.robots",
            {
                "allowed_routes": self._get_allowed_robots_routes(),
                "url_root": f"{self.env.website.get_base_url().rstrip('/')}/",
            },
            mimetype="text/plain",
        )
