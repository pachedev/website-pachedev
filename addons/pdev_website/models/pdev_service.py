# -*- coding: utf-8 -*-
from odoo import api, fields, models


class PdevService(models.Model):
    """Servicio profesional con landing propia (/services/<slug>).

    Los campos de tipo Text "por líneas" guardan un elemento por renglón;
    los templates los convierten en listas/pills con `_split_lines`.
    """

    _name = "pdev.service"
    _description = "Pachedev Service"
    _inherit = [
        "website.seo.metadata",
        "website.published.mixin",
        "website.structured_data.mixin",
    ]
    _order = "sequence, id"

    name = fields.Char(string="Service", required=True, translate=True)
    subtitle = fields.Char(
        string="Subtitle",
        translate=True,
        help="Second hero line. E.g. 'Tailor-made ERP solutions for your business'.",
    )
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    show_on_home = fields.Boolean(
        string="Show on home",
        default=False,
        help="Show this service in the 'How I can help you' section on the Home page.",
    )
    icon = fields.Char(
        string="Icon",
        default="fa-cube",
        help="FontAwesome class used on the cards. E.g. fa-code, fa-cogs.",
    )
    image = fields.Image(string="Hero image", max_width=1920, max_height=1080)

    # Card en listado / Inicio
    summary = fields.Text(string="Summary", translate=True, help="Short card text.")
    card_bullets = fields.Text(
        string="Card bullets", translate=True, help="One bullet per line."
    )

    # Hero del detalle
    description = fields.Text(string="Hero description", translate=True)
    hero_badges = fields.Text(
        string="Hero badges", translate=True,
        help="One badge per line. E.g. '100% tailor-made solutions'.",
    )

    # Trío introductorio
    what_is = fields.Text(string="What is it?", translate=True)
    value_proposition = fields.Text(string="Value proposition", translate=True)
    approach = fields.Text(string="Approach", translate=True)

    # Bloques por líneas
    problems = fields.Text(string="Problems we solve", translate=True)
    benefits = fields.Text(string="Benefits", translate=True)
    ideal_client_intro = fields.Text(string="Ideal client (intro)", translate=True)
    ideal_client = fields.Text(string="Ideal client", translate=True)
    scope = fields.Text(string="Service scope", translate=True)
    features = fields.Text(string="Key features", translate=True)
    technologies = fields.Text(
        string="Technologies", translate=True, help="One technology per line."
    )
    deliverables = fields.Text(string="Included deliverables", translate=True)
    use_cases = fields.Text(string="Use cases", translate=True)
    methodologies_intro = fields.Text(string="Methodologies (intro)", translate=True)
    methodologies = fields.Text(
        string="Methodologies", translate=True, help="One per line. Shown as chips."
    )

    faq_ids = fields.One2many("pdev.service.faq", "service_id", string="FAQ")
    testimonial_ids = fields.Many2many("pdev.testimonial", string="Testimonials")

    def _compute_website_url(self):
        super()._compute_website_url()
        # Slug fijado al idioma por defecto del sitio: la URL no cambia al
        # traducir el nombre, así los enlaces se mantienen entre idiomas.
        default_lang = (
            self.env["website"].sudo().search([], limit=1).default_lang_id.code or "es_MX"
        )
        for service in self:
            if service.id:
                slug = self.env["ir.http"]._slug(service.with_context(lang=default_lang))
                service.website_url = f"/services/{slug}"

    def _prepare_jsonld_vals(self):
        """Describe la landing como un servicio real, no solo como una URL."""
        self.ensure_one()
        base_url = self.env.website.get_base_url().rstrip("/")
        schema = {
            "@type": "Service",
            "@id": self._get_localized_absolute_url(),
            "name": self.name,
            "serviceType": self.name,
            "url": self._get_localized_absolute_url(),
            "provider": {"@id": f"{base_url}/#organization"},
        }
        if self.description or self.summary:
            schema["description"] = self.description or self.summary
        if self.image:
            schema["image"] = f"{base_url}/web/image/pdev.service/{self.id}/image"
        return schema

    def _get_jsonld_dict(self, is_detail_page=False):
        return super()._get_jsonld_dict(is_detail_page=is_detail_page) + [
            self._prepare_jsonld_vals()
        ]

    def _get_breadcrumb_items(self, is_detail_page=False):
        items = super()._get_breadcrumb_items(is_detail_page=is_detail_page)
        items.append((self.env._("Services"), "/services"))
        if is_detail_page:
            items.append((self.name, self.website_url))
        return items

    @api.model
    def _split_lines(self, value):
        """Convierte un campo Text 'por líneas' en lista limpia para QWeb."""
        return [line.strip() for line in (value or "").splitlines() if line.strip()]


class PdevServiceFaq(models.Model):
    _name = "pdev.service.faq"
    _description = "Service FAQ"
    _order = "sequence, id"

    service_id = fields.Many2one("pdev.service", required=True, ondelete="cascade")
    sequence = fields.Integer(default=10)
    question = fields.Char(string="Question", required=True, translate=True)
    answer = fields.Text(string="Answer", required=True, translate=True)
