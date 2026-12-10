import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Recalcula author_name de los artículos: el campo almacenado quedó vacío y
    sin tema la plantilla nativa muestra "por" sin nombre."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    posts = env["blog.post"].with_context(active_test=False).search([("author_name", "in", [False, ""])])
    if posts:
        env.add_to_compute(posts._fields["author_name"], posts)
        posts.flush_recordset(["author_name"])
        _logger.info("pdev_blog: author_name recalculado en %s artículos.", len(posts))
