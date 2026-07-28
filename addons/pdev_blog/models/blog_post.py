# -*- coding: utf-8 -*-
import math
import re

from odoo import api, fields, models

WORDS_PER_MINUTE = 200


class BlogPost(models.Model):
    _inherit = "blog.post"

    reading_time = fields.Integer(
        string="Minutos de lectura", compute="_compute_reading_time", store=True
    )

    @api.depends("content")
    def _compute_reading_time(self):
        for post in self:
            text = re.sub(r"<[^>]+>", " ", post.content or "")
            words = len(text.split())
            post.reading_time = max(1, math.ceil(words / WORDS_PER_MINUTE))

    @api.model
    def _get_popular_posts(self, blog=None, limit=5):
        domain = [("is_published", "=", True)]
        if blog:
            domain.append(("blog_id", "=", blog.id))
        return self.search(domain, order="visits desc, post_date desc", limit=limit)
