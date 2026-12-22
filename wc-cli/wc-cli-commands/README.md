---
title: "WooCommerce CLI Commands"
category: "wc-cli"
url: "https://developer.woocommerce.com/docs/wc-cli/wc-cli-commands/"
source: "docs/wc-cli/wc-cli-commands/README.md"
source_github: "https://github.com/woocommerce/woocommerce/blob/ebf042dc132352fe5eecd0ca9bac3b27abe5cabc/docs/wc-cli/wc-cli-commands/README.md"
order: 340
depth: 1
sidebar_position: 4
description: "This document serves as a comprehensive reference for the WooCommerce Command Line Interface (WC-CLI) commands. It includes syntax, options, and brief descriptions for each command. These commands..."
---
# WooCommerce CLI Commands

## Overview

This document serves as a comprehensive reference for the WooCommerce Command Line Interface (WC-CLI) commands. It includes syntax, options, and brief descriptions for each command. These commands are applicable for WooCommerce version 3.0.0 and later.

## General Command Structure

The general syntax for WC-CLI commands is:

```bash
wp wc [command] [options]
```

For detailed help on any specific command, use:

```bash
wp wc [command] --help
```

## Commands

| Command | Description |
| --- | --- |
| [wc blueprint](wc-blueprint.md) | Imports and exports WooCommerce Blueprints. |
| [wc com](wc-com.md) | Interacts with extensions from the WooCommerce.com marketplace via CLI. |
| [wc customer](wc-customer.md) | Manage WooCommerce customer resources. |
| [wc customer_download](wc-customer-download.md) | Manage WooCommerce customer download resources. |
| [wc hpos](wc-hpos.md) | Commands for managing High-Performance Order Storage (HPOS). For detailed examples, see [HPOS CLI tools](../../features/orders/high-performance-order-storage/cli-tools.md). |
| [wc order_note](wc-order-note.md) | Manage WooCommerce order note resources. |
| [wc palt](wc-palt.md) | Commands for managing the product attributes lookup table. The table stores denormalized product attribute term data used to speed up catalog filtering. |
| [wc payment_gateway](wc-payment-gateway.md) | Manage WooCommerce payment gateway resources. |
| [wc product](wc-product.md) | Manage WooCommerce product resources. |
| [wc product_attribute](wc-product-attribute.md) | Manage WooCommerce product attribute resources. |
| [wc product_attribute_term](wc-product-attribute-term.md) | Manage WooCommerce product attribute term resources. |
| [wc product_cat](wc-product-cat.md) | Manage WooCommerce product category resources. |
| [wc product_review](wc-product-review.md) | Manage WooCommerce product review resources. |
| [wc product_shipping_class](wc-product-shipping-class.md) | Manage WooCommerce product shipping class resources. |
| [wc product_tag](wc-product-tag.md) | Manage WooCommerce product tag resources. |
| [wc product_variation](wc-product-variation.md) | Manage WooCommerce product variation resources. |
| [wc setting](wc-setting.md) | Manage WooCommerce setting resources. |
| [wc shipping_method](wc-shipping-method.md) | Manage WooCommerce shipping method resources. |
| [wc shipping_zone](wc-shipping-zone.md) | Manage WooCommerce shipping zone resources. |
| [wc shipping_zone_location](wc-shipping-zone-location.md) | Manage WooCommerce shipping zone location resources. |
| [wc shipping_zone_method](wc-shipping-zone-method.md) | Manage WooCommerce shipping zone method resources. |
| [wc shop_coupon](wc-shop-coupon.md) | Manage WooCommerce shop coupon resources. |
| [wc shop_order](wc-shop-order.md) | Manage WooCommerce shop order resources. |
| [wc shop_order_refund](wc-shop-order-refund.md) | Manage WooCommerce shop order refund resources. |
| [wc tax](wc-tax.md) | Manage WooCommerce tax resources. |
| [wc tax_class](wc-tax-class.md) | Manage WooCommerce tax class resources. |
| [wc tool](wc-tool.md) | Runs WooCommerce system status tools from the CLI. |
| [wc update](wc-update.md) | Runs all pending WooCommerce database updates. |
| [wc webhook](wc-webhook.md) | Manage WooCommerce webhook resources. |
| [wc webhook_delivery](wc-webhook-delivery.md) | Manage WooCommerce webhook delivery resources. |
