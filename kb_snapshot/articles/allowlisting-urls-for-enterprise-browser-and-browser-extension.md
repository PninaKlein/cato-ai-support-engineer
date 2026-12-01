---
title: "Allowlisting URLs for Enterprise Browser and Browser Extension"
slug: "allowlisting-urls-for-enterprise-browser-and-browser-extension"
tags: ["Access"]
updated: 2026-10-15T06:36:47Z
published: 2026-10-15T06:36:47Z
canonical: "knowledge.catonetworks.com/allowlisting-urls-for-enterprise-browser-and-browser-extension"
---

> ## Documentation Index
> Fetch the complete documentation index at: https://knowledge.catonetworks.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Allowlisting URLs for Enterprise Browser and Browser Extension

To ensure that the Cato Enterprise Browser and Browser Extension can communicate with required Cato services and avoid any impact on traffic, allowlist the URLs listed in this article in third-party products and services (such as endpoint security products, firewalls, proxies, etc...).

1. Outbound firewall
  1. Destination ports 3000-3500
  2. Protocols: HTTP/HTTPs, TCP
2. All IP ranges owned by Cato that are listed in this [article](/v1/docs/production-pop-guide#h_01KR91A9XFTJDQTA9KZGRJ4Y30)
  1. Enterprise Browser and Browser Extension do not work for users located in China, you do not need to allowlist IP ranges used by Cato Networks in China
3. IP ranges used by the Imperva Cloud WAF that are listed in this [article](https://docs-cybersec.thalesgroup.com/bundle/z-kb-articles-knowledgebase-support/page/290228110.html#AllowlistingImpervaIPaddressesandSettingIPrestrictionrules%5Bc85245b7%5D-ImpervaCloudWAFIPs)
