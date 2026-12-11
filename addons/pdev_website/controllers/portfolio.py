# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request


class PdevPortfolioController(http.Controller):

    def _render_portfolio_index(self, category=None):
        meta_title = (
            "Software & Automation Case Studies"
            if request.env.lang == "en_US"
            else "Casos de éxito de software y automatización"
        )
        domain = [("is_published", "=", True)]
        if category:
            domain.append(("category_id", "=", category.id))
        projects = request.env["pdev.portfolio.project"].search(domain)
        categories = request.env["pdev.portfolio.category"].search([])
        return request.render(
            "pdev_website.portfolio_index",
            {
                "projects": projects,
                "categories": categories,
                "current_category": category,
                "additional_title": meta_title,
                "pdev_meta_title": meta_title,
                "disable_opengraph": True,
                "pdev_meta_description": (
                    "Case studies in Odoo, software development, automation and technology integrations by Pachedev."
                    if request.env.lang == "en_US"
                    else "Casos de éxito de Odoo, desarrollo de software, automatización e integraciones tecnológicas de Pachedev."
                ),
            },
        )

    @http.route("/portfolio", type="http", auth="public", website=True, sitemap=True)
    def portfolio_index(self, **kwargs):
        return self._render_portfolio_index()

    @http.route(
        '/portfolio/category/<model("pdev.portfolio.category"):category>',
        type="http",
        auth="public",
        website=True,
        sitemap=False,
    )
    def portfolio_category(self, category, **kwargs):
        """Los filtros ayudan a navegar, pero no son landing pages únicas."""
        return self._render_portfolio_index(category=category)

    @http.route(
        '/portfolio/<model("pdev.portfolio.project"):project>',
        type="http",
        auth="public",
        website=True,
        sitemap=True,
    )
    def portfolio_detail(self, project, **kwargs):
        if not project.is_published and not request.env.user.has_group(
            "website.group_website_designer"
        ):
            raise request.not_found()
        return request.render(
            "pdev_website.portfolio_detail",
            {
                "project": project,
                "related_projects": project._get_related_projects(),
                "main_object": project,
                "structured_data": project._render_jsonld(is_detail_page=True),
            },
        )
