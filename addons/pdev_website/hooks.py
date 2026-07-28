# -*- coding: utf-8 -*-
import logging
import os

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
    ("Blog", "/blog", 40),
    # CTA del header (mockup): se estiliza como botón vía .pdev CSS
    ("Hablemos", "/contact", 50),
]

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
    # Página nativa de Odoo (barra de cookies) que ya no usamos: unificamos en /cookies
    "/cookie-policy": "/cookies",
}


def apply_pachedev_theme_values(env):
    """Post init hook — activa la paleta 'pachedev-1' y la tipografía Inter.

    Usa el mismo mecanismo que el panel de personalización del editor de
    Website (customización SCSS persistida en ir.attachment), por lo que el
    resultado es idéntico a configurarlo manualmente y sobrevive
    actualizaciones de Theme Prime.
    """
    env["website.assets"].make_scss_customization(
        "/website/static/src/scss/options/user_values.scss",
        {
            "color-palettes-name": "'pachedev-1'",
            "font": "'Inter'",
            "headings-font": "'Inter'",
            "navbar-font": "'Inter'",
            "buttons-font": "'Inter'",
            "font-size-base": "1rem",
            "link-underline": "'never'",
            "logo-height": "2.25rem",
            # Odoo ya provee su back-to-top (footer-scrolltop); sin duplicado
            "tp-back-to-top": "false",
        },
    )
    _logger.info("Pachedev theme values applied (palette pachedev-1, font Inter).")
    setup_languages(env)
    disable_theme_prime_extras(env)
    fix_static_page_urls(env)
    setup_legacy_redirects(env)
    fix_cookie_policy_link(env)
    load_homepage_content(env)
    load_footer_content(env)
    setup_website_menu(env)
    load_content_translations(env)
    load_record_translations(env)


def load_record_translations(env):
    """Traduce al inglés los registros seed (servicios, proyectos, FAQ).

    Los campos son translate=True (model-translated): se pasa el español actual
    en es_MX y el inglés en en_US en la misma operación. Idempotente. Solo toca
    los registros seed conocidos; el resto se traduce desde el backend.
    Ver traducciones en i18n_records.py.
    """
    from .i18n_records import FAQS, PROJECTS, SERVICES, TESTIMONIALS

    for group in (SERVICES, PROJECTS, FAQS, TESTIMONIALS):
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


def fix_cookie_policy_link(env):
    """Repunta el enlace de la barra de cookies de Odoo a nuestra /cookies.

    La vista nativa `website.cookies_bar` enlaza a `/cookie-policy` (página
    nativa que no usamos). Reemplazamos la URL en todas las copias y slots de
    idioma para evitar el enlace roto (404) que además rompe el panel de SEO.
    """
    views = env["ir.ui.view"].with_context(active_test=False).search(
        [("key", "=", "website.cookies_bar")]
    )
    for view in views:
        if view.arch and "/cookie-policy" in view.arch:
            view.write({"arch": view.arch.replace("/cookie-policy", "/cookies")})
    _logger.info("Pachedev: enlace de barra de cookies repuntado a /cookies.")


def load_content_translations(env):
    """Carga la traducción al inglés del contenido estático (navegación y páginas).

    El idioma base de la BD es en_US y el contenido fuente está en español; para
    no romper el idioma por defecto, cada término se fija en es_MX (español) y se
    coloca en en_US (inglés) en la misma operación. Idempotente: re-ejecutable.
    Ver términos en i18n_content.py.
    """
    from odoo.tools.translate import xml_translate

    from .i18n_content import MENU, PAGES

    # Reemplazo del más largo al más corto para evitar colisiones por subcadena
    # (ej. "Servicios" dentro de "Servicios principales").
    sorted_terms = sorted(PAGES.items(), key=lambda kv: len(kv[0]), reverse=True)
    # Búsqueda por término completo con espacios normalizados: los párrafos en
    # las plantillas traen saltos de línea/sangría, así que el término extraído
    # no coincide literalmente con la clave de una sola línea.
    norm_map = {" ".join(k.split()): v for k, v in PAGES.items()}

    def _apply_terms(record, field):
        """Campos model_terms (arch_db).

        Dos estrategias:
        1) término completo (normalizando espacios) — cubre párrafos multilínea;
        2) sustitución por subcadena preservando el markup — cubre elementos
           inline como `<span class="pdev-badge">Texto</span>`.
        """
        source = record.with_context(lang="es_MX")[field] or ""
        terms = []
        xml_translate(lambda t: terms.append(t) or t, source)
        es_map, en_map = {}, {}
        for term in set(terms):
            norm = " ".join(term.split())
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
            record.update_field_translations(field, {"es_MX": es_map, "en_US": en_map})

    # Menú del sitio — name es campo model-translated (acepta str por idioma)
    website = env["website"].search([], limit=1)
    for menu in website.menu_id.child_id:
        if menu.name in MENU:
            menu.update_field_translations(
                "name", {"es_MX": menu.name, "en_US": MENU[menu.name]}
            )

    # Vistas de contenido: home, footer, Sobre mí, legales y las plantillas
    # estáticas de servicios / portfolio / contacto.
    view_keys = [
        "website.homepage",
        "theme_prime.template_footer_style_8",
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
    blog = env["blog.blog"].search([], limit=1)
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
    en_lang = env["res.lang"]._lang_get("en_US")
    if en_lang and en_lang not in website.language_ids:
        website.write({"language_ids": [(4, en_lang.id)]})
    _logger.info("Pachedev: inglés (en_US) activado y habilitado en el sitio.")


def disable_theme_prime_extras(env):
    """Desactiva extras de Theme Prime que no aplican al sitio (config nativa).

    Bottombar móvil (tp-bottombar-component): pensada para ecommerce
    (wishlist, ofertas, categorías); no aporta mientras la tienda esté oculta.
    """
    website = env["website"].search([], limit=1)
    env["dr.theme.config"].save_config(
        website.id, {"json_bottom_bar": {"show_bottom_bar": False}}
    )
    _logger.info("Pachedev: bottombar móvil de Theme Prime desactivada.")


def load_homepage_content(env):
    """Escribe el contenido de data/pages/homepage.html en la página '/'.

    Idempotente: puede re-ejecutarse desde odoo shell tras editar el HTML.
    Sobrescribe el contenido actual de la homepage (COW incluida).
    """
    html_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "data", "pages", "homepage.html"
    )
    with open(html_path, encoding="utf-8") as f:
        content = f.read()
    pages = env["website.page"].with_context(active_test=False).search([("url", "=", "/")])
    for view in pages.view_id:
        view.write({"arch_db": HOMEPAGE_ARCH % content})
    _logger.info("Pachedev homepage content loaded into %s view(s).", len(pages.view_id))


# Contenido de la barra de copyright nativa (el back-to-top nativo se centra
# sobre ella; no debe ocultarse ni sustituirse por una barra propia)
COPYRIGHT_HTML = """
<div class="container py-3">
    <div class="row row-gap-2 justify-content-between align-items-center">
        <div class="col-12 col-md-auto text-center text-md-start">
            <small>© 2026 Pachedev. Todos los derechos reservados.</small>
        </div>
        <div class="col-12 col-md-auto text-center d-flex align-items-center justify-content-center gap-3">
            <t t-if="len(frontend_languages) &gt; 1" t-call="portal.language_selector">
                <t t-set="codes" t-value="True"/>
                <t t-set="no_text" t-value="True"/>
                <t t-set="_div_classes" t-value="'pdev-lang-selector'"/>
                <t t-set="_btn_class" t-value="'btn btn-sm border-0 px-2 fw-semibold'"/>
            </t>
            <small>Hecho con <i class="fa fa-heart text-danger"></i> y código</small>
        </div>
    </div>
</div>
"""


def load_footer_content(env):
    """Escribe data/pages/footer.html dentro del div#footer del footer activo.

    Idempotente: re-ejecutable desde odoo shell tras editar el HTML. Mantiene
    el wrapper del footer de Theme Prime (guidelines: no rehacerlo desde cero)
    y solo reemplaza el contenido editable.
    """
    from lxml import etree, html as lxml_html

    html_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "data", "pages", "footer.html"
    )
    with open(html_path, encoding="utf-8") as f:
        content = f.read()
    views = env["ir.ui.view"].with_context(active_test=False).search(
        [("key", "=", "theme_prime.template_footer_style_8")]
    )
    def _replace_children(element, html_fragment):
        for child in list(element):
            element.remove(child)
        for node in lxml_html.fragments_fromstring(html_fragment):
            if not isinstance(node, str):
                element.append(node)

    for view in views:
        arch = etree.fromstring(view.arch_db)
        containers = arch.xpath("//div[@id='footer']")
        if not containers:
            continue
        _replace_children(containers[0], content)
        # El arch es un diff de herencia: Theme Prime desactiva el container
        # nativo del copyright (t-if=False) e inserta el suyo con "MyCompany"
        # hardcodeado vía <xpath position="after">. Se reemplaza esa inserción.
        for xpath_node in arch.xpath("//xpath[@position='after']"):
            if "o_footer_copyright" in (xpath_node.get("expr") or ""):
                _replace_children(xpath_node, COPYRIGHT_HTML)
        view.write({"arch_db": etree.tostring(arch, encoding="unicode")})
    _logger.info("Pachedev footer content loaded into %s view(s).", len(views))


def setup_website_menu(env):
    """Deja el menú principal del sitio exactamente como en los mockups."""
    website = env["website"].search([], limit=1)
    top_menu = website.menu_id
    if not top_menu:
        return
    wanted_urls = {url for _, url, _ in SITE_MENU}
    # Elimina entradas default (Home, Contact us, Shop…) que no están en el plan
    top_menu.child_id.filtered(lambda m: m.url not in wanted_urls).unlink()
    existing = {m.url: m for m in top_menu.child_id}
    for name, url, sequence in SITE_MENU:
        menu = existing.get(url)
        values = {"name": name, "url": url, "sequence": sequence}
        if menu:
            menu.write(values)
        else:
            env["website.menu"].create(
                {**values, "parent_id": top_menu.id, "website_id": website.id}
            )
    _logger.info("Pachedev website menu configured.")
