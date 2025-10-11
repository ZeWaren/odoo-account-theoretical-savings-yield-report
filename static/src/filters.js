/** @odoo-module */

import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { WarningDialog } from "@web/core/errors/error_dialogs";
import { AccountReportFilters } from "@account_reports/components/account_report/filters/filters";

patch(AccountReportFilters.prototype, {
    async setInterestRate(ev) {
        const interestRate = parseFloat(ev.target.value);
        if (interestRate < 0) {
            this.dialog.add(WarningDialog, {
                title: _t("Odoo Warning"),
                message: _t("Interest rate must be a positive number"),
            });
            return;
        }

        await this.filterClicked({ optionKey:"interest_rate", optionValue: interestRate, reload: true });
    }
});