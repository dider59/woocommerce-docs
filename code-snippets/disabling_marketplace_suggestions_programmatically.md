---
title: "Disabling Marketplace Suggestions Programmatically"
category: "code-snippets"
url: "https://developer.woocommerce.com/docs/code-snippets/disabling_marketplace_suggestions_programmatically/"
source: "docs/code-snippets/disabling_marketplace_suggestions_programmatically.md"
source_github: "https://github.com/woocommerce/woocommerce/blob/ebf042dc132352fe5eecd0ca9bac3b27abe5cabc/docs/code-snippets/disabling_marketplace_suggestions_programmatically.md"
order: 134
depth: 1
description: "For those who prefer to programmatically disable marketplace suggestions that are fetched from woocommerce.com, add the woocommerceallowmarketplacesuggestions filter to your theme’s functions.php o..."
---
# Disabling Marketplace Suggestions Programmatically

For those who prefer to programmatically disable marketplace suggestions that are fetched from woocommerce.com, add the `woocommerce_allow_marketplace_suggestions` filter to your theme’s `functions.php` or a custom plugin. 

For example: 

```php
add_filter( 'woocommerce_allow_marketplace_suggestions', '__return_false' );
```

This filter will completely remove Marketplace Suggestions from your WooCommerce admin.
