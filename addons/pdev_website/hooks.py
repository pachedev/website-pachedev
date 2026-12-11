# -*- coding: utf-8 -*-
import logging
import os
import re

_logger = logging.getLogger(__name__)

HOMEPAGE_ARCH = """<t name="Homepage" t-name="website.homepage">
    <t t-call="website.layout" pageName.f="homepage">
        <div id="wrap" class="oe_structure">%s</div>
    </t>
</t>"""

# Menú principal del sitio según mockups. Contacto apunta a /contact hasta
# CTA del header (mockup): se estiliza como boton via .pdev CSS
SITE_MENU = [
    ("Inicio", "/", 10),
    ("Sobre mí", "/about", 20),
    ("Servicios", "/services", 30),
    ("Portafolio", "/portfolio", 35),
    # La ruta corta /blog pierde el prefijo de idioma al redirigir en Odoo 20.
    # Se enlaza directamente al índice editorial para conservar /en/.
    ("Blog", "/blog/blog-1", 40),
    # CTA del header (mockup): se estiliza como botón vía .pdev CSS
    ("Hablemos", "/contact", 50),
]

SITE_MENU_EN = {
    "Inicio": "Home",
    "Sobre mí": "About",
    "Servicios": "Services",
    "Portafolio": "Portfolio",
    "Blog": "Blog",
    "Hablemos": "Let's talk",
}

# URLs en inglés de las páginas estáticas (los xmlids/vistas no cambian; solo
# la url pública). Se aplican en DB por si la página ya existía (noupdate).
STATIC_PAGE_URLS = {
    "pdev_website.page_sobre_mi": "/about",
    "pdev_website.page_aviso_privacidad": "/privacy-policy",
    "pdev_website.page_terminos": "/terms",
    "pdev_website.page_cookies": "/cookies",
}

# Redirecciones 301 de las rutas viejas en español a las nuevas en inglés.
LEGACY_REDIRECTS = {
    "/servicios": "/services",
    "/sobre-mi": "/about",
    "/contacto": "/contact",
    "/contactus": "/contact",
    "/aviso-de-privacidad": "/privacy-policy",
    "/terminos-y-condiciones": "/terms",
    "/politica-de-cookies": "/cookies",
    # La barra nativa de cookies de Odoo 20 todavía puede emitir esta ruta de
    # versiones anteriores; la política pública equivalente vive en /cookies.
    "/website/cookies": "/cookies",
    "/en/website/cookies": "/en/cookies",
    # Página nativa de Odoo (barra de cookies) que ya no usamos: unificamos en /cookies
    "/cookie-policy": "/cookies",
}


def apply_style_values(env):
    """Paleta 'pachedev-1', tipografía Inter y plantillas nativas de encabezado y pie.

    Usa el mismo mecanismo que el panel de personalización del editor de Website
    (customización SCSS en ir.attachment). Se vuelve a aplicar después de quitar un
    tema, porque Odoo reinicia esa configuración.
    """
    values = {
        "color-palettes-name": "'pachedev-1'",
        "font": "'Inter'",
        "headings-font": "'Inter'",
        "navbar-font": "'Inter'",
        "buttons-font": "'Inter'",
        "font-size-base": "1rem",
        "link-underline": "'never'",
        "logo-height": "2.25rem",
        "header-template": "'default'",
        "footer-template": "'default'",
        "footer-scrolltop": "true",
    }
    for website in env["website"].search([]):
        env["website.assets"].with_context(host_id=website.id).make_scss_customization(
            "/website/static/src/scss/options/user_values.scss", values.copy()
        )
    _logger.info("Pachedev style values applied (palette pachedev-1, font Inter).")


HEADER_OPTIONS_OFF = (
    "website.header_text_element",  # teléfono de ejemplo
    "website.header_call_to_action",  # botón "Contáctanos"
    "website.header_social_links",
)
LAYOUT_OPTIONS_ON = (
    "website.option_footer_scrolltop",  # flecha "subir" sobre la barra de copyright
)


# Rutas que administra el Website Builder y que deben conservar un único
# override por sitio. Odoo 20 resuelve los paths del manifest sin `/` inicial;
# el builder los guardaba con `/`, lo que falla al desinstalar un tema que antes
# ocultaba el problema y provoca un 500 al compilar los estilos.
WEBSITE_BUILDER_SCSS_URLS = (
    "/website/static/src/scss/options/colors/user_theme_color_palette.scss",
    "/website/static/src/scss/options/user_values.scss",
)

# Portada de la página nativa de preferencias de cookies. Se conserva como
# asset del módulo para que la página no vuelva a usar el mockup genérico de
# Odoo después de una migración o reconstrucción local.
COOKIE_POLICY_DEFAULT_IMAGE = (
    "/html_editor/image_shape/website.s_cta_mockups_default_image/"
    "html_builder/devices/macbook_front.svg"
)
COOKIE_POLICY_HERO_IMAGE = "/pdev_website/static/src/img/cookie_policy_hero.png"
COOKIE_POLICY_DEFAULT_MOBILE_IMAGE = (
    "/html_editor/image_shape/website.s_cta_mockups_default_image_1/"
    "html_builder/devices/iphone_front_portrait.svg"
)


def repair_website_builder_assets(env):
    """Elimina overrides duplicados y normaliza sus targets para Odoo 20.

    Es idempotente y deliberadamente limitado a los dos assets de configuración
    del builder. No toca CSS personalizado del usuario ni assets de módulos.
    """
    Asset = env["ir.asset"].with_context(active_test=False)
    Attachment = env["ir.attachment"].with_context(active_test=False)
    for website in env["website"].search([]):
        for url in WEBSITE_BUILDER_SCSS_URLS:
            custom_url = f"/_custom/web.assets_frontend{url}"
            assets = Asset.search(
                [("website_id", "in", [False, website.id]), ("path", "=", custom_url)],
                order="website_id desc, id",
            )
            if assets:
                # Se prefiere el override del website. Si solo existe uno
                # global (caso de una instalación limpia), se vuelve propio
                # del sitio para impedir un segundo `replace` posterior.
                selected = assets.filtered("website_id")[:1] or assets[:1]
                selected.write({"website_id": website.id, "target": url.lstrip("/")})
                (assets - selected).unlink()
            attachments = Attachment.search(
                [("website_id", "in", [False, website.id]), ("url", "=", custom_url)],
                order="website_id desc, id",
            )
            if attachments:
                selected = attachments.filtered("website_id")[:1] or attachments[:1]
                selected.write({"website_id": website.id})
                (attachments - selected).unlink()
    _logger.info("Pachedev: overrides SCSS del Website Builder reparados.")


def setup_header_options(env):
    """Apaga en el sitio las opciones del encabezado nativo que el diseño no usa."""
    # La imagen de logo ya configurada en Website es la marca canónica. El
    # wordmark HTML fue un fallback de migración y deforma sus proporciones.
    brand_view = env.ref("pdev_website.header_brand_pachedev", raise_if_not_found=False)
    if brand_view and brand_view.active:
        brand_view.write({"active": False})
    for website in env["website"].search([]):
        for key in HEADER_OPTIONS_OFF:
            view = website.with_context(website_id=website.id).viewref(key, raise_if_not_found=False)
            if view and view.active:
                view.with_context(website_id=website.id).write({"active": False})
        for key in LAYOUT_OPTIONS_ON:
            view = website.with_context(website_id=website.id).viewref(key, raise_if_not_found=False)
            if view and not view.active:
                view.with_context(website_id=website.id).write({"active": True})
    _logger.info("Pachedev: opciones del encabezado nativo ajustadas.")


def setup_home_section_visibility(env):
    """Alinea la portada con la copia de producción v19.

    La referencia v19 muestra seis servicios y cuatro proyectos en Inicio. Los
    testimonios generales se conservan como datos internos, pero no se publican
    todavía en la portada; los testimonios ligados a proyectos no se alteran.
    """
    View = env["ir.ui.view"].with_context(active_test=False)
    for key in ("pdev_website.home_services", "pdev_website.home_projects"):
        View.search([("key", "=", key)]).filtered(lambda view: not view.active).write(
            {"active": True}
        )

    # Se evita habilitar automáticamente contenido futuro: esta es la lista
    # editorial que estaba publicada en la portada v19.
    for xmlid in (
        "pdev_website.service_consulting",
        "pdev_website.project_odoo_erp",
        "pdev_website.project_corporate",
    ):
        record = env.ref(xmlid, raise_if_not_found=False)
        if record and not record.show_on_home:
            record.write({"show_on_home": True})

    home_testimonials = env["pdev.testimonial"].with_context(
        active_test=False
    ).search([("usage", "=", "general")])
    home_testimonials.filtered("active").write({"active": False})
    _logger.info(
        "Pachedev: tarjetas de Inicio alineadas a v19 y %s testimonios generales inactivos.",
        len(home_testimonials),
    )


def apply_pachedev_theme_values(env):
    """Post init hook: valores de estilo, idiomas, páginas, menú y traducciones."""
    setup_site_identity(env)
    repair_website_builder_assets(env)
    apply_style_values(env)
    setup_header_options(env)
    setup_languages(env)
    fix_static_page_urls(env)
    setup_legacy_redirects(env)
    configure_cookie_footer_links(env)
    customize_cookie_policy_hero(env)
    load_homepage_content(env)
    setup_home_section_visibility(env)
    setup_website_menu(env)
    load_content_translations(env)
    load_record_translations(env)
    setup_seo_metadata(env)
    setup_controller_seo_metadata(env)
    disable_obsolete_seo_overrides(env)
    clear_sitemap_cache(env)


def setup_site_identity(env):
    """Fija la identidad base creada por el proyecto, no la de datos demo."""
    for website in env["website"].search([]):
        website.write({"name": "Pachedev"})
        company = website.company_id
        company.write({"name": "Pachedev"})
        company.partner_id.write({"name": "Pachedev", "lang": "es_MX"})
    _logger.info("Pachedev: identidad de sitio y compañía configurada.")


def setup_seo_metadata(env):
    """Completa títulos y descripciones indexables del contenido seed."""
    static_pages = {
        "website.homepage": (
            "Desarrollo de software, Odoo y automatización | Pachedev",
            "Software Development, Odoo & Automation | Pachedev",
            "Desarrollo de software, Odoo y automatización para transformar procesos en soluciones digitales escalables.",
            "Software development, Odoo and automation to turn processes into scalable digital solutions.",
            "desarrollo de software, Odoo, automatización, integraciones, cloud",
            "software development, Odoo, automation, integrations, cloud",
        ),
        "pdev_website.page_sobre_mi": (
            "Gerardo Pacheco | Odoo, software y automatización",
            "Gerardo Pacheco | Odoo, Software & Automation",
            "Conoce a Gerardo Pacheco, especialista en Odoo, desarrollo de software, automatización y arquitectura cloud.",
            "Meet Gerardo Pacheco, specialist in Odoo, software development, automation and cloud architecture.",
            "Gerardo Pacheco, Odoo, desarrollo de software, automatización, cloud",
            "Gerardo Pacheco, Odoo, software development, automation, cloud",
        ),
        "pdev_website.page_aviso_privacidad": (
            "Aviso de privacidad y datos personales | Pachedev",
            "Privacy Policy & Personal Data Notice | Pachedev",
            "Aviso de privacidad de Pachedev sobre el tratamiento de los datos enviados mediante este sitio web.",
            "Pachedev privacy policy for personal data submitted through this website.",
            "aviso de privacidad, datos personales, Pachedev",
            "privacy policy, personal data, Pachedev",
        ),
        "pdev_website.page_terminos": (
            "Términos y condiciones | Pachedev",
            "Terms & Conditions | Pachedev",
            (
                "Términos y condiciones que regulan el uso del sitio web, contenidos "
                "profesionales y propiedad intelectual de Pachedev."
            ),
            (
                "Terms and conditions governing use of the Pachedev website, its "
                "professional content and intellectual property."
            ),
            "términos y condiciones, propiedad intelectual, Pachedev",
            "terms and conditions, intellectual property, Pachedev",
        ),
        "pdev_website.page_cookies": (
            "Política y preferencias de cookies | Pachedev",
            "Cookie Preferences & Policy | Pachedev",
            "Información sobre las cookies esenciales y analíticas utilizadas por el sitio web de Pachedev.",
            "Information about the essential and analytics cookies used by the Pachedev website.",
            "política de cookies, preferencias de cookies, Pachedev",
            "cookie policy, cookie preferences, Pachedev",
        ),
    }
    for xmlid, (title_es, title_en, desc_es, desc_en, keywords_es, keywords_en) in static_pages.items():
        record = env.ref(xmlid, raise_if_not_found=False)
        if not record:
            continue
        record.update_field_translations(
            "website_meta_title", {"es_MX": title_es, "en_US": title_en}
        )
        record.update_field_translations(
            "website_meta_description", {"es_MX": desc_es, "en_US": desc_en}
        )
        record.update_field_translations(
            "website_meta_keywords", {"es_MX": keywords_es, "en_US": keywords_en}
        )

    # El editor crea una copia por sitio (COW) de la homepage. Es la vista que
    # realmente responde en v20; actualizar solo website.homepage genérica
    # deja su descripción de muestra de Odoo en producción.
    (
        homepage_es,
        homepage_en,
        homepage_desc_es,
        homepage_desc_en,
        homepage_keywords_es,
        homepage_keywords_en,
    ) = static_pages["website.homepage"]
    View = env["ir.ui.view"].with_context(active_test=False)
    Page = env["website.page"].with_context(active_test=False)

    # Estas páginas nativas permanecen solo para redirigir URLs antiguas.
    # No deben competir con los destinos canónicos ni aparecer en sitemap.
    legacy_pages = Page.search([("url", "in", ("/contactus", "/contactus-thank-you", "/privacy"))])
    legacy_pages.filtered("website_indexed").write({"website_indexed": False})

    for view in View.search([("key", "=", "website.homepage")]):
        view.update_field_translations(
            "website_meta_title", {"es_MX": homepage_es, "en_US": homepage_en}
        )
        view.update_field_translations(
            "website_meta_description",
            {"es_MX": homepage_desc_es, "en_US": homepage_desc_en},
        )
        view.update_field_translations(
            "website_meta_keywords",
            {"es_MX": homepage_keywords_es, "en_US": homepage_keywords_en},
        )
        for page in Page.search([("view_id", "=", view.id)]):
            page.update_field_translations(
                "website_meta_title", {"es_MX": homepage_es, "en_US": homepage_en}
            )
            page.update_field_translations(
                "website_meta_description",
                {"es_MX": homepage_desc_es, "en_US": homepage_desc_en},
            )
            page.update_field_translations(
                "website_meta_keywords",
                {"es_MX": homepage_keywords_es, "en_US": homepage_keywords_en},
            )

    # /cookies es la política legal indexable. /cookie-policy es el flujo
    # funcional de consentimiento de Odoo; se describe como preferencias para
    # que no compita semánticamente con la política detallada.
    cookie_pref_es = "Preferencias de cookies | Pachedev"
    cookie_pref_en = "Cookie Preferences | Pachedev"
    cookie_pref_desc_es = (
        "Administra tus preferencias de cookies y consentimientos para el sitio web de Pachedev."
    )
    cookie_pref_desc_en = (
        "Manage your cookie preferences and consent settings for the Pachedev website."
    )
    for view in View.search([("key", "=", "website.cookie_policy")]):
        for page in Page.search([("view_id", "=", view.id)]):
            page.update_field_translations(
                "website_meta_title", {"es_MX": cookie_pref_es, "en_US": cookie_pref_en}
            )
            page.update_field_translations(
                "website_meta_description",
                {"es_MX": cookie_pref_desc_es, "en_US": cookie_pref_desc_en},
            )
            page.update_field_translations(
                "website_meta_keywords",
                {
                    "es_MX": "preferencias de cookies, consentimiento, Pachedev",
                    "en_US": "cookie preferences, consent, Pachedev",
                },
            )

    legacy_metadata = {
        "/contactus": (
            "Contacto | Pachedev",
            "Contact | Pachedev",
            "Ruta anterior de contacto de Pachedev. Consulta la página de contacto actual.",
            "Former Pachedev contact route. Visit the current contact page.",
            "contacto, proyecto de software, Pachedev",
            "contact, software project, Pachedev",
        ),
        "/contactus-thank-you": (
            "Gracias por tu mensaje | Pachedev",
            "Thank you for your message | Pachedev",
            "Confirmación de contacto de Pachedev.",
            "Pachedev contact confirmation.",
            "contacto, confirmación, Pachedev",
            "contact, confirmation, Pachedev",
        ),
        "/privacy": (
            "Aviso de privacidad | Pachedev",
            "Privacy Policy | Pachedev",
            "Ruta anterior del aviso de privacidad de Pachedev.",
            "Former Pachedev privacy policy route.",
            "aviso de privacidad, datos personales, Pachedev",
            "privacy policy, personal data, Pachedev",
        ),
    }
    for page in legacy_pages:
        metadata = legacy_metadata[page.url]
        page.update_field_translations(
            "website_meta_title", {"es_MX": metadata[0], "en_US": metadata[1]}
        )
        page.update_field_translations(
            "website_meta_description", {"es_MX": metadata[2], "en_US": metadata[3]}
        )
        page.update_field_translations(
            "website_meta_keywords", {"es_MX": metadata[4], "en_US": metadata[5]}
        )

    for model in ("pdev.service", "pdev.portfolio.project"):
        # Los registros inactivos siguen siendo contenido administrable: se
        # prepara su SEO para cuando se reactiven, sin publicarlos ni indexarlos.
        for record in env[model].with_context(active_test=False).search([]):
            name_es = record.with_context(lang="es_MX").name
            name_en = record.with_context(lang="en_US").name
            if model == "pdev.service":
                # La descripción explica el servicio y aprovecha mejor el
                # fragmento de resultados que el resumen corto de la tarjeta.
                description_es = record.with_context(lang="es_MX").description
                description_en = record.with_context(lang="en_US").description
                fallback_es = record.with_context(lang="es_MX").summary
                fallback_en = record.with_context(lang="en_US").summary
            else:
                description_es = record.with_context(lang="es_MX").subtitle
                description_en = record.with_context(lang="en_US").subtitle
                fallback_es = name_es
                fallback_en = name_en
            if model == "pdev.service":
                title_es = f"{name_es}: soluciones para empresas | Pachedev"
                title_en = f"{name_en} Services for Business | Pachedev"
                image_field = "image"
            else:
                title_es = f"{name_es}: caso de éxito tecnológico | Pachedev"
                title_en = f"{name_en} Technology Case Study | Pachedev"
                image_field = "cover_image"
            record.update_field_translations(
                "website_meta_title",
                {"es_MX": title_es, "en_US": title_en},
            )
            record.update_field_translations(
                "website_meta_description",
                {
                    "es_MX": _seo_description(description_es, fallback_es or name_es),
                    "en_US": _seo_description(description_en, fallback_en or name_en),
                },
            )
            record.update_field_translations(
                "website_meta_keywords",
                {
                    "es_MX": (
                        "Odoo, desarrollo de software, automatización, "
                        "integraciones, cloud"
                        if model == "pdev.service"
                        else "caso de éxito, Odoo, desarrollo de software, automatización"
                    ),
                    "en_US": (
                        "Odoo, software development, automation, integrations, cloud"
                        if model == "pdev.service"
                        else "case study, Odoo, software development, automation"
                    ),
                },
            )
            # La imagen principal del registro también debe ser la que se
            # comparte en redes. Si aún no hay una portada editorial, se usa
            # el hero de marca antes que el logo cuadrado por defecto de Odoo.
            record.website_meta_og_img = (
                f"/web/image/{model}/{record.id}/{image_field}"
                if record[image_field]
                else "/pdev_website/static/src/img/home_hero.webp"
            )
    _logger.info("Pachedev: metadatos SEO del contenido inicial configurados.")


def setup_controller_seo_metadata(env):
    """Materializa SEO editable para rutas que provienen de controladores.

    Website no crea un ``website.page`` para /services, /portfolio ni
    /contact. Sus vistas QWeb son el objeto SEO nativo que debe recibir el
    editor para que «Optimizar SEO» pueda leer y modificar los metadatos.
    """
    controller_pages = {
        "pdev_website.services_index": (
            "Servicios de Odoo, software y automatización | Pachedev",
            "Odoo, Software & Automation Services | Pachedev",
            "Servicios de Odoo, desarrollo de software, automatización, integraciones y cloud para tu negocio.",
            "Custom Odoo, software development, automation, integrations and cloud services for your business.",
            "Odoo, desarrollo de software, automatización, integraciones, cloud",
            "Odoo, software development, automation, integrations, cloud",
        ),
        "pdev_website.portfolio_index": (
            "Casos de éxito de software y automatización | Pachedev",
            "Software & Automation Case Studies | Pachedev",
            "Casos de éxito de Odoo, desarrollo de software, automatización e integraciones tecnológicas de Pachedev.",
            "Case studies in Odoo, software development, automation and technology integrations by Pachedev.",
            "casos de éxito, Odoo, desarrollo de software, automatización",
            "case studies, Odoo, software development, automation",
        ),
        "pdev_website.contact_page": (
            "Contacto | Proyecto de software u Odoo | Pachedev",
            "Contact | Odoo & Software Project | Pachedev",
            "Cuéntame sobre tu proyecto y conversemos sobre la solución tecnológica que necesita tu negocio.",
            "Tell me about your project and let’s discuss the technology solution your business needs.",
            "contacto, proyecto de software, Odoo, automatización",
            "contact, software project, Odoo, automation",
        ),
    }
    for xmlid, metadata in controller_pages.items():
        view = env.ref(xmlid, raise_if_not_found=False)
        if not view:
            continue
        view.update_field_translations(
            "website_meta_title", {"es_MX": metadata[0], "en_US": metadata[1]}
        )
        view.update_field_translations(
            "website_meta_description", {"es_MX": metadata[2], "en_US": metadata[3]}
        )
        view.update_field_translations(
            "website_meta_keywords", {"es_MX": metadata[4], "en_US": metadata[5]}
        )
        view.website_meta_og_img = "/pdev_website/static/src/img/home_hero.webp"
    _logger.info("Pachedev: metadatos SEO de controladores configurados.")


def _seo_description(value, fallback):
    """Normaliza el extracto para resultados de búsqueda sin cortar palabras."""
    description = re.sub(r"\s+", " ", value or fallback or "").strip()
    if len(description) <= 155:
        return description
    shortened = description[:152].rsplit(" ", 1)[0].rstrip()
    return f"{shortened}…"


def clear_sitemap_cache(env):
    """Invalida solo los sitemap generados de los sitios de esta base.

    Odoo conserva el XML durante doce horas. Al cambiar reglas de indexación o
    el dominio canónico, preservar el adjunto anterior dejaría URLs HTTP y
    filtros no indexables expuestos a los crawlers hasta que venza ese plazo.
    """
    Attachment = env["ir.attachment"].sudo()
    for website in env["website"].search([]):
        attachments = Attachment.search(
            [
                ("type", "=", "binary"),
                ("url", "=like", f"/sitemap-{website.id}-%"),
            ]
        )
        attachments.unlink()
    _logger.info("Pachedev: caché de sitemap invalidada.")


def disable_obsolete_seo_overrides(env):
    """Retira una herencia QWeb transitoria sustituida por el controlador."""
    view = env.ref("pdev_website.robots_https_sitemap", raise_if_not_found=False)
    if view and view.active:
        view.write({"active": False})
        _logger.info("Pachedev: override obsoleto de robots.txt desactivado.")


def load_record_translations(env):
    """Traduce al inglés los registros seed (servicios, proyectos, FAQ).

    Los campos son translate=True (model-translated): se pasa el español actual
    en es_MX y el inglés en en_US en la misma operación. Idempotente. Solo toca
    los registros seed conocidos; el resto se traduce desde el backend.
    Ver traducciones en i18n_records.py.
    """
    from .i18n_records import CATEGORIES, FAQS, PROJECTS, SERVICES, TESTIMONIALS

    for group in (SERVICES, PROJECTS, CATEGORIES, FAQS, TESTIMONIALS):
        for xmlid, fields_en in group.items():
            record = env.ref(xmlid, raise_if_not_found=False)
            if not record:
                continue
            rec_es = record.with_context(lang="es_MX")
            for field, en_value in fields_en.items():
                es_value = rec_es[field]
                if not es_value:
                    continue
                record.update_field_translations(
                    field, {"es_MX": es_value, "en_US": en_value}
                )
    _logger.info("Pachedev: traducción EN de registros seed cargada.")


def fix_static_page_urls(env):
    """Fija las URLs (en inglés) de las páginas estáticas ya creadas.

    Las vistas usan noupdate=1, así que un cambio de url en el XML no toca la
    página existente; aquí se corrige en DB de forma idempotente.
    """
    for xmlid, url in STATIC_PAGE_URLS.items():
        page = env.ref(xmlid, raise_if_not_found=False)
        if page and page.url != url:
            page.url = url
    _logger.info("Pachedev: URLs de páginas estáticas en inglés aplicadas.")


def setup_legacy_redirects(env):
    """Crea redirecciones 301 de las rutas viejas (español) a las nuevas (inglés)."""
    Rewrite = env["website.rewrite"]
    website = env["website"].search([], limit=1)
    for old, new in LEGACY_REDIRECTS.items():
        exists = Rewrite.search([("url_from", "=", old), ("redirect_type", "=", "301")], limit=1)
        if exists:
            if exists.url_to != new:
                exists.url_to = new
        else:
            Rewrite.create(
                {
                    "name": f"Pachedev: {old} → {new}",
                    "redirect_type": "301",
                    "url_from": old,
                    "url_to": new,
                    "website_id": website.id,
                }
            )
    _logger.info("Pachedev: redirecciones 301 de rutas legacy creadas.")


def configure_cookie_footer_links(env):
    """Mueve los enlaces nativos de cookies a Legal sin alterar su operación.

    La configuración de consentimientos, Turnstile, GTM y la página elegida en
    Website permanecen bajo control de Odoo. Solo se desactiva la vista que
    inyecta los dos enlaces fuera del footer y se restauran sus URLs nativas.
    """
    View = env["ir.ui.view"].with_context(active_test=False)
    View.search([("key", "=", "website.footer_cookie_policy_link")]).write(
        {"active": False}
    )
    # Revertimos exclusivamente la redirección antigua del módulo para que la
    # barra y Legal usen de nuevo el endpoint nativo configurado por Odoo.
    for view in View.search([("key", "=", "website.cookies_bar")]):
        if view.arch and 'href="/cookies"' in view.arch:
            view.write(
                {"arch": view.arch.replace('href="/cookies"', 'href="/website/cookie-policy"')}
            )
    _logger.info("Pachedev: enlaces de cookies integrados al footer Legal.")


def customize_cookie_policy_hero(env):
    """Sustituye solo el mockup inicial de Odoo por la ilustración Pachedev.

    La página es nativa de Website y su vista puede tener una copia por sitio.
    La sustitución es conservadora: si la imagen ya fue cambiada en el editor,
    no se sobrescribe la elección de la persona administradora.
    """
    View = env["ir.ui.view"].with_context(active_test=False)
    for view in View.search([("key", "=", "website.cookie_policy")]):
        arch = view.arch_db
        if not arch or (
            COOKIE_POLICY_DEFAULT_IMAGE not in arch
            and COOKIE_POLICY_DEFAULT_MOBILE_IMAGE not in arch
        ):
            continue
        arch = arch.replace(COOKIE_POLICY_DEFAULT_IMAGE, COOKIE_POLICY_HERO_IMAGE)
        # El teléfono es un segundo bloque del snippet `s_cta_mockups`; solo
        # se elimina mientras conserve la imagen de muestra de Odoo.
        if COOKIE_POLICY_DEFAULT_MOBILE_IMAGE in arch:
            arch = re.sub(
                r"\s*<div\b(?=[^>]*\bo_snippet_mobile_invisible\b)[\s\S]*?</div>\s*",
                "\n",
                arch,
                count=1,
            )
        view.write({"arch_db": arch})
    _logger.info("Pachedev: portada de Política de cookies normalizada.")


def load_content_translations(env):
    """Carga la traducción al inglés del contenido estático (navegación y páginas).

    El idioma base de la BD es en_US y el contenido fuente está en español; para
    no romper el idioma por defecto, cada término se fija en es_MX (español) y se
    coloca en en_US (inglés) en la misma operación. Idempotente: re-ejecutable.
    Ver términos en i18n_content.py.
    """
    from .i18n_content import MENU, PAGES

    # Reemplazo del más largo al más corto para evitar colisiones por subcadena
    # (ej. "Servicios" dentro de "Servicios principales").
    sorted_terms = sorted(PAGES.items(), key=lambda kv: len(kv[0]), reverse=True)
    # Búsqueda por término completo con espacios normalizados: los párrafos en
    # las plantillas traen saltos de línea/sangría, así que el término extraído
    # no coincide literalmente con la clave de una sola línea.
    norm_map = {" ".join(k.split()): v for k, v in PAGES.items()}
    translated_values = {" ".join(value.split()) for value in PAGES.values()}

    def _apply_terms(record, field):
        """Campos model_terms (arch_db).

        Dos estrategias:
        1) término completo (normalizando espacios) — cubre párrafos multilínea;
        2) sustitución por subcadena preservando el markup — cubre elementos
           inline como `<span class="pdev-badge">Texto</span>`.
        """
        # Odoo 20 almacena los términos traducibles de los campos HTML con
        # `en_US` como fuente técnica, aunque el contenido inicial sea español.
        # Leerlos mediante la API ORM evita que los cambios de xml_translate()
        # dejen la rutina sin términos que actualizar.
        terms, _context = record.get_field_translations(field, langs=["en_US", "es_MX"])
        es_map, en_map = {}, {}
        for term in {item["source"] for item in terms}:
            norm = " ".join(term.split())
            # Tras una ejecución previa, Odoo conserva el valor en inglés
            # como fuente técnica. No debe volver a pasar por la sustitución
            # parcial: por ejemplo, "Rol" dentro de "Role" produciría
            # erróneamente "Rolee".
            plain_norm = " ".join(re.sub(r"<[^>]+>", " ", term).split())
            if plain_norm in translated_values:
                continue
            if norm in norm_map:
                es_map[term] = term
                en_map[term] = norm_map[norm]
                continue
            en_term = term
            for es, en in sorted_terms:
                if es in en_term:
                    en_term = en_term.replace(es, en)
            if en_term != term:
                es_map[term] = term
                en_map[term] = en_term
        if en_map:
            record.update_field_translations(
                field,
                {"es_MX": es_map, "en_US": en_map},
                source_lang="en_US",
            )

    # Menú del sitio — name es campo model-translated (acepta str por idioma)
    website = env["website"].search([], limit=1)
    for menu in website.menu_id.child_id:
        if menu.name in MENU:
            menu.update_field_translations(
                "name", {"es_MX": menu.name, "en_US": MENU[menu.name]}
            )

    # Los títulos de website.page son campos model-translated (a diferencia
    # del `name` técnico de una plantilla QWeb) y alimentan el <title> de las
    # páginas estáticas.
    page_titles = {
        "pdev_website.page_sobre_mi": "About",
        "pdev_website.page_aviso_privacidad": "Privacy Policy",
        "pdev_website.page_terminos": "Terms & Conditions",
        "pdev_website.page_cookies": "Cookie Policy",
    }
    for xmlid, title_en in page_titles.items():
        page = env.ref(xmlid, raise_if_not_found=False)
        if page:
            title_es = page.with_context(lang="es_MX").name
            page.update_field_translations(
                "name", {"es_MX": title_es, "en_US": title_en}
            )

    # Vistas de contenido: home, footer, Sobre mí, legales y las plantillas
    # estáticas de servicios / portfolio / contacto.
    view_keys = [
        "website.homepage",
        "pdev_website.template_footer_pachedev",
        "pdev_website.page_sobre_mi",
        "pdev_website.page_aviso_privacidad",
        "pdev_website.page_terminos",
        "pdev_website.page_cookies",
        "pdev_website.services_index",
        "pdev_website.service_detail",
        "pdev_website.process_steps",
        "pdev_website.portfolio_index",
        "pdev_website.portfolio_detail",
        "pdev_website.project_card",
        "pdev_website.contact_page",
        "pdev_website.contact_thanks",
        # Snippets reutilizados vía t-call (sus términos viven en su propio arch)
        "pdev_website.s_pdev_cta_banner",
        "pdev_website.home_testimonials",
        "pdev_website.home_projects",
        "pdev_website.home_services",
        # Plantillas del blog (pdev_blog) — si el módulo está instalado
        "pdev_blog.blog_index_hero",
        "pdev_blog.pdev_blog_header",
        "pdev_blog.pdev_blog_post_info",
        "pdev_blog.blog_sidebar_popular",
    ]
    views = env["ir.ui.view"]
    for key in view_keys:
        views |= env["ir.ui.view"].with_context(active_test=False).search([("key", "=", key)])
    for view in views:
        _apply_terms(view, "arch_db")

    # Blog: el subtítulo es un campo model-translated de blog.blog
    # website_blog puede no estar cargado aún (lo trae pdev_blog).
    blog = env["blog.blog"].search([], limit=1) if "blog.blog" in env else None
    if blog and blog.subtitle:
        norm = " ".join(blog.subtitle.split())
        if norm in norm_map:
            blog.update_field_translations(
                "subtitle", {"es_MX": blog.subtitle, "en_US": norm_map[norm]}
            )

    _logger.info("Pachedev: traducción EN del contenido estático cargada.")


def setup_languages(env):
    """Activa inglés (en_US) además del español base y lo habilita en el sitio.

    El sitio es multilingüe: contenido base en español (es_MX) e inglés
    disponible vía el selector de idioma del header/footer. El contenido de los
    modelos pdev_* y de las vistas se traduce campo por campo desde el backend
    o el editor web por idioma.
    """
    env["res.lang"]._activate_lang("en_US")
    website = env["website"].search([], limit=1)
    es_lang = env["res.lang"]._lang_get("es_MX")
    en_lang = env["res.lang"]._lang_get("en_US")
    if es_lang and es_lang not in website.language_ids:
        website.write({"language_ids": [(4, es_lang.id)]})
    if en_lang and en_lang not in website.language_ids:
        website.write({"language_ids": [(4, en_lang.id)]})
    # Es-MX es el idioma principal del sitio. Sin esta bandera, Odoo puede
    # cambiar /es a /en conforme al idioma del navegador, incluso cuando el
    # visitante eligió la URL en español explícitamente.
    if es_lang:
        website.write({"default_lang_id": es_lang.id, "auto_redirect_lang": False})
        # En Odoo 20 el contexto inicial de una petición pública toma el idioma
        # del usuario público antes que el default_lang_id del sitio. Alinear
        # ambos evita que /es se canonicé a /en en una instalación nueva.
        website.user_id.with_context(lang=False).write({"lang": "es_MX"})
    _logger.info("Pachedev: español (es_MX) predeterminado e inglés (en_US) habilitado.")



def load_homepage_content(env):
    """Escribe el contenido de data/pages/homepage.html en la página '/'.

    Idempotente: puede re-ejecutarse desde odoo shell tras editar el HTML.
    Sobrescribe el contenido de la homepage del sitio.
    """
    html_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "data", "pages", "homepage.html"
    )
    with open(html_path, encoding="utf-8") as f:
        content = f.read()
    # Solo la copia del sitio (COW), marcada como personalizada: si se escribe
    # también en la vista genérica website.homepage, una actualización de
    # website la recarga vacía y la replica a la copia por ser idénticas.
    website = env["website"].search([], limit=1)
    View = env["ir.ui.view"].with_context(website_id=website.id)
    View.search([("key", "=", "website.homepage")], limit=1).write(
        {"arch_db": HOMEPAGE_ARCH % content}
    )
    specific = env["ir.ui.view"].search(
        [("key", "=", "website.homepage"), ("website_id", "=", website.id)], limit=1
    )
    specific.with_context(no_cow=True).write({"arch_updated": True})
    _logger.info("Pachedev homepage content loaded into view %s.", specific.id)



def setup_website_menu(env):
    """Deja el menú principal del sitio exactamente como en los mockups."""
    website = env["website"].search([], limit=1)
    top_menu = website.menu_id
    if not top_menu:
        return
    wanted_urls = {url for _, url, _ in SITE_MENU}
    # Elimina entradas default (Home, Contact us, Shop…) que no están en el plan
    top_menu.child_id.filtered(lambda m: m.url not in wanted_urls).unlink()
    for name, url, sequence in SITE_MENU:
        values = {"name": name, "url": url, "sequence": sequence}
        # `website_blog` puede crear su propia entrada /blog después de que el
        # hook inicial haya corrido. Conservamos una sola entrada por URL: de
        # otro modo aparecen dos enlaces Blog en el encabezado.
        matches = top_menu.child_id.filtered(lambda m: m.url == url)
        if matches:
            menu = matches[:1]
            menu.write(values)
            (matches - matches[:1]).unlink()
        else:
            menu = env["website.menu"].create(
                {**values, "parent_id": top_menu.id, "website_id": website.id}
            )
        menu.update_field_translations(
            "name", {"es_MX": name, "en_US": SITE_MENU_EN[name]}
        )
    _logger.info("Pachedev website menu configured.")
