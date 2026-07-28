import { ProductComparison } from "@website_sale_comparison/interactions/product_comparison";
import comparisonUtils from '@website_sale_comparison/js/website_sale_comparison_utils';
import {
    ProductComparisonBottomBar
} from '@website_sale_comparison/js/product_comparison_bottom_bar/product_comparison_bottom_bar';
import { patch } from "@web/core/utils/patch";
import { useBus, useService } from '@web/core/utils/hooks';
import { _t } from "@web/core/l10n/translation";
import { markup } from "@odoo/owl";
import { renderToString } from "@web/core/utils/render";

ProductComparison.selector = ".js_sale:not(.o_wsale_comparison_page):not(.tp-ignore-compare-banner)";
patch(ProductComparison.prototype, {
    _checkMaxComparisonProducts() {
        const productIds = comparisonUtils.getComparisonProductIds();
        if (productIds.length < comparisonUtils.MAX_COMPARISON_PRODUCTS) { return false; }
        const baseNotification = { type: 'warning', className: 'tp-notification tp-bg-soft-danger tp-compare-max-warning', templateToUse: 'theme_prime.NotificationGeneric', buttons: [{ name: _t("View"), onClick: () => window.location = `/shop/compare?products=${encodeURIComponent(productIds.join(','))}` }, { name: _t("Close"), onClick: () => document.querySelector('.tp-notification.tp-compare-max-warning')?.classList.add('d-none') }] };
        this.services.notification.add(markup(renderToString('DroggolNotification', { color: 'warning', productName: _t("Can't be added to compare"), message: _t('Max 4 products allowed'), iconClass: 'fa fa-exclamation-triangle' })), { ...baseNotification, sticky: false });
        return true;
    },
    _checkProductAlreadyInComparison(productId) {
        if (!comparisonUtils.getComparisonProductIds().includes(productId)) { return false; }
        const baseNotification = { type: 'warning', className: `tp-notification tp-bg-soft-danger tp-compare-${productId}`, templateToUse: 'theme_prime.NotificationGeneric', buttons: [{ name: _t("View"), onClick: () => window.location = `/shop/compare?products=${encodeURIComponent(comparisonUtils.getComparisonProductIds().join(','))}` }, { name: _t("Close"), onClick: () => document.querySelector(`.tp-notification.tp-compare-${productId}`)?.classList.add('d-none') }] };
        this.services.notification.add(markup(renderToString('DroggolNotification', { color: 'warning', productName: _t("Already in comparison"), message: _t('This product is already in your comparison list'), iconClass: 'fa fa-info-circle' })), { ...baseNotification, sticky: false });
        return true;
    },
});

const _superAddComparisonProduct = comparisonUtils.addComparisonProduct;
comparisonUtils.addComparisonProduct = (productId, bus) => {
    _superAddComparisonProduct(productId, bus);
    if (bus) {
        bus.dispatchEvent(new CustomEvent('tp-add-to-comparison', { bubbles: true, detail: { productId } }));
    }
};

patch(ProductComparisonBottomBar.prototype, {
    setup() {
        super.setup();
        this.notification = useService('notification');
        useBus(this.props.bus, 'tp-add-to-comparison', (ev) => this._drProductAddedToComparison(ev));
    },
    _updateQuantityInBottomBar() {
        const el = document.querySelector('.tp-compare-action');
        if (el) {
            let quantity = el.querySelector('.dr_compare_quantity');
            quantity.textContent = comparisonUtils.getComparisonProductIds().length;
            el.querySelector('a').setAttribute('href', `/shop/compare?products=${encodeURIComponent(comparisonUtils.getComparisonProductIds().join(','))}`);
        }
    },
    _drProductAddedToComparison(ev) {
        const productId = ev.detail.productId, productIds = comparisonUtils.getComparisonProductIds(), baseNotification = { type: 'primary', className: `tp-notification tp-bg-soft-danger tp-compare-${productId}`, templateToUse: 'theme_prime.NotificationGeneric', buttons: [{ name: _t("View"), onClick: () => window.location = `/shop/compare?products=${encodeURIComponent(productIds.join(','))}` }, { name: _t("Close"), onClick: () => document.querySelector(`.tp-notification.tp-compare-${productId}`)?.classList.add('d-none') }] };
        this.notification.add(markup(renderToString('DroggolNotification', { color: 'primary', productName: _t("Product added to compare"), message: _t('Check your compare list.'), iconClass: 'fa fa-check' })), { ...baseNotification, sticky: false });
        this._updateQuantityInBottomBar();
    },
});