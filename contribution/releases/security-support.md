---
title: "Security Patch Support Policy"
category: "contribution"
url: "https://developer.woocommerce.com/docs/contribution/releases/security-support/"
source: "docs/contribution/releases/security-support.md"
source_github: "https://github.com/woocommerce/woocommerce/blob/ebf042dc132352fe5eecd0ca9bac3b27abe5cabc/docs/contribution/releases/security-support.md"
order: 177
depth: 2
sidebar_position: 10
description: "When a security fix warrants it (CVSS score >=9), WooCommerce will provide security patches for the last 21 major versions. If the current stable WooCommerce version is 11.4, that means version 9.4..."
---
# Security Patch Support Policy

When a security fix warrants it (CVSS score >=9), WooCommerce will provide security patches for the **last 21 major versions**. If the current stable WooCommerce version is 11.4, that means version **9.4 and newer**. Otherwise, we publish fixes for the latest version.

"Major version" follows WooCommerce's release numbering (`10.8`, `10.9`, `11.0`, ...), not semantic versioning. At the current release cadence, 21 major versions correspond to roughly two years of releases.

## What this means

- When the impact of a security issue warrants it (CVSS score >=9) - security fixes are backported to every supported major version affected by the vulnerability (within the established support window), and ship as [point releases](point-releases.md).
- Versions older than the support window do not receive security patches. Stores on unsupported versions must update to a supported version to receive fixes.
- The window is a rolling count: each new major release moves the floor up by one version.

## Exceptions

For some classes of critical vulnerabilities, we may as a courtesy, backport outside the established policy.

## Changelog

Security fixes use the `security` changelog type, so they're listed as "Security - " in the changelog. Use it only for fixes that went through the private security process, not for general hardening. The entry lands with the release, not on trunk before it. Every release that ships a security fix lists it this way.

## Reporting

Security vulnerabilities must be reported privately through Automattic's HackerOne program: [https://hackerone.com/automattic/](https://hackerone.com/automattic/). Never report them in public issues.

## Keeping this page current

When the stable release of a new major version is published, an automated workflow opens a pull request that bumps the minimum supported version on this page. The release DRI reviews and merges it as part of the post-release tasks.
