# -*- coding: utf-8 -*-
from odoo import api, fields, models


class PdevPortfolioCategory(models.Model):
    _name = "pdev.portfolio.category"
    _description = "Project Category"
    _order = "sequence, id"

    name = fields.Char(string="Name", required=True, translate=True)
    sequence = fields.Integer(default=10)

    _name_uniq = models.Constraint("unique (name)", "The category already exists.")


class PdevPortfolioProject(models.Model):
    """Proyecto del portfolio. Estructura narrativa del Brand Book:
    problema → solución → arquitectura → tecnologías → resultado → aprendizajes."""

    _name = "pdev.portfolio.project"
    _description = "Portfolio Project"
    _inherit = [
        "website.seo.metadata",
        "website.published.mixin",
        "website.structured_data.mixin",
    ]
    _order = "sequence, id"

    name = fields.Char(string="Project", required=True, translate=True)
    subtitle = fields.Text(string="Summary", translate=True, help="Hero subtitle and card text.")
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    show_on_home = fields.Boolean(
        string="Show on home",
        default=False,
        help="Show this project in the 'Featured projects' section on the Home page.",
    )
    category_id = fields.Many2one("pdev.portfolio.category", string="Category", required=True)
    cover_image = fields.Image(string="Cover image", max_width=1920, max_height=1080)

    # Ficha técnica
    client = fields.Char(string="Client", translate=True)
    industry = fields.Char(string="Industry", translate=True)
    role = fields.Char(string="Role", translate=True)
    duration = fields.Char(string="Duration")
    year = fields.Char(string="Year")
    external_url = fields.Char(string="Project website")
    technologies = fields.Text(string="Technologies", help="One per line.")

    # Historia
    problem = fields.Text(string="Problem / Objective", translate=True)
    solution = fields.Text(string="Implemented solution", translate=True)
    results = fields.Text(
        string="Results & impact", translate=True,
        help="One metric per line as value|label. E.g. +90%|Entities assessed",
    )
    learnings = fields.Text(
        string="Challenges & learnings", translate=True, help="One per line."
    )
    testimonial_id = fields.Many2one(
        "pdev.testimonial",
        string="Testimonial",
        domain="[('usage', '=', 'project')]",
    )
    image_ids = fields.One2many("pdev.portfolio.image", "project_id", string="Gallery")

    def _compute_website_url(self):
        super()._compute_website_url()
        # Slug fijado al idioma por defecto del sitio: la URL no cambia al
        # traducir el nombre, así los enlaces se mantienen entre idiomas.
        default_lang = (
            self.env["website"].sudo().search([], limit=1).default_lang_id.code or "es_MX"
        )
        for project in self:
            if project.id:
                slug = self.env["ir.http"]._slug(project.with_context(lang=default_lang))
                project.website_url = f"/portfolio/{slug}"

    def _prepare_jsonld_vals(self):
        """Expone cada proyecto como caso de estudio semántico y verificable."""
        self.ensure_one()
        base_url = self.env.website.get_base_url().rstrip("/")
        schema = {
            "@type": "CreativeWork",
            "@id": self._get_localized_absolute_url(),
            "name": self.name,
            "url": self._get_localized_absolute_url(),
            "publisher": {"@id": f"{base_url}/#organization"},
        }
        if self.subtitle:
            schema["description"] = self.subtitle
        if self.cover_image:
            schema["image"] = (
                f"{base_url}/web/image/pdev.portfolio.project/{self.id}/cover_image"
            )
        if self.client:
            schema["about"] = {"@type": "Organization", "name": self.client}
        return schema

    def _get_jsonld_dict(self, is_detail_page=False):
        return super()._get_jsonld_dict(is_detail_page=is_detail_page) + [
            self._prepare_jsonld_vals()
        ]

    def _get_breadcrumb_items(self, is_detail_page=False):
        items = super()._get_breadcrumb_items(is_detail_page=is_detail_page)
        items.append((self.env._("Portfolio"), "/portfolio"))
        if is_detail_page:
            items.append((self.name, self.website_url))
        return items

    @api.model
    def _split_lines(self, value):
        return [line.strip() for line in (value or "").splitlines() if line.strip()]

    def _get_result_items(self):
        """[(valor, etiqueta)] a partir del campo results (formato valor|etiqueta)."""
        self.ensure_one()
        items = []
        for line in self._split_lines(self.results):
            value, _sep, label = line.partition("|")
            items.append((value.strip(), label.strip()))
        return items

    def _get_related_projects(self, limit=4):
        self.ensure_one()
        domain = [("id", "!=", self.id), ("is_published", "=", True)]
        related = self.search(domain + [("category_id", "=", self.category_id.id)], limit=limit)
        if len(related) < limit:
            related |= self.search(
                domain + [("id", "not in", related.ids)], limit=limit - len(related)
            )
        return related


class PdevPortfolioImage(models.Model):
    _name = "pdev.portfolio.image"
    _description = "Project Gallery Image"
    _order = "sequence, id"

    project_id = fields.Many2one("pdev.portfolio.project", required=True, ondelete="cascade")
    name = fields.Char(string="Description", translate=True)
    sequence = fields.Integer(default=10)
    image = fields.Image(string="Image", required=True, max_width=1920, max_height=1080)
