# -*- coding: utf-8 -*-
"""Rutas públicas complementarias del blog Pachedev."""

from odoo import http
from odoo.addons.website_blog.controllers.main import WebsiteBlog
from odoo.http import request


class PdevWebsiteBlog(WebsiteBlog):
    @http.route(
        ['/blog/<model("blog.blog"):blog>/feed'],
        type='http',
        auth="public",
        website=True,
        sitemap=False,
    )
    def blog_feed(self, blog, limit='15', **kwargs):
        """El feed sirve a suscriptores; no es una página HTML indexable."""
        return super().blog_feed(blog=blog, limit=limit, **kwargs)

    @http.route()
    def blog(self, blog=None, tag=None, page=1, search=None, **opt):
        """Conserva el idioma al resolver el índice con un único blog.

        `website_blog` redirige /<idioma>/blog a /blog/<slug> cuando solo hay
        una categoría. Esa URL pierde el prefijo y termina mostrando español.
        Se genera el destino desde el registro real, para no depender de su id
        ni impedir que el editor siga gestionando el blog y sus entradas.
        """
        language = request.env["res.lang"]._lang_get(request.env.lang)
        if not blog and language and language != self.env.website.default_lang_id:
            blogs = request.env["blog.blog"].search(
                self.env.website.website_domain(), order="sequence"
            )
            if len(blogs) == 1:
                slug = request.env["ir.http"]._slug(blogs)
                return request.redirect(f"/{language.url_code}/blog/{slug}", code=301)
        return super().blog(blog=blog, tag=tag, page=page, search=search, **opt)
