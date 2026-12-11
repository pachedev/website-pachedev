# -*- coding: utf-8 -*-
import logging
import os
import re

_logger = logging.getLogger(__name__)

# Artículo de bienvenida — fuente en docs/blogs/bienvenido-a-pachedev.md
WELCOME_POST = {
    "file": "bienvenido-a-pachedev.html",
    "name": "Bienvenido a Pachedev: por qué decidí crear este espacio",
    "subtitle": "La historia detrás de Pachedev y la visión con la que nace este espacio.",
    "teaser": (
        "Conoce la historia detrás de Pachedev, el espacio donde comparto experiencias "
        "reales sobre desarrollo de software, arquitectura, cloud, Odoo e inteligencia "
        "artificial."
    ),
    "meta_title": "Bienvenido a Pachedev: software, Odoo y automatización",
    "meta_description": (
        "Conoce por qué nace Pachedev: experiencias reales sobre desarrollo de software, "
        "arquitectura, Odoo, automatización, cloud e inteligencia artificial."
    ),
    "meta_keywords": (
        "Pachedev, Gerardo Pacheco, desarrollo de software, Odoo, automatización, "
        "arquitectura de software"
    ),
    # Excepción explícita a la migración sin datos: se preservan del artículo
    # público v19 su fecha de publicación y sus visualizaciones acumuladas.
    "published_date": "2026-07-24 20:15:39",
    "visits": 339,
    # Autor visible del artículo (no OdooBot). Se resuelve por login.
    "author_login": "admin@pachedev.com",
    # cover_properties = default de Odoo (website.cover_properties.mixin). NO usar
    # `cover_auto` ni llaves inválidas: colapsan la zona de portada y dejan la
    # herramienta de Portada del editor inaccesible. Sin imagen (background-image
    # 'none'), el header pdev muestra el estilo limpio; al añadir imagen desde el
    # editor, pasa al header split. Ver templates.xml (pdev_blog_header).
    "cover_properties": (
        '{"background_color_class": "o_cc3", "background-image": "none", '
        '"opacity": "0.2", "resize_class": "o_half_screen_height"}'
    ),
    "tags": [
        "Pachedev",
        "Desarrollo de Software",
        "Arquitectura de Software",
        "Odoo",
        "Cloud",
        "Inteligencia Artificial",
    ],
    # ── Traducción EN (idioma base de la BD = en_US; fuente = español) ──────
    "file_en": "bienvenido-a-pachedev.en.html",
    "name_en": "Welcome to Pachedev: why I decided to create this space",
    "subtitle_en": "The story behind Pachedev and the vision this space is born with.",
    "teaser_en": (
        "Discover the story behind Pachedev, the space where I share real "
        "experiences about software development, architecture, cloud, Odoo and "
        "artificial intelligence."
    ),
    "meta_title_en": "Welcome to Pachedev: software, Odoo & automation",
    "meta_description_en": (
        "Discover why Pachedev exists: practical insight into software development, "
        "architecture, Odoo, automation, cloud and artificial intelligence."
    ),
    "meta_keywords_en": (
        "Pachedev, Gerardo Pacheco, software development, Odoo, automation, "
        "software architecture"
    ),
}

# El registro inicial de `website_blog` se crea con contenido editorial de
# ejemplo ("Viaje", portada de playa y copy en inglés), aun sin datos demo.
# Se convierte en la categoría editorial real de Pachedev durante la
# inicialización, igual que el único artículo versionado de este módulo.
BLOG_VALUES = {
    "name": "Blog",
    "subtitle": (
        "Ideas, experiencias y conocimiento sobre Odoo, desarrollo de software, "
        "automatización, cloud y buenas prácticas."
    ),
    "website_meta_title": "Blog de Odoo, software y automatización | Pachedev",
    "website_meta_description": (
        "Artículos de Gerardo Pacheco sobre Odoo, desarrollo de software, "
        "automatización, cloud y arquitectura."
    ),
    "website_meta_keywords": "Pachedev, Odoo, desarrollo de software, cloud, automatización",
    "cover_properties": '{"background-image": "none", "background_color_class": "o_cc2"}',
}

BLOG_VALUES_EN = {
    "name": "Blog",
    "subtitle": (
        "Ideas, experiences and knowledge about Odoo, software development, "
        "automation, cloud and best practices."
    ),
    "website_meta_title": "Odoo, Software & Automation Blog | Pachedev",
    "website_meta_description": (
        "Articles by Gerardo Pacheco about Odoo, software development, "
        "automation, cloud and architecture."
    ),
}


def load_blog_posts(env):
    """Post init hook — escribe el contenido de los artículos de Pachedev.

    Idempotente y re-ejecutable desde `odoo shell` tras editar el HTML:

        env['ir.module.module']  # noqa
        from odoo.addons.pdev_blog.hooks import load_blog_posts
        load_blog_posts(env)

    Sobrescribe el contenido del artículo en la BD, así que cualquier edición
    hecha desde el editor de Website se pierde al re-ejecutarlo: el HTML del
    módulo es la fuente de verdad.
    """
    setup_blog_options(env)
    setup_blog(env)
    load_welcome_post(env)
    translate_welcome_post(env)
    translate_blog_tags(env)
    translate_blog_view_terms(env)


# Estado deseado de las opciones del detalle del blog (clave de vista → activo).
# Se aplican a TODAS las copias (genérica + website-specific/COW), porque un
# simple <record> sobre la vista genérica no toca las copias por website.
BLOG_POST_OPTIONS = {
    # Header "Title Above Cover" activo: envuelve #title en un .container y
    # suprime el breadcrumb del área de contenido (el header pdev lo renderiza
    # arriba). El breadcrumb sí lo controla el usuario con "Ruta de navegación".
    "website_blog.opt_blog_post_regular_cover": True,
    # Estructura y lateral equivalentes al detalle v19: breadcrumb, autor,
    # compartir y etiquetas. Se quita el índice automático, que no existía en
    # ese diseño y ocupaba el espacio lateral sin aportar metadatos del post.
    "website_blog.opt_blog_post_breadcrumb": True,
    "website_blog.opt_blog_post_toc_display": False,
    "website_blog.opt_blog_post_sidebar": True,
    # Los bloques laterales introducidos por Odoo 20 añaden una fecha de
    # actualización, títulos sin traducir y seis redes. El detalle editorial
    # de Pachedev mantiene su lateral propio, equivalente al de v19.
    "website_blog.opt_blog_post_author_avatar_display": False,
    "website_blog.opt_blog_post_share_links_display": False,
    "website_blog.opt_blog_post_tags_display": False,
    "website_blog.opt_blog_post_large_container": True,
    # El detalle usa su propia cabecera y no debe duplicar la portada nativa.
    # En cambio, el listado sí debe mostrar la imagen de cada artículo para
    # conservar las tarjetas editoriales y reflejar las portadas elegidas en
    # el editor de Website.
    "website_blog.opt_blog_cover_post": False,
    "website_blog.opt_blog_cover_post_fullwidth_design": False,
    "website_blog.opt_blog_promoted_post": False,
    "website_blog.opt_posts_loop_show_cover": True,
}


def setup_blog_options(env):
    """Fija el estado de las opciones del detalle del blog (idempotente).

    Necesario porque estas opciones tienen copias por website (COW) que no se
    actualizan con un <record> sobre la vista genérica.
    """
    View = env["ir.ui.view"].with_context(active_test=False)
    for key, active in BLOG_POST_OPTIONS.items():
        views = View.search([("key", "=", key)])
        if views:
            views.filtered(lambda v: v.active != active).write({"active": active})
    _logger.info("Pachedev blog: opciones del detalle fijadas %s.", BLOG_POST_OPTIONS)


def setup_blog(env):
    """Normaliza el blog inicial de Odoo con identidad y SEO de Pachedev."""
    blog = env["blog.blog"].search([], order="id", limit=1)
    if not blog:
        _logger.warning("Pachedev blog: no existe ningún blog.blog; no se configuró.")
        return
    blog.write(BLOG_VALUES)
    for field, en_value in BLOG_VALUES_EN.items():
        blog.update_field_translations(
            field, {"es_MX": BLOG_VALUES[field], "en_US": en_value}
        )
    _logger.info("Pachedev blog: categoría editorial configurada (id=%s).", blog.id)


def _read_post_html(filename):
    path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "data", "posts", filename
    )
    with open(path, encoding="utf-8") as f:
        return f.read()


def _get_tags(env, names):
    """Devuelve (creando si hace falta) los blog.tag por nombre."""
    Tag = env["blog.tag"]
    tags = Tag.browse()
    for name in names:
        tag = Tag.search([("name", "=", name)], limit=1)
        if not tag:
            tag = Tag.create({"name": name})
        tags |= tag
    return tags


def load_welcome_post(env):
    """Reescribe el único artículo existente del blog con el de bienvenida.

    Reemplaza los campos editoriales, pero conserva una portada configurada
    desde el editor. El slug de la URL se deriva del título, así que la URL anterior
    deja de existir: es intencional, no se crea redirección 301.

    Si el blog está vacío crea el artículo; si hay más de uno, solo actualiza
    el que ya lleva este título (para no pisar artículos posteriores).
    """
    Post = env["blog.post"]
    posts = Post.with_context(active_test=False).search([], order="id")
    post = None
    if len(posts) == 1:
        post = posts
    elif posts:
        post = posts.filtered(lambda p: p.name == WELCOME_POST["name"])[:1]
        if not post:
            _logger.warning(
                "Pachedev blog: %s artículos existentes y ninguno es '%s'; "
                "no se sobrescribe nada.",
                len(posts),
                WELCOME_POST["name"],
            )
            return

    values = {
        "name": WELCOME_POST["name"],
        "subtitle": WELCOME_POST["subtitle"],
        "content": _read_post_html(WELCOME_POST["file"]),
        "teaser_manual": WELCOME_POST["teaser"],
        "website_meta_title": WELCOME_POST["meta_title"],
        "website_meta_description": WELCOME_POST["meta_description"],
        "website_meta_keywords": WELCOME_POST["meta_keywords"],
        "tag_ids": [(6, 0, _get_tags(env, WELCOME_POST["tags"]).ids)],
        "published_date": WELCOME_POST["published_date"],
        "visits": WELCOME_POST["visits"],
        "is_published": True,
    }

    # Autor = Gerardo Pacheco (admin@pachedev.com), no OdooBot.
    author = env["res.users"].search(
        [("login", "=", WELCOME_POST["author_login"])], limit=1
    )
    if author:
        values["author_id"] = author.partner_id.id

    if post:
        post.write(values)
        _logger.info("Pachedev blog: artículo de bienvenida actualizado (id=%s).", post.id)
        return

    blog = env["blog.blog"].search([], limit=1)
    if not blog:
        _logger.warning("Pachedev blog: no existe ningún blog.blog; artículo no creado.")
        return
    # La portada nace vacía en una instalación limpia, pero una portada elegida
    # desde el editor (o recuperada de v19) no se vuelve a borrar al reejecutar
    # el seed de contenido.
    post = Post.create(
        {**values, "cover_properties": WELCOME_POST["cover_properties"], "blog_id": blog.id}
    )
    _logger.info("Pachedev blog: artículo de bienvenida creado (id=%s).", post.id)


def translate_welcome_post(env):
    """Carga la traducción EN del artículo de bienvenida (idempotente).

    El idioma base de la BD es en_US y el contenido fuente está en español, así
    que cada campo se fija en es_MX (español) y se coloca en en_US (inglés) en
    la misma llamada. Los campos char/text (name, subtitle, teaser, meta) son
    model-translated (string por idioma). `content` es un campo HTML model_terms
    (html_translate): se emparejan los términos ES/EN por posición (el .en.html
    replica la estructura del .html), usando xml_translate para extraerlos.
    """
    from odoo.tools.translate import xml_translate

    post = env["blog.post"].with_context(active_test=False).search(
        [("name", "=", WELCOME_POST["name"])], order="id", limit=1
    )
    if not post:
        _logger.warning("Pachedev blog: no se encontró el artículo para traducir.")
        return

    # Campos char/text (model-translated): string por idioma.
    simple_fields = {
        "name": WELCOME_POST["name_en"],
        "subtitle": WELCOME_POST["subtitle_en"],
        "teaser_manual": WELCOME_POST["teaser_en"],
        "website_meta_title": WELCOME_POST["meta_title_en"],
        "website_meta_description": WELCOME_POST["meta_description_en"],
        "website_meta_keywords": WELCOME_POST["meta_keywords_en"],
    }
    for field, en_value in simple_fields.items():
        es_value = post.with_context(lang="es_MX")[field]
        if es_value:
            post.update_field_translations(
                field, {"es_MX": es_value, "en_US": en_value}
            )

    # content (HTML model_terms): emparejar términos ES/EN por posición.
    es_html = post.with_context(lang="es_MX").content or ""
    en_html = _read_post_html(WELCOME_POST["file_en"])
    es_terms, en_terms = [], []
    xml_translate(lambda t: es_terms.append(t) or t, es_html)
    xml_translate(lambda t: en_terms.append(t) or t, en_html)
    if len(es_terms) != len(en_terms):
        _logger.warning(
            "Pachedev blog: términos ES(%s) != EN(%s); no se traduce el contenido. "
            "El .en.html debe replicar la estructura del .html.",
            len(es_terms),
            len(en_terms),
        )
        return
    es_map = {t: t for t in es_terms}
    en_map = {es: en for es, en in zip(es_terms, en_terms)}
    post.update_field_translations("content", {"es_MX": es_map, "en_US": en_map})

    # Odoo serializa las etiquetas vacías del HTML guardado como <i></i>,
    # mientras que xml_translate recibe <i/> desde el archivo. Se vuelven a
    # asociar los términos por una forma normalizada y se preserva el markup
    # almacenado: así se traducen CTA, puntos clave y cualquier bloque que
    # combine un icono con texto sin sustituir el snippet completo.
    def normalize_void_markup(term):
        return re.sub(
            r"<([a-zA-Z][\w:-]*)([^>]*)></\1>", r"<\1\2/>", term
        )

    def text_without_markup(term):
        return re.sub(r"<[^>]+>", "", term)

    translated_terms = {
        normalize_void_markup(es_term): en_term
        for es_term, en_term in zip(es_terms, en_terms)
    }
    stored_terms, _context = post.get_field_translations(
        "content", langs=["es_MX", "en_US"]
    )
    stored_es_map, stored_en_map = {}, {}
    for term in stored_terms:
        source = term.get("source", "")
        target_template = translated_terms.get(normalize_void_markup(source))
        if not target_template:
            continue
        source_text = text_without_markup(source)
        target_text = text_without_markup(target_template)
        if not source_text or source_text not in source:
            continue
        target = source.replace(source_text, target_text)
        if target != source:
            stored_es_map[source] = source
            stored_en_map[source] = target
    if stored_en_map:
        post.update_field_translations(
            "content",
            {"es_MX": stored_es_map, "en_US": stored_en_map},
            source_lang="en_US",
        )
    _logger.info("Pachedev blog: traducción EN del artículo cargada.")


# Términos de las plantillas del blog (source en español) → inglés. Se fijan en
# el arch_db de las vistas para que el cambio de idioma los resuelva SOLO, sin
# depender del hook de pdev_website. Self-contained en pdev_blog.
BLOG_VIEW_TERMS = {
    "pdev_blog.pdev_blog_header": {
        "Volver al blog": "Back to blog",
        "por": "by",
        "min de lectura": "min read",
    },
    "pdev_blog.pdev_blog_post_sidebar": {
        "Compartir": "Share",
        "Etiquetas": "Tags",
    },
    "pdev_blog.pdev_blog_post_info": {"min de lectura": "min read"},
    "pdev_blog.pdev_blog_toc": {"En esta página": "On this page"},
    "pdev_blog.s_pdev_blog_callout": {
        "Nota": "Note",
        "Texto de la nota: un matiz, una advertencia o un dato que complementa el párrafo anterior sin interrumpir la lectura.": (
            "Note text: a nuance, a warning or information that complements the previous "
            "paragraph without interrupting the reading."
        ),
    },
    "pdev_blog.s_pdev_blog_cta": {
        "¿Tienes un proyecto en mente?": "Do you have a project in mind?",
        "Cuéntame qué necesitas y vemos cómo resolverlo.": (
            "Tell me what you need and let's see how we can solve it."
        ),
        "Hablemos": "Let's talk",
    },
    "pdev_blog.s_pdev_blog_faq": {
        "Primera pregunta frecuente": "First frequently asked question",
        "Segunda pregunta frecuente": "Second frequently asked question",
        "Tercera pregunta frecuente": "Third frequently asked question",
        "Respuesta breve y directa, de dos o tres líneas.": (
            "A brief and straightforward answer, in two or three lines."
        ),
    },
    "pdev_blog.s_pdev_blog_key_points": {
        "Puntos clave": "Key points",
        "Primera idea que el lector debe llevarse.": (
            "First idea the reader should take away."
        ),
        "Segunda idea, redactada en una sola línea.": (
            "Second idea, written in a single line."
        ),
        "Tercera idea: el porqué detrás de la decisión.": (
            "Third idea: the reasoning behind the decision."
        ),
    },
    "pdev_blog.s_pdev_blog_steps": {
        "Primer paso": "First step",
        "Segundo paso": "Second step",
        "Tercer paso": "Third step",
        "Cuarto paso": "Fourth step",
        "Una línea que explica qué ocurre en esta etapa.": (
            "One line explaining what happens at this stage."
        ),
    },
    "pdev_blog.s_pdev_blog_toc": {
        "Tabla de contenidos": "Table of contents",
        "Introducción": "Introduction",
        "Primera sección": "First section",
        "Segunda sección": "Second section",
        "Conclusión": "Conclusion",
    },
    "pdev_blog.s_pdev_blog_topic_cards": {
        "Primer grupo": "First group",
        "Segundo grupo": "Second group",
        "Primer elemento": "First item",
        "Segundo elemento": "Second item",
        "Tercer elemento": "Third item",
    },
}


BLOG_TAGS_EN = {
    "Pachedev": "Pachedev",
    "Desarrollo de Software": "Software Development",
    "Arquitectura de Software": "Software Architecture",
    "Odoo": "Odoo",
    "Cloud": "Cloud",
    "Inteligencia Artificial": "Artificial Intelligence",
}


def translate_blog_tags(env):
    """Fija los nombres EN de las etiquetas editoriales de Pachedev."""
    Tag = env["blog.tag"].with_context(active_test=False)
    for es_name, en_name in BLOG_TAGS_EN.items():
        tag = Tag.with_context(lang="es_MX").search([("name", "=", es_name)], limit=1)
        if tag:
            tag.update_field_translations(
                "name", {"es_MX": es_name, "en_US": en_name}
            )
    _logger.info("Pachedev blog: etiquetas EN cargadas.")


def translate_blog_view_terms(env):
    """Fija la traducción EN de los términos de las vistas del blog (idempotente).

    `arch_db` es un campo model_terms (html_translate). Se extraen los términos
    reales con xml_translate (traen el markup inline alrededor del texto) y se
    sustituye el término español por el inglés dentro de cada uno. Se aplica en
    es_MX (español) y en_US (inglés) en la misma llamada.
    """
    from odoo.tools.translate import xml_translate

    View = env["ir.ui.view"].with_context(active_test=False)
    for key, term_map in BLOG_VIEW_TERMS.items():
        for view in View.search([("key", "=", key)]):
            source = view.with_context(lang="es_MX").arch_db or ""
            terms = []
            xml_translate(lambda t: terms.append(t) or t, source)
            es_map, en_map = {}, {}
            for term in set(terms):
                en_term = term
                for es, en in term_map.items():
                    if es in en_term:
                        en_term = en_term.replace(es, en)
                    # Las frases de los snippets pueden conservar saltos e
                    # indentación del XML. Se comparan normalizadas, pero se
                    # retiene la sangría exterior del término almacenado.
                    elif " ".join(es.split()) in " ".join(en_term.split()):
                        leading = en_term[: len(en_term) - len(en_term.lstrip())]
                        trailing = en_term[len(en_term.rstrip()) :]
                        en_term = f"{leading}{en}{trailing}"
                if en_term != term:
                    es_map[term] = term
                    en_map[term] = en_term
            if en_map:
                view.update_field_translations(
                    "arch_db", {"es_MX": es_map, "en_US": en_map}
                )
    _logger.info("Pachedev blog: términos EN de las vistas del blog cargados.")
