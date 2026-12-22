---
title: "Tax classes"
category: "apis"
url: "https://developer.woocommerce.com/docs/apis/rest-api/v2/tax-classes/"
source: "docs/apis/rest-api/v2/tax-classes.mdx"
source_github: "https://github.com/woocommerce/woocommerce/blob/ebf042dc132352fe5eecd0ca9bac3b27abe5cabc/docs/apis/rest-api/v2/tax-classes.mdx"
order: 235
depth: 3
sidebar_position: 18
description: "The tax classes API allows you to create, view, and delete individual tax classes."
---
# Tax classes
The tax classes API allows you to create, view, and delete individual tax classes.

## Tax class properties
| Attribute |  Type  |                                  Description                                  |
|-----------|--------|-------------------------------------------------------------------------------|
| `slug`    | string | Unique identifier for the resource. `READ-ONLY` |
| `name`    | string | Tax class name. `REQUIRED`                      |

## Create a tax class
This API helps you to create a new tax class.

```http
POST /wp-json/wc/v2/taxes/classes
```

**cURL**

```shell
curl -X POST https://example.com/wp-json/wc/v2/taxes/classes \
    -u consumer_key:consumer_secret \
    -H "Content-Type: application/json" \
    -d '{
  "name": "Zero Rate"
}'
```

**JavaScript**

```javascript
const data = {
  name: "Zero Rate"
};

WooCommerce.post("taxes/classes", data)
  .then((response) => {
    console.log(response.data);
  })
  .catch((error) => {
    console.log(error.response.data);
  });
```

**PHP**

```php
<?php
$data = [
    'name' => 'Zero Rate'
];

print_r($woocommerce->post('taxes/classes', $data));
?>
```

**Python**

```python
data = {
    "name": "Zero Rate"
}

print(wcapi.post("taxes/classes", data).json())
```

**Ruby**

```ruby
data = {
  name: "Zero Rate"
}

woocommerce.post("taxes/classes", data).parsed_response
```

**JSON Response**

```json
{
  "slug": "zero-rate",
  "name": "Zero Rate",
  "_links": {
    "collection": [
      {
        "href": "https://example.com/wp-json/wc/v2/taxes/classes"
      }
    ]
  }
}
```

## List all tax classes
This API helps you to view all tax classes.

```http
GET /wp-json/wc/v2/taxes/classes
```

**cURL**

```shell
curl https://example.com/wp-json/wc/v2/taxes/classes \
	-u consumer_key:consumer_secret
```

**JavaScript**

```javascript
WooCommerce.get("taxes/classes")
  .then((response) => {
    console.log(response.data);
  })
  .catch((error) => {
    console.log(error.response.data);
  });
```

**PHP**

```php
<?php print_r($woocommerce->get('taxes/classes')); ?>
```

**Python**

```python
print(wcapi.get("taxes/classes").json())
```

**Ruby**

```ruby
woocommerce.get("taxes/classes").parsed_response
```

**JSON Response**

```json
[
  {
    "slug": "standard",
    "name": "Standard Rate",
    "_links": {
      "collection": [
        {
          "href": "https://example.com/wp-json/wc/v2/taxes/classes"
        }
      ]
    }
  },
  {
    "slug": "reduced-rate",
    "name": "Reduced Rate",
    "_links": {
      "collection": [
        {
          "href": "https://example.com/wp-json/wc/v2/taxes/classes"
        }
      ]
    }
  },
  {
    "slug": "zero-rate",
    "name": "Zero Rate",
    "_links": {
      "collection": [
        {
          "href": "https://example.com/wp-json/wc/v2/taxes/classes"
        }
      ]
    }
  }
]
```

## Delete a tax class
This API helps you delete a tax class.

> **Warning:**
This also will delete all tax rates from the selected class.

```http
DELETE /wp-json/wc/v2/taxes/classes/<slug>
```

**cURL**

```shell
curl -X DELETE https://example.com/wp-json/wc/v2/taxes/classes/zero-rate?force=true \
	-u consumer_key:consumer_secret
```

**JavaScript**

```javascript
WooCommerce.delete("taxes/classes/zero-rate", {
  force: true
})
  .then((response) => {
    console.log(response.data);
  })
  .catch((error) => {
    console.log(error.response.data);
  });
```

**PHP**

```php
<?php print_r($woocommerce->delete('taxes/classes/zero-rate', ['force' => true])); ?>
```

**Python**

```python
print(wcapi.delete("taxes/classes/zero-rate", params={"force": True}).json())
```

**Ruby**

```ruby
woocommerce.delete("taxes/classes/zero-rate", force: true).parsed_response
```

**JSON Response**

```json
{
  "slug": "zero-rate",
  "name": "Zero Rate",
  "_links": {
    "collection": [
      {
        "href": "https://example.com/wp-json/wc/v2/taxes/classes"
      }
    ]
  }
}
```

#### Available parameters
| Parameter |  Type  |                          Description                          |
|-----------|--------|---------------------------------------------------------------|
| `force`   | string | Required to be `true`, since this resource does not support trashing. |
