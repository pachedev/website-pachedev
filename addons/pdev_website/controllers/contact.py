# -*- coding: utf-8 -*-
import logging

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class PdevContactController(http.Controller):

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
        site_key = (
            request.env["ir.config_parameter"].sudo().get_param("cf.turnstile_site_key")
        )
        services = request.env["pdev.service"].search([("is_published", "=", True)])
        return request.render(
            "pdev_website.contact_page",
            {"turnstile_site_key": site_key, "services": services, **(values or {})},
        )

    @http.route("/contact", type="http", auth="public", website=True, sitemap=True)
    def contact_form(self, **kwargs):
        return self._render_form()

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
            errors["name"] = "Indica tu nombre."
        if not email or "@" not in email:
            errors["email"] = "Indica un correo válido."
        if not message:
            errors["message"] = "Cuéntame sobre tu proyecto."
        if not consent:
            errors["consent"] = "Es necesario aceptar el aviso de privacidad."

        turnstile_ok = self._verify_turnstile(post.get("cf-turnstile-response"))
        if not turnstile_ok:
            errors["turnstile"] = "No pudimos validar que eres humano. Intenta de nuevo."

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
        return request.render("pdev_website.contact_thanks")
