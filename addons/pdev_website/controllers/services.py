# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request


class PdevServicesController(http.Controller):

    def _get_published_services(self):
        return request.env["pdev.service"].search([("is_published", "=", True)])

    @http.route("/services", type="http", auth="public", website=True, sitemap=True)
    def services_index(self, **kwargs):
        # ``ir.ui.view`` is not readable by the public Website user.  This
        # object only supplies the native Website SEO metadata; sudo keeps the
        # public controller renderable while the template itself stays public.
        seo_view = request.env.ref("pdev_website.services_index").sudo()
        return request.render(
            "pdev_website.services_index",
            {
                "services": self._get_published_services(),
                "main_object": seo_view,
                "seo_object": seo_view,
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
