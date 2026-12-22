---
title: "wc setting"
category: "wc-cli"
url: "https://developer.woocommerce.com/docs/wc-cli/wc-cli-commands/wc-setting/"
source: "docs/wc-cli/wc-cli-commands/wc-setting.md"
source_github: "https://github.com/woocommerce/woocommerce/blob/ebf042dc132352fe5eecd0ca9bac3b27abe5cabc/docs/wc-cli/wc-cli-commands/wc-setting.md"
order: 357
depth: 2
description: "Manage WooCommerce setting resources."
---
# wc setting

Manage WooCommerce setting resources.

## wc setting get `<id>`

Get a single setting.

- `--group` - Settings group ID.
- `--fields` - Limit response to specific fields. Defaults to all fields.
- `--field` - Get the value of an individual field.
- `--format` - Render response in a particular format.

    Default: table

    Options: table, json, csv, yaml, headers, body, envelope

## wc setting update `<id>`

Update an existing setting.

- `--group` - Settings group ID.
- `--value` - Setting value.
- `--porcelain` - Output just the id when the operation is successful.
