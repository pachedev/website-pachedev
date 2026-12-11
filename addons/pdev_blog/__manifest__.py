# -*- coding: utf-8 -*-
{
    "name": "Pachedev - Blog",
    "category": "Website/Website",
    "version": "20.0.1.0.2",
    "author": "Pachedev",
    "maintainer": "Pachedev",
    "company": "Pachedev",
    "website": "https://pachedev.com",
    "summary": """
        Extensiones del blog: tiempo de lectura, populares, sidebar y estilos de marca.
    """,
    "description": """
        Extiende website_blog según los mockups del sitio:

        * Tiempo de lectura calculado por artículo, visible en listado y detalle.
        * Sección "Artículos populares" (por visitas) en el sidebar.
        * Activa sidebar, listado con cards y "leer siguiente" del blog estándar.
        * Estilos alineados a los design tokens de pdev_theme.
        * Contenido de los artículos versionado en data/posts/*.html y cargado
          en la BD por el post_init_hook (re-ejecutable desde odoo shell).
        * Snippets de contenido reutilizables para redactar artículos (índice,
          puntos clave, nota, pasos, tarjetas, código, FAQ y CTA).
    """,
    "depends": ["website_blog", "pdev_website"],
    "data": [
        "views/templates.xml",
        # Snippets del blog (definición antes del registro en el panel)
        "views/snippets/s_pdev_blog_toc.xml",
        "views/snippets/s_pdev_blog_key_points.xml",
        "views/snippets/s_pdev_blog_callout.xml",
        "views/snippets/s_pdev_blog_steps.xml",
        "views/snippets/s_pdev_blog_topic_cards.xml",
        "views/snippets/s_pdev_blog_code.xml",
        "views/snippets/s_pdev_blog_faq.xml",
        "views/snippets/s_pdev_blog_cta.xml",
        "views/snippets.xml",
        "menus/menus.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "pdev_blog/static/src/scss/blog.scss",
            "pdev_blog/static/src/scss/blog_snippets.scss",
        ],
    },
    "images": ["static/description/icon.png"],
    "license": "Other proprietary",
    "installable": True,
    "auto_install": False,
    "application": False,
    "post_init_hook": "load_blog_posts",
}
