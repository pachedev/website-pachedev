# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request


class PdevServicesController(http.Controller):

    def _get_published_services(self):
        return request.env["pdev.service"].search([("is_published", "=", True)])

    @http.route("/services", type="http", auth="public", website=True, sitemap=True)
    def services_index(self, **kwargs):
        meta_title = (
            "Odoo, Software & Automation Services"
            if request.env.lang == "en_US"
            else "Servicios de Odoo, software y automatización"
        )
        return request.render(
            "pdev_website.services_index",
            {
                "services": self._get_published_services(),
                "additional_title": meta_title,
                "pdev_meta_title": meta_title,
                "disable_opengraph": True,
                "pdev_meta_description": (
                    "Custom Odoo, software development, automation, integrations and cloud services for your business."
                    if request.env.lang == "en_US"
                    else "Servicios de Odoo, desarrollo de software, automatización, integraciones y cloud para tu negocio."
                ),
            },
        )

    @http.route(
        '/services/<model("pdev.service"):service>',
        type="http",
        auth="public",
        website=True,
        sitemap=True,
    )
    def service_detail(self, service, **kwargs):
        if not service.is_published and not request.env.user.has_group(
            "website.group_website_designer"
        ):
            raise request.not_found()
        others = self._get_published_services() - service
        return request.render(
            "pdev_website.service_detail",
            {
                "service": service,
                "other_services": others,
                "main_object": service,
                "structured_data": service._render_jsonld(is_detail_page=True),
            },
        )
