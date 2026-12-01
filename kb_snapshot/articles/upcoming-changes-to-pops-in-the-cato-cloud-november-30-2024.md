---
title: "Upcoming Changes to PoPs in the Cato Cloud - November 30, 2024"
slug: "upcoming-changes-to-pops-in-the-cato-cloud-november-30-2024"
updated: 2026-06-22T09:21:23Z
published: 2026-06-22T09:21:23Z
canonical: "knowledge.catonetworks.com/upcoming-changes-to-pops-in-the-cato-cloud-november-30-2024"
---

> ## Documentation Index
> Fetch the complete documentation index at: https://knowledge.catonetworks.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Upcoming Changes to PoPs in the Cato Cloud - November 30, 2024

In the past, some accounts worked with teams at Cato Networks to connect to special Ali Cloud PoP locations. As of Nov 30, 2024, these special PoP locations will be decommissioned and no longer available. To avoid a service disruption you need to change the relevant Network Rules and site settings to use a different PoP location.

These configurations are impacted by the upcoming decommissioning for one or more of the PoP locations (listed below) because they use an IP that belongs to the PoP location:

- Network Rules set to egress traffic with **Route via** or **NAT** option
- IPsec sites - the **Public IP** for the Primary and/or Secondary tunnel
- Socket sites - the **Primary** or **Secondary** Preferred PoP Location

**Best Practice:** Use physical Cato PoP locations for settings in your account.

## What PoP Locations are Cato Decommissioning?

These are the PoP locations that will be decommissioned as of Nov 30, 2024:

- Beijing_DC4
- Shenzhen_DC4

## What Changes Do I Need to Make to the Network Rules?

Edit rules in the [Network Rules policy](/v1/docs/configuring-network-rules) (Network > Network Rules) that egress traffic using an IP address that belongs to one of the impacted PoP locations, so that the rule uses a different PoP location. The IP address is defined for the **Route via** or **NAT** method.

**Note:** The best practice is to configure at least two PoP locations to egress from.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/21790772140445.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A20%3A46Z&se=2026-12-01T11%3A20%3A46Z&sr=b&sp=r&sig=jxuvT9MObNjtZ15DuQHI7TL3uvCZMsui8i2pigEKBPg%3D)

## What Changes Do I Need to Make to IPsec Sites?

Edit the [**Public IP** or **FQDN**](/v1/docs/configuring-ipsec-ikev2-sites) for the **Primary** and **Secondary** tunnel for the [IPsec site](https://support.catonetworks.com/hc/en-us/sections/4963936948509-IPsec-Sites) (Network > Sites > {site name} > Site Configuration > IPsec) and assign IPs from a different PoP location.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/21790779201309.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A20%3A46Z&se=2026-12-01T11%3A20%3A46Z&sr=b&sp=r&sig=gVCj6cj5EpR3E2DrlnIx12mz3J0eO2n4A0LtBu%2BDW5U%3D)

## What Changes Do I Need to Make to Socket Sites with Preferred PoP Location?

Edit the **Primary** and **Secondary location** for the [Preferred PoP Location](/v1/docs/defining-a-preferred-pop-for-a-site) in the Socket sites, and choose a different PoP location.

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/21790772143517.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A20%3A46Z&se=2026-12-01T11%3A20%3A46Z&sr=b&sp=r&sig=KTHSMnTWgnS7ze3UX48ojiQfHRRmJav9W9ujtH7BbQw%3D)

## What Happens If I Don’t Make these Changes?

After Nov 30, 2024, if one of the settings above are configured to use a special PoP location, then there can be connectivity issues and service issues for items that match the Network Rules, IPsec sites, or Socket sites.

## Who Do I Talk to If I Have Questions?

Please contact your authorized Cato representative.

## Who Do I Talk to If I Have Technical Issues?

Please reach out to the Cato [Support](https://support.catonetworks.com/hc/en-us/requests/new) team.
