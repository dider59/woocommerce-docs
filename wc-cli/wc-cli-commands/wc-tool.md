---
title: "wc tool"
category: "wc-cli"
url: "https://developer.woocommerce.com/docs/wc-cli/wc-cli-commands/wc-tool/"
source: "docs/wc-cli/wc-cli-commands/wc-tool.md"
source_github: "https://github.com/woocommerce/woocommerce/blob/ebf042dc132352fe5eecd0ca9bac3b27abe5cabc/docs/wc-cli/wc-cli-commands/wc-tool.md"
order: 367
depth: 2
description: "Runs WooCommerce system status tools from the CLI."
---
# wc tool

Runs WooCommerce system status tools from the CLI.

## wc tool list

List all system status tools.

- `--fields` - Limit response to specific fields. Defaults to all fields.
- `--field` - Get the value of an individual field.
- `--format` - Render response in a particular format.

    Default: table

    Options: table, json, csv, ids, yaml, count, headers, body, envelope

## wc tool run `<id>`

Run a system status tool.
