---
title: "Shipping zones"
category: "apis"
url: "https://developer.woocommerce.com/docs/apis/rest-api/v2/shipping-zones/"
source: "docs/apis/rest-api/v2/shipping-zones.mdx"
source_github: "https://github.com/woocommerce/woocommerce/blob/ebf042dc132352fe5eecd0ca9bac3b27abe5cabc/docs/apis/rest-api/v2/shipping-zones.mdx"
order: 238
depth: 3
sidebar_position: 21
description: "The shipping zones API allows you to create, view, update, and delete individual shipping zones."
---
# Shipping zones
The shipping zones API allows you to create, view, update, and delete individual shipping zones.

## Shipping zone properties
| Attribute | Type    | Description                                                                   |
| --------- | ------- | ----------------------------------------------------------------------------- |
| `id`      | integer | Unique identifier for the resource. `READ-ONLY` |
| `name`    | string  | Shipping zone name. `MANDATORY`                 |
| `order`   | integer | Shipping zone order.                                                          |

## Create a shipping zone
This API helps you to create a new shipping zone.

```http
POST /wp-json/wc/v2/shipping/zones
```

**cURL**

```shell
curl -X POST https://example.com/wp-json/wc/v2/shipping/zones \
	-u consumer_key:consumer_secret \
	-H "Content-Type: application/json" \
	-d '{
  "name": "Brazil"
}'
```

**JavaScript**

```javascript
const data = {
  name: "Brazil"
};

WooCommerce.post("shipping/zones", data)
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
    'name' => 'Brazil'
];

print_r($woocommerce->post('shipping/zones', $data));
?>
```

**Python**

```python
data = {
    "name": "Brazil"
}

print(wcapi.post("shipping/zones", data).json())
```

**Ruby**

```ruby
data = {
  name: "Brazil"
}

woocommerce.post("shipping/zones", data).parsed_response
```

**JSON Response**

```json
{
  "id": 5,
  "name": "Brazil",
  "order": 0,
  "_links": {
    "self": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones/5"
      }
    ],
    "collection": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones"
      }
    ],
    "describedby": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones/5/locations"
      }
    ]
  }
}
```

## Retrieve a shipping zone
This API lets you retrieve and view a specific shipping zone by ID.

```http
GET /wp-json/wc/v2/shipping/zones/<id>
```

**cURL**

```shell
curl https://example.com/wp-json/wc/v2/shipping/zones/5 \
	-u consumer_key:consumer_secret
```

**JavaScript**

```javascript
WooCommerce.get("shipping/zones/5")
  .then((response) => {
    console.log(response.data);
  })
  .catch((error) => {
    console.log(error.response.data);
  });
```

**PHP**

```php
<?php print_r($woocommerce->get('shipping/zones/5')); ?>
```

**Python**

```python
print(wcapi.get("shipping/zones/5").json())
```

**Ruby**

```ruby
woocommerce.get("shipping/zones/5").parsed_response
```

**JSON Response**

```json
{
  "id": 5,
  "name": "Brazil",
  "order": 0,
  "_links": {
    "self": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones/5"
      }
    ],
    "collection": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones"
      }
    ],
    "describedby": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones/5/locations"
      }
    ]
  }
}
```

## List all shipping zones
This API helps you to view all the shipping zones.

```http
GET /wp-json/wc/v2/shipping/zones
```

**cURL**

```shell
curl https://example.com/wp-json/wc/v2/shipping/zones \
	-u consumer_key:consumer_secret
```

**JavaScript**

```javascript
WooCommerce.get("shipping/zones")
  .then((response) => {
    console.log(response.data);
  })
  .catch((error) => {
    console.log(error.response.data);
  });
```

**PHP**

```php
<?php print_r($woocommerce->get('shipping/zones')); ?>
```

**Python**

```python
print(wcapi.get("shipping/zones").json())
```

**Ruby**

```ruby
woocommerce.get("shipping/zones").parsed_response
```

**JSON Response**

```json
[
  {
    "id": 0,
    "name": "Rest of the World",
    "order": 0,
    "_links": {
      "self": [
        {
          "href": "https://example.com/wp-json/wc/v2/shipping/zones/0"
        }
      ],
      "collection": [
        {
          "href": "https://example.com/wp-json/wc/v2/shipping/zones"
        }
      ],
      "describedby": [
        {
          "href": "https://example.com/wp-json/wc/v2/shipping/zones/0/locations"
        }
      ]
    }
  },
  {
    "id": 5,
    "name": "Brazil",
    "order": 0,
    "_links": {
      "self": [
        {
          "href": "https://example.com/wp-json/wc/v2/shipping/zones/5"
        }
      ],
      "collection": [
        {
          "href": "https://example.com/wp-json/wc/v2/shipping/zones"
        }
      ],
      "describedby": [
        {
          "href": "https://example.com/wp-json/wc/v2/shipping/zones/5/locations"
        }
      ]
    }
  }
]
```

## Update a shipping zone
This API lets you make changes to a shipping zone.

```http
PUT /wp-json/wc/v2/shipping/zones/<id>
```

**cURL**

```shell
curl -X PUT https://example.com/wp-json/wc/v2/shipping/zones/5 \
	-u consumer_key:consumer_secret \
	-H "Content-Type: application/json" \
	-d '{
  "order": 1
}'
```

**JavaScript**

```javascript
const data = {
  order: 1
};

WooCommerce.put("shipping/zones/5", data)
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
    'order' => 1
];

print_r($woocommerce->put('shipping/zones/5', $data));
?>
```

**Python**

```python
data = {
    "order": 1
}

print(wcapi.put("shipping/zones/5", data).json())
```

**Ruby**

```ruby
data = {
  order: 1
}

woocommerce.put("shipping/zones/5", data).parsed_response
```

**JSON Response**

```json
{
  "id": 5,
  "name": "Brazil",
  "order": 1,
  "_links": {
    "self": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones/5"
      }
    ],
    "collection": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones"
      }
    ],
    "describedby": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones/5/locations"
      }
    ]
  }
}
```

## Delete a shipping zone
This API helps you delete a shipping zone.

```http
DELETE /wp-json/wc/v2/shipping/zones/<id>
```

**cURL**

```shell
curl -X DELETE https://example.com/wp-json/wc/v2/shipping/zones/5?force=true \
	-u consumer_key:consumer_secret
```

**JavaScript**

```javascript
WooCommerce.delete("shipping/zones/5", {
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
<?php print_r($woocommerce->delete('shipping/zones/5', ['force' => true])); ?>
```

**Python**

```python
print(wcapi.delete("shipping/zones/5", params={"force": True}).json())
```

**Ruby**

```ruby
woocommerce.delete("shipping/zones/5", force: true).parsed_response
```

**JSON Response**

```json
{
  "id": 5,
  "name": "Brazil",
  "order": 1,
  "_links": {
    "self": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones/5"
      }
    ],
    "collection": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones"
      }
    ],
    "describedby": [
      {
        "href": "https://example.com/wp-json/wc/v2/shipping/zones/5/locations"
      }
    ]
  }
}
```

#### Available parameters
| Parameter |  Type  |                          Description                          |
|-----------|--------|---------------------------------------------------------------|
| `force`   | string | Required to be `true`, as resource does not support trashing. |
