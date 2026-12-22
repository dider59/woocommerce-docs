---
title: "Email Editor Logging"
category: "features"
url: "https://developer.woocommerce.com/docs/features/email/email-editor-logging/"
source: "docs/features/email/email-editor-logging.md"
source_github: "https://github.com/woocommerce/woocommerce/blob/ebf042dc132352fe5eecd0ca9bac3b27abe5cabc/docs/features/email/email-editor-logging.md"
order: 30
depth: 2
sidebar_position: 3
description: "Email editor logging uses a severity threshold to reduce noise during normal operation. By default, only warnings and above are logged. To change the logging level, use the woocommerceemaileditorlo..."
---
# Email Editor Logging

Email editor logging uses a severity threshold to reduce noise during normal operation. By default, only warnings and above are logged. To change the logging level, use the `woocommerce_email_editor_logging_threshold` filter:

```php
add_filter( 'woocommerce_email_editor_logging_threshold', function() {
    return WC_Log_Levels::DEBUG;
} );
```

This will enable logging for all email editor operations, such as email editor initialization, personalization tag registration, etc.

For available log levels and their priority, see the [Logging in WooCommerce](../../best-practices/data-management/logging.md#level) documentation.
