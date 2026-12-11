# -*- coding: utf-8 -*-
{
    "name": "Pachedev - Website",
    "category": "Website/Website",
    "version": "20.0.1.0.5",
    "author": "Pachedev",
    "maintainer": "Pachedev",
    "company": "Pachedev",
    "website": "https://pachedev.com",
    "summary": """
        Sitio web Pachedev: identidad visual, servicios, portfolio, contacto y SEO.
    """,
    "description": """
        Módulo único del sitio pachedev.com sobre Odoo 20:

        * Identidad visual: paleta 'pachedev-1', Inter self-hosted, design tokens
          y snippets propios integrados al editor de Website.
        * Servicios: catálogo con landing por servicio (/services) con FAQ,
          casos de éxito y testimonios.
        * Portfolio: proyectos como casos de éxito (/portfolio) con ficha técnica,
          métricas de impacto y aprendizajes.
        * Contacto: formulario propio (/contact) con Cloudflare Turnstile,
          consentimiento de privacidad y pipeline interno de leads con
          conversión manual a CRM (si crm está instalado).
        * Páginas: Inicio, Sobre mí y legales; footer y menú del sitio.

        SEO (GTM, Search Console, sitemap, robots, Open Graph) se gestiona con
        la configuración nativa de Odoo Website, no desde este módulo.

        Todo el backend se administra desde la app Pachedev.
    """,
    "depends": ["website", "mail", "website_cf_turnstile"],
    "data": [
        # Security
        "security/ir.access.csv",
        # Views
        "views/pdev_testimonial_views.xml",
        "views/pdev_service_views.xml",
        "views/pdev_portfolio_views.xml",
        "views/pdev_contact_lead_views.xml",
        # Templates frontend
        "views/service_templates.xml",
        "views/portfolio_templates.xml",
        "views/contact_templates.xml",
        "views/home_testimonials.xml",
        "views/home_projects.xml",
        "views/home_services.xml",
        "views/header_footer.xml",
        "views/seo_templates.xml",
        # Snippets
        "views/snippets/s_pdev_hero.xml",
        "views/snippets/s_pdev_section_heading.xml",
        "views/snippets/s_pdev_service_cards.xml",
        "views/snippets/s_pdev_stats_band.xml",
        "views/snippets/s_pdev_cta_banner.xml",
        "views/snippets.xml",
        # Páginas
        "data/pages/about.xml",
        "data/pages/legal.xml",
        # Data
        "data/pdev_service_data.xml",
        "data/pdev_portfolio_data.xml",
        # Menus
        "menus/menus.xml",
    ],
    "assets": {
        "web._assets_primary_variables": [
            "pdev_website/static/src/scss/primary_variables.scss",
        ],
        "web.assets_frontend": [
            "pdev_website/static/src/scss/fontawesome_compat.scss",
            "pdev_website/static/src/scss/fonts.scss",
            "pdev_website/static/src/scss/theme.scss",
            "pdev_website/static/src/scss/snippets.scss",
        ],
    },
    "images": ["static/description/icon.png"],
    "license": "Other proprietary",
    "installable": True,
    "auto_install": False,
    "application": True,
    "post_init_hook": "apply_pachedev_theme_values",
}
