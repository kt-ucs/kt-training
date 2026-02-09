import logging
from odoo import models, api

_logger = logging.getLogger(__name__)


class AccountMove(models.Model):
    _inherit = "account.move"

    def _l10n_it_edi_add_base_lines_xml_values(
        self, base_lines_aggregated_values, is_downpayment
    ):
        self.ensure_one()

        quantita_pd = min(
            self.env["account.move.line"]
            ._fields["quantity"]
            .get_digits(self.env)[1],
            8,
        )

        for index, (base_line, aggregated_values) in enumerate(
            base_lines_aggregated_values, start=1
        ):
            line = base_line["record"]
            tax_details = base_line["tax_details"]
            quantity = base_line["quantity"]
            discount = base_line["discount"]

            price_subtotal = tax_details["raw_total_excluded_currency"]
            base_line["price_subtotal"] = price_subtotal

            it_values = base_line.setdefault("it_values", {})

          
            # DESCRIPTION
         
            description = line.name or line.product_id.display_name or ""

            if not is_downpayment and price_subtotal < 0:
                downpayment_moves = line._get_downpayment_lines().move_id
                if downpayment_moves:
                    refs = ", ".join(downpayment_moves.mapped("name"))
                    description = f"{description}, {refs}" if description else refs

            # SDI workaround: no line breaks
            description = description.replace("\n", " ").strip() or "NO NAME"

            _logger.info("FatturaPA line description: %s", description)

           
            prezzo_unitario = (
                base_line["gross_price_subtotal"] / quantity if quantity else 0.0
            )

            if base_line["currency_id"] != self.company_currency_id:
                prezzo_unitario /= base_line["rate"]

            it_values["prezzo_unitario"] = prezzo_unitario

            it_values["sconto_maggiorazione_list"] = []
            if discount:
                it_values["sconto_maggiorazione_list"].append({
                    "tipo": "SC" if discount > 0 else "MG",
                    "percentuale": abs(discount),
                    "importo": None,
                })

            # ----------------------------
            # TAX RATES
            # ----------------------------
            aliquote = it_values.setdefault("aliquota_iva_list", [])
            for values in aggregated_values.values():
                grouping_key = values.get("grouping_key")
                if not grouping_key or grouping_key.get("skip"):
                    continue

                aliquote.append(
                    grouping_key["tax_amount_field"]
                    if grouping_key["tax_amount_type_field"] == "percent"
                    else 0.0
                )

          
            vat_tax = (
                base_line["tax_ids"]
                .flatten_taxes_hierarchy()
                .filtered(lambda t: t._l10n_it_filter_kind("vat") and t.amount >= 0)
            )[:1]

            it_values["natura"] = vat_tax.l10n_it_exempt_reason or None

          
            other_data = it_values.setdefault("altri_dati_gestionali_list", [])
            if base_line["currency_id"] != self.company_currency_id:
                other_data.extend([
                    {
                        "tipo_dato": "DIVISA",
                        "riferimento_testo": base_line["currency_id"].name,
                        "riferimento_numero": price_subtotal,
                        "riferimento_data": None,
                    },
                    {
                        "tipo_dato": "CAMBIO",
                        "riferimento_testo": None,
                        "riferimento_numero": base_line["rate"],
                        "riferimento_data": self.invoice_date,
                    },
                ])

           
            it_values.update({
                "numero_linea": index,
                "descrizione": description,
                "prezzo_totale": tax_details["raw_total_excluded"],
                "quantita": quantity,
                "quantita_pd": quantita_pd,
                "ritenuta": None,
            })

        return base_lines_aggregated_values
