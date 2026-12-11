# -*- coding: utf-8 -*-
import logging

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class PdevContactController(http.Controller):

    @staticmethod
    def _localized_title(title_es, title_en):
        return title_en if request.env.lang == "en_US" else title_es

    def _verify_turnstile(self, token):
        """Verificación server-side con el Turnstile de Odoo (website_cf_turnstile).

        Reutiliza `ir.http._verify_turnstile_token`, que valida el token contra
        Cloudflare usando la secret key configurada en Ajustes
        (`cf.turnstile_secret_key`). Sin secret key devuelve 'no_secret' → OK
        (validación desactivada). El token viene del input `cf-turnstile-response`
        que Cloudflare inyecta en el form al validar.
        """
        ip_addr = request.httprequest.remote_addr
        result = request.env["ir.http"].sudo()._verify_turnstile_token(ip_addr, token)
        return result in ("is_human", "no_secret")

    def _render_form(self, values=None):
        # Odoo 20 reemplazó get_param() por getters tipados.
        site_key = request.env["ir.config_parameter"].sudo().get_str(
            "cf.turnstile_site_key"
        )
        services = request.env["pdev.service"].search([("is_published", "=", True)])
        meta_title = self._localized_title(
            "Contacto | Proyecto de software u Odoo",
            "Contact | Odoo & Software Project",
        )
        return request.render(
            "pdev_website.contact_page",
            {
                "turnstile_site_key": site_key,
                "services": services,
                "additional_title": meta_title,
                "pdev_meta_title": meta_title,
                "disable_opengraph": True,
                "pdev_meta_description": self._localized_title(
                    "Cuéntame sobre tu proyecto y conversemos sobre la solución tecnológica que necesita tu negocio.",
                    "Tell me about your project and let’s discuss the technology solution your business needs.",
                ),
                **(values or {}),
            },
        )

    @http.route("/contact", type="http", auth="public", website=True, sitemap=True)
    def contact_form(self, **kwargs):
        return self._render_form()

    @http.route(
        ["/contactus", "/contacto"],
        type="http",
        auth="public",
        website=True,
        sitemap=False,
    )
    def legacy_contact(self, **kwargs):
        """Evita que la página de contacto genérica de Odoo duplique /contact."""
        return request.redirect("/contact", code=301)

    @http.route(
        "/contact/send", type="http", auth="public", website=True, methods=["POST"], csrf=True
    )
    def contact_submit(self, **post):
        name = (post.get("name") or "").strip()
        email = (post.get("email") or "").strip()
        message = (post.get("message") or "").strip()
        consent = post.get("consent") == "on"
        honeypot = (post.get("website_url_hp") or "").strip()

        if honeypot:  # bots rellenan el campo oculto; se descarta en silencio
            return request.redirect("/contact/thanks")

        errors = {}
        if not name:
            errors["name"] = self._localized_title("Indica tu nombre.", "Enter your name.")
        if not email or "@" not in email:
            errors["email"] = self._localized_title(
                "Indica un correo válido.", "Enter a valid email address."
            )
        if not message:
            errors["message"] = self._localized_title(
                "Cuéntame sobre tu proyecto.", "Tell me about your project."
            )
        if not consent:
            errors["consent"] = self._localized_title(
                "Es necesario aceptar el aviso de privacidad.",
                "You must accept the privacy notice.",
            )

        turnstile_ok = self._verify_turnstile(post.get("cf-turnstile-response"))
        if not turnstile_ok:
            errors["turnstile"] = self._localized_title(
                "No pudimos validar que eres humano. Intenta de nuevo.",
                "We could not verify that you are human. Please try again.",
            )

        if errors:
            return self._render_form({"errors": errors, "values": post})

        service_id = False
        if post.get("service_id"):
            try:
                service_id = int(post["service_id"])
            except ValueError:
                service_id = False

        request.env["pdev.contact.lead"].sudo().create(
            {
                "name": name,
                "email": email,
                "company": (post.get("company") or "").strip(),
                "service_id": service_id,
                "message": message,
                "consent": consent,
                "turnstile_passed": turnstile_ok,
            }
        )
        return request.redirect("/contact/thanks")

    @http.route("/contact/thanks", type="http", auth="public", website=True, sitemap=False)
    def contact_thanks(self, **kwargs):
        return request.render(
            "pdev_website.contact_thanks",
            {"additional_title": self._localized_title("Gracias por tu mensaje", "Thank you")},
        )
