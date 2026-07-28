# -*- coding: utf-8 -*-
from odoo import api, fields, models


class PdevTestimonial(models.Model):
    """Testimonio de cliente, compartido por Inicio, Servicios y Portfolio."""

    _name = "pdev.testimonial"
    _description = "Client Testimonial"
    _order = "sequence, id"

    # translate=True permite localizar cargos/empresas genéricos o anónimos
    # (ej. "Director de Operaciones", "Empresa del sector público"); para
    # nombres propios reales se deja el mismo valor en ambos idiomas.
    name = fields.Char(string="Author", required=True, translate=True)
    position = fields.Char(string="Position", translate=True)
    company = fields.Char(string="Company", translate=True)
    company_logo = fields.Image(string="Company logo", max_width=256, max_height=256)
    text = fields.Text(string="Testimonial", required=True, translate=True)
    usage = fields.Selection(
        [
            ("general", "Client opinions (Home)"),
            ("project", "Available for projects"),
        ],
        string="Usage",
        default="general",
        required=True,
        help="'Client opinions' are shown on the Home page. 'Available for "
        "projects' can be linked to a portfolio project's detail page.",
    )
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)

    @api.model
    def _get_home_testimonials(self):
        """Testimonios activos de tipo 'general' para el carrusel del Home."""
        return self.search([("usage", "=", "general")])
