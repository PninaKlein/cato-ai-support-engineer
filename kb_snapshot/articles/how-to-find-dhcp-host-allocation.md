---
title: "How to Find DHCP Host Allocation"
slug: "how-to-find-dhcp-host-allocation"
tags: ["Networking"]
updated: 2026-10-25T14:28:13Z
published: 2026-10-25T14:28:13Z
canonical: "knowledge.catonetworks.com/how-to-find-dhcp-host-allocation"
---

> ## Documentation Index
> Fetch the complete documentation index at: https://knowledge.catonetworks.com/llms.txt
> Use this file to discover all available pages before exploring further.

# How to Find DHCP Host Allocation

## Overview

This article will explain the steps required to view the allocated DHCP host entries in both the Cato Management Application (CMA) and the local Socket WebUI.

> [!TIP]
> Note:
> 
> Please be aware that the number of DHCP hosts displayed may differ between the Socket WebUI and the CMA.

## Showing DHCP Host in the CMA

**To view the allocated DHCP addresses and hosts within the CMA:**

1. Verify that a DHCP range is configured for the network range for a site:
  1. From the navigation menu, select **Network > Sites**, and select the site.
  2. From the navigation menu, select **Site Configuration > Networks**.
  3. Review the DHCP range configured for the network. The example below shows the range 192.168.43.2 - 192.168.43.50 configured for the Native Range.

![mceclip0.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247950459421.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A00%3A53Z&se=2026-12-01T11%3A00%3A53Z&sr=b&sp=r&sig=sDTwIoJG0p3cI3HwUx%2Fg2yPvJki7TGZdHCZAbXlg0b4%3D)
2. From the navigation menu, click **Site Monitoring > Known Hosts**.
3. Filter for **Hosts in DHCP ranges**, the assigned hosts, and their allocated IP addresses are shown.

![360002694677-mceclip0.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247950536349.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A00%3A53Z&se=2026-12-01T11%3A00%3A53Z&sr=b&sp=r&sig=2nugsASTOrgp7gLlYGn8M45NAEr9lJONJGyj6BNzpl8%3D)

## Socket WebUI

It is also possible to view the DHCP entries on the webpage of the Socket WebUI.

1. From the Site Configuration > Socket page for the site, [open the Socket WebUI](/v1/docs/accessing-the-socket-webui).
2. On the **Monitor** page, you can see the DHCP Server Entries at the bottom of the page.
