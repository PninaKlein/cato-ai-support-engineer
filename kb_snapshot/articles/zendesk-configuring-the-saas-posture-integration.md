---
title: "Zendesk: Configuring the SaaS Posture Integration"
slug: "zendesk-configuring-the-saas-posture-integration"
tags: ["CASB"]
updated: 2026-11-26T12:00:21Z
published: 2026-11-26T12:00:21Z
canonical: "knowledge.catonetworks.com/zendesk-configuring-the-saas-posture-integration"
---

> ## Documentation Index
> Fetch the complete documentation index at: https://knowledge.catonetworks.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Zendesk: Configuring the SaaS Posture Integration

## Overview

SaaS Posture integrations provide visibility into the configuration and security posture of your connected SaaS applications. Cato continuously reviews the application settings and compares them to the recommended posture defined by Cato’s research team. This helps identify misconfigurations that can increase risk, such as authentication settings, third-party integrations, and data-sharing controls.

Posture data appears in the [Cloud Apps Dashboard](/v1/docs/using-the-applications-dashboard), where you can view posture scores and the highest-severity findings across connected applications. You can review each posture check from the Posture page, including the issue details, status, and remediation action required to pass the check.

For more information, see [Reviewing the Security Posture of Your SaaS Applications.](https://knowledge.catonetworks.com/v1/docs/understanding-the-security-posture-of-your-saas-applications)

To configure the SaaS Posture integration, you need to:

1. Configure the required settings in the SaaS application
2. Create the API connector in the CMA

A CASB license is required for SaaS Posture integrations.

## Configuring the Zendesk Integration

To configure the Zendesk integration, create an OAuth client in Zendesk and enter its credentials in the CMA.

#### Prerequisites

- Zendesk Enterprise plan
- A Zendesk instance
- A Zendesk administrator account for that instance

The OAuth client acts on behalf of the Zendesk administrator who creates it.

Authentication with a Zendesk admin email and API token is deprecated. If your connector uses an API token, switch to OAuth 2.0 client credentials before April 30, 2027. Zendesk permanently deactivates remaining API tokens on that date. For details, see [Zendesk’s API token retirement announcement](https://support.zendesk.com/hc/en-us/articles/10851263566234-Announcing-the-removal-of-API-tokens-as-an-authentication-method-for-API-requests).

#### Step 1: Configure the Integration in the Zendesk Admin Center

Create a confidential OAuth client and copy its credentials for use in the CMA.

**To configure the Zendesk integration:**

1. In the Zendesk Admin Center, go to **Apps and integrations > APIs > OAuth clients** and click **Add OAuth client**.
2. Enter a **Client name** and note the **Identifier**. Use the identifier as the **Client ID** in the CMA.
3. Set **Client kind** to **Confidential** and leave **Redirect URLs** empty.
4. Click **Save** to generate the secret.
5. Copy and save the full **Secret** so it can be entered into the CMA. Zendesk displays the full value only once. Use it as the **Client Secret** in the CMA.
6. Click **Save** again.

### Step 2: Create the API Connector in the CMA

Use the OAuth client credentials from step 1 to connect Zendesk to the CMA.

**To create the API connector in the CMA:**

1. From the navigation menu, click **Resources > Integrations.**
2. Click the **Configured Integrations** tab.
3. Click **New**. The **New Integration** panel opens.
4. Select **Zendesk** as the **SaaS Application**.
5. In the **Capability** drop-down, select **SaaS Posture**.
6. Select **OAuth2 client credentials for Zendesk**.
7. Enter the connector details.
  - Enter a **Name** for the connector
  - **(Optional)** Enter a **Description**
  - **Instance URL** is your Zendesk subdomain URL, such as `https://&lt;yourcompany&gt;.zendesk.com`
  - For **Client ID**, the Identifier of the OAuth client
  - For **Client Secret**, enter the Zendesk OAuth client secret from step 1
8. Click **Save**.

The app is visible on the **Integrated Apps** table with a **Connected** status.
