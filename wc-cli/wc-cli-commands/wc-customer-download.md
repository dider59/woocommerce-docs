---
title: "wc customer_download"
category: "wc-cli"
url: "https://developer.woocommerce.com/docs/wc-cli/wc-cli-commands/wc-customer-download/"
source: "docs/wc-cli/wc-cli-commands/wc-customer-download.md"
source_github: "https://github.com/woocommerce/woocommerce/blob/ebf042dc132352fe5eecd0ca9bac3b27abe5cabc/docs/wc-cli/wc-cli-commands/wc-customer-download.md"
order: 343
depth: 2
description: "Manage WooCommerce customer download resources."
---
# wc customer_download

Manage WooCommerce customer download resources.

## wc customer_download list `<customer_id>`

List all customer downloads.

- `--context` - Scope under which the request is made; determines fields present in response.
- `--fields` - Limit response to specific fields. Defaults to all fields.
- `--field` - Get the value of an individual field.
- `--format` - Render response in a particular format.

    Default: table

    Options: table, json, csv, ids, yaml, count, headers, body, envelope
