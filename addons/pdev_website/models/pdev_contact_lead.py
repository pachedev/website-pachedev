# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class PdevContactTag(models.Model):
    _name = "pdev.contact.tag"
    _description = "Contact Lead Tag"

    name = fields.Char(string="Name", required=True, translate=True)
    color = fields.Integer(string="Color")

    _name_uniq = models.Constraint("unique (name)", "The tag already exists.")


class PdevContactLead(models.Model):
    """Lead capturado desde el formulario /contact."""

    _name = "pdev.contact.lead"
    _description = "Pachedev Contact Lead"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date desc"

    name = fields.Char(string="Name", required=True, tracking=True)
    email = fields.Char(string="Email", required=True, tracking=True)
    company = fields.Char(string="Company")
    service_id = fields.Many2one(
        "pdev.service", string="Service of interest", ondelete="set null"
    )
    message = fields.Text(string="Message", required=True)
    state = fields.Selection(
        [
            ("new", "New"),
            ("pending", "Pending"),
            ("contacted", "Contacted"),
            ("interested", "Interested"),
            ("customer", "Customer"),
            ("discarded", "Discarded"),
        ],
        string="Status",
        default="new",
        required=True,
        tracking=True,
        group_expand="_group_expand_state",
    )
    tag_ids = fields.Many2many("pdev.contact.tag", string="Tags")
    consent = fields.Boolean(string="Privacy consent", readonly=True)
    turnstile_passed = fields.Boolean(string="Turnstile validated", readonly=True)
    # Integer y no Many2one: crm es dependencia opcional y el comodel podría no existir
    crm_lead_id = fields.Integer(string="CRM Lead ID", readonly=True)
    crm_installed = fields.Boolean(compute="_compute_crm_installed")

    @api.model
    def _group_expand_state(self, states, domain):
        return [key for key, _label in self._fields["state"].selection]

    def _compute_crm_installed(self):
        installed = bool(
            self.env["ir.module.module"]
            .sudo()
            .search_count([("name", "=", "crm"), ("state", "=", "installed")])
        )
        self.crm_installed = installed

    def action_convert_to_crm(self):
        """Conversión manual a CRM. Solo disponible con el módulo crm instalado."""
        self.ensure_one()
        if not self.crm_installed:
            raise UserError(_("The CRM module is not installed."))
        if self.crm_lead_id:
            raise UserError(_("This lead has already been converted to CRM."))
        crm_lead = self.env["crm.lead"].create(
            {
                "name": _("Web: %s", self.name),
                "contact_name": self.name,
                "email_from": self.email,
                "partner_name": self.company,
                "description": self.message,
            }
        )
        self.write({"crm_lead_id": crm_lead.id})
        self.message_post(body=_("Converted to a CRM lead (ID %s).", crm_lead.id))
        return {
            "type": "ir.actions.act_window",
            "res_model": "crm.lead",
            "res_id": crm_lead.id,
            "view_mode": "form",
        }
