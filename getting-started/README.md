---
title: "WooCommerce Developer Docs"
category: "getting-started"
url: "https://developer.woocommerce.com/docs/"
source: "docs/getting-started/README.md"
source_github: "https://github.com/woocommerce/woocommerce/blob/ebf042dc132352fe5eecd0ca9bac3b27abe5cabc/docs/getting-started/README.md"
order: 0
depth: 0
sidebar_position: 0
description: "<div className=\"woo-docs-homepage\">"
---
# WooCommerce Developer Docs

{/*  */}

<div className="woo-docs-homepage">

<div className="woo-docs-homepage__lead">

<div className="woo-docs-homepage__intro">

<h1>WooCommerce Developer Docs</h1>

WooCommerce is a customizable, open-source eCommerce platform built on WordPress. It empowers businesses worldwide to sell anything from physical products and digital downloads to subscriptions, content, and even appointments.

</div>

<div className="woo-docs-homepage__setup">

**Command**

```bash
# Install the Studio CLI if needed (macOS and Linux).
curl -fsSL https://wordpress.studio/install.sh | bash

# In a new terminal and empty directory, start a Woo store.
studio create --blueprint https://developer.woocommerce.com/blueprints/woo-shop.json
```

Studio installs WooCommerce and the Purple theme without sample products, then starts the local site and gives you its URL. For setup details, other local environments, and working with WooCommerce Core, read [Set up your development environment](development-environment.md).

**Agent prompt**

Copy this prompt into a coding agent with terminal access.

```text
Fetch the instructions from https://developer.woocommerce.com/docs/llms.txt.
```

</div>

</div>

## Build and extend WooCommerce

Choose a starting point for the work you want to do. Each guide has the full setup and implementation details.

<div className="woo-docs-homepage__capability-grid">

<section className="woo-docs-homepage__capability-card">

### Extensions

Add functionality to a Woo store, such as store settings, payment methods, or shipping options.

[Build your first extension](../extensions/getting-started-extensions/building-your-first-extension.md)

</section>

<section className="woo-docs-homepage__capability-card">

### Storefronts and themes

Create and customize shopper-facing templates and styles with WooCommerce block themes or classic themes.

[Develop a block theme](../theming/block-theme-development/theming-woo-blocks.md)

</section>

<section className="woo-docs-homepage__capability-card">

### REST APIs

Use the REST API for store management data. Use the Store API for shopper-facing product, cart, and checkout flows.

[REST API](../apis/rest-api/index.md) · [Store API](../apis/store-api/README.md)

</section>

<section className="woo-docs-homepage__capability-card">

### WooCommerce CLI

Manage products, orders, and store settings from the command line with `wp wc`.

[Explore WooCommerce CLI](../wc-cli/cli-overview.md)

</section>

<section className="woo-docs-homepage__capability-card">

### WooCommerce MCP

Connect a compatible AI client to a running store through the WordPress MCP Adapter and WooCommerce abilities. This integration is a developer preview.

[Set up WooCommerce MCP](../features/mcp/README.md)

</section>

<section className="woo-docs-homepage__capability-card">

### Contribute to WooCommerce

Fix bugs, improve documentation, and help test WooCommerce in the open-source project.

[Read the contributor guide](../contribution/contributing/README.md)

</section>

</div>

## Popular resources

Find releases, changes, and extensions.

<div className="woo-docs-homepage__resource-list">

- [Releases](https://developer.woocommerce.com/releases/) Find WooCommerce Core release downloads.
- [Changelog](https://developer.woocommerce.com/changelog/) Read recent release notes.
- [Woo Marketplace](https://woocommerce.com/product-category/woocommerce-extensions/) Browse extensions for your store.

</div>

## Browse the docs

The directory below keeps the broader guides, feature docs, examples, and references in view.

<div className="woo-docs-homepage__directory-grid">

<section className="woo-docs-homepage__directory-card">

### Getting started

- [Project structure](project-structure.md)
- [Local development](development-environment.md)
- [Scaffolding and sample data](scaffolding.md)
- [Developer tools](developer-tools.md)
- [Debugging](debugging.md)
- [AI](ai.md)

</section>

<section className="woo-docs-homepage__directory-card">

### Extensions

- [Extension development](../extensions/getting-started-extensions/README.md)
- [Designing an extension](../extensions/getting-started-extensions/how-to-design-a-simple-extension.md)
- [Extension best practices](../extensions/best-practices-extensions/extension-development-best-practices.md)

</section>

<section className="woo-docs-homepage__directory-card">

### Theming and blocks

- [Block theme development](../theming/block-theme-development/theming-woo-blocks.md)
- [Child themes](../theming/theme-development/set-up-a-child-theme.md)
- [Classic theme handbook](../theming/theme-development/classic-theme-developer-handbook.md)
- [Theme design guidelines](../theming/theme-development/theme-design-ux-guidelines.md)
- [Block development](../block-development/README.md)

</section>

<section className="woo-docs-homepage__directory-card">

### Features

- [Products](../features/products/wc-get-products.md)
- [Orders](../features/orders/wc-get-orders.md)
- [Payments](../features/payments/payment-gateway-api.md)
- [Shipping](../features/shipping/shipping-method-api.md)
- [Analytics](../features/analytics/extending-woocommerce-admin-reports.md)

</section>

<section className="woo-docs-homepage__directory-card">

### Best practices

- [Security](../best-practices/security/security-best-practices.md)
- [Performance](../best-practices/performance/performance-best-practices.md)
- [Data management](../best-practices/data-management/crud-objects.md)
- [Webhooks](../best-practices/urls-and-routing/webhooks.md)

</section>

<section className="woo-docs-homepage__directory-card">

### Code snippets and references

- [Code snippets](../code-snippets/README.md)
- [WooCommerce Code Reference](https://woocommerce.github.io/code-reference/)
- [REST API v3](../apis/rest-api/v3/index.md)
- [Store API endpoints](../apis/store-api/resources-endpoints/products.md)
- [WooCommerce CLI](../wc-cli/cli-overview.md)

</section>

</div>

## More ways to learn and contribute

Start with the [WordPress Plugin Handbook](https://developer.wordpress.org/plugins/) and [plugin basics](https://developer.wordpress.org/plugins/plugin-basics/) if you are new to WordPress development. Find the [WooCommerce monorepo](https://github.com/woocommerce/woocommerce), [open issues](https://github.com/woocommerce/woocommerce/issues), [all WooCommerce repositories](https://woocommerce.github.io/), and [Woo community Slack](https://woo.com/community-slack/).

For store setup and merchant tasks, visit the [WooCommerce website](https://woocommerce.com/), [Woo Marketplace](https://woocommerce.com/marketplace), and [merchant documentation](https://woocommerce.com/documentation/woocommerce/).

</div>
