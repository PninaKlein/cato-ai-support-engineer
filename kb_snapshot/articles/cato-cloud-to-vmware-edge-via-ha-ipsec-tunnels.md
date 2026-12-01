---
title: "Cato Cloud to VMware Edge via HA IPsec Tunnels"
slug: "cato-cloud-to-vmware-edge-via-ha-ipsec-tunnels"
updated: 2026-06-22T09:21:20Z
published: 2026-06-22T09:21:20Z
canonical: "knowledge.catonetworks.com/cato-cloud-to-vmware-edge-via-ha-ipsec-tunnels"
---

> ## Documentation Index
> Fetch the complete documentation index at: https://knowledge.catonetworks.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Cato Cloud to VMware Edge via HA IPsec Tunnels

This article discusses how to connect an IPsec site with VMware Edge devices in a High Availability (HA) configuration to the Cato Cloud.

## Sample Network Topology

The diagram below shows the topology of a Cato IPsec site that uses VMware Edge devices to connect to the Cato Cloud in an active/passive HA configuration with IPsec.

![image1.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247875948957.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=B4jo4EBRrYsiPadr9SJCjeQIm82%2FUEBW9VTCW5UY7xI%3D)

## Creating an HA IPsec Site for Your Account with VMware Edge Devices

You can use the Cato Management Application to create an IPsec IKEv2 site to connect your VMware Edge device to the Cato Cloud. You first need to allocate an IP address for your Cato account. Then configure the settings in the VMware Edge devices to connect to the IP address. Finally, in the Cato Management Application create a new IPSec site, and configure the site settings to connect to the VMware Edge device.

**To configure a site to connect to the Cato Cloud with VMware Edge HA IPsec:**

1. In the Cato Management Application, allocate an IPsec Peer IP from a primary and secondary PoP:

| ![CMA_IP_Allocation](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247857095709.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=GpOxVB9IusTAD7kcDqwH2%2FMKYxBz1GHA0mbIN%2FYYt68%3D) |
| --- |
  1. From the navigation menu, click **Network(1) > IP Allocation (2)**.
  2. In the **IP Allocation** screen, select two PoP locations that are the primary PoP and secondary PoP **(3)** for the IPsec tunnels.

After select the PoP location, the corresponding IPsec peer IP address is shown.
  3. Click **Save (4)**.
2. In the VMware SD-WAN Orchestrator navigation menu, select **Configure > Profiles (1)** , and click **New Profile (2)** to create a profile.

| ![image2.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247860518557.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=nfNkE100pVfb7zVOxmv9zPva6rnWMCs0wDlDjV4vu1c%3D) |
| --- |
3. Under the profile, click the **Device** tab.

| ![image3.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247857270941.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=ePZngPxIALDFTiVfQ%2FnwaLWf6wrsZKEhXLAhPx452QE%3D) |
| --- |
4. Scroll down to the **Cloud VPN** section, and enable the **Branch to Non SD-WAN Destination via Edge** option.

| ![image4.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247867081373.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=wRSVm8IDJ1fIBJ7beeYMw%2BfqacdUSVWn6xeU2pjLZko%3D) |
| --- |
5. Add a new **Service**, from the drop-down menu select **New NVS via Edge…**.

| ![image5.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247844433309.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=jjOzzpKVMuKwLhayG8Bb28n8K2c4JCN6DIm2uKCZA00%3D) |
| --- |
6. Enter a **Service Name (1)**, and from the **Service Type (2)** drop-down, select **Generic IKEv2 Router (Router Based VPN)**. Click **Next (3)**.

| ![image6.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247860848925.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=VvgPsY%2BhZDdPLdehUSEsb7PveRNsq0yIx87TcS3E5Bs%3D) |
| --- |
7. In the **Non SD-WAN Destinations via Edge** window, click **Advanced** and configure the following settings:

| ![image7.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247860967581.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=Uu7oB3Pd6GWdozl8u3calLHC7pA8kJB%2BC2oMX4WHtMs%3D) |
| --- |
  1. For **Primary VPN Gateway Public IP (1)** enter the IP allocated from the primary PoP (in step 1 above).
  2. Set the **DH Group (2)** value to **15** (to match the Cato default value).
  3. In **Site Subnets (3)** , specify any Cato WAN subnets that are allowed access this VMware Edge device.
8. Enable the **Secondary VPN Gateway (1)** and configure the following settings:

| ![image8.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247867423133.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=ciqlcWRAduR3c%2BHN%2FS8xWLUPpsSUtgQemI0PcPgP3rc%3D) |
| --- |
  1. For **Public IP (2)** enter the IP allocated from the secondary PoP in step 1 above.
  2. Enable the **Tunnel settings are same as Primary VPN Gateway (3)** option, and click **Save Changes (4)**.
9. Open the settings to associate the new profile with the appropriate VMware Edge device:

| ![image9.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247867519645.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=%2FUhiF5irJL9VJrIlw9fdTSBdkHfX7tKfYaAFSgdaeKQ%3D) |
| --- |
  1. In the navigation menu, select **Configure > Edges (1)**.
  2. Click the hyperlink of the appropriate edge device **(2)**.
10. Click the **Edge Overview (1)** tab, and in the **Profile** section select the new profile from the **Profile** drop-down menu **(2)** and then click **Save Changes (3)**.

| ![image10.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247861255197.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=2dwDikkT2ZSKBiEJ0tuTOkBLvaXlFJmLKRJ1t93QcUY%3D) |
| --- |
11. Click the **Device** tab, and in the **Cloud VPN** section configure one of the following options:

| ![image11.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247861337245.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=zsVbs9Mo%2FuTN9VEUOKbQsA0CQhXbfF6%2Fmf6Uc2M7brE%3D) |
| --- |

Click the **Add (2)** hyperlink for the service to add Tunnel information.
  - For a single production service connection - Select **Enable Edge Override (1)** and specify the service created for this connection
  - For multiple production service connections - Allow the service(s) to import automatically based on the profile you set in the previous step.
12. In the **Add Tunnel** window, configure the following settings:

| ![image12.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247861396125.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=TiOXi3YgHYXaggVVhOVx3Vg68ECbdskKH9UtVGATbMw%3D) |
| --- |
  1. Set the **Local Identification (1)** as the Public WAN Link IP Address.
  2. Enter a custom **PSK (2)**.
  3. In **Destination Primary Public IP (3)** enter the primary PoP IP address.
  4. In **Destination Secondary Public IP (4)** enter the secondary PoP IP address.
  5. Click **Save Changes**.
13. In the Cato Management Application, create a new site for the VMware Edge site:

| ![image3.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247884173853.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=c%2FHsbzy%2BJ37t06rbHdRPakEMpchmu7ZS0AQpXUORToc%3D) |
| --- |
  1. From the navigation menu, select **Network (1) > Sites (2)**.
  2. Click **New (3)**. The **Add Site** panel opens.
14. Configure the settings for the new VMware Edge site.

| ![image4.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247867959709.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=%2BEE0fKmHZ17kheWGAYlSTWoX2Fy8CxyIZIHMafv4AXE%3D) |
| --- |
  1. Enter a **Site Name (1)**.
  2. In **Connection Type (2)**, select **IPsec IKEv2**.
  3. Select the appropriate **Country (3)** and **State (4)**.
  4. In **Native Range (5)** specify a network range that sits behind the VMware Edge site that communicates with the ranges connected to the Cato Cloud.
  5. Click **Apply (6)**.
15. Click the name of the new site to open the site and configure the settings.

| ![image5.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247858451741.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=fSX1s1%2FtiOYBBReSnKPrTzmVNL%2FFvCvrjwdiHhhDa0Y%3D) |
| --- |
16. From the navigation menu, select **Network > Site Configuration > IPsec (1)** and expand the **Primary (2)** section.

| ![image6.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247858531997.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=KIcT6CQBYyL8QVDbgB0gMJLIG64zGFYF8mSN7Ye5U9s%3D) |
| --- |
17. Define the settings for the primary IPsec tunnel:

| ![image7.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247868224797.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=z7p5sGTazKAhSPPd05d8IytG5pV6rF0pxXQxAoiWTUk%3D) |
| --- |
  1. Define the **Public IP**:
    1. In **Cato IP (Egress) (1)**, from the drop-down menu choose the primary PoP IP.
    2. In the **Site IP (2)**, enter the VMware Edge Router Public WAN Link IP address.
  2. Enter the **Primary PSK (3)**.
18. Expand the **Secondary** tunnel configuration section and configure the settings for the secondary IPsec tunnel:

| ![image8.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247861941533.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=IG5faxQSSt2JTBNI%2BHu4owSP%2FbYwlNd%2BR8%2BLbk3fQCw%3D) |
| --- |
  1. In **Cato IP (Egress) (1)**, select the secondary PoP IP address from the drop-down menu.
  2. In **Site IP (2)**, enter the VMware Edge Public WAN link IP address.
  3. Enter the **Secondary PSK (3)**.
19. Expand the **Routing** configuration section, and make sure that **Initiate connection by Cato** is not enabled.

| ![image9.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24247862014237.png?sv=2026-02-06&spr=https&st=2026-12-01T09%3A59%3A12Z&se=2026-12-01T10%3A59%3A12Z&sr=b&sp=r&sig=lpuVmQtSJN1TBGmhJMDtk%2FhFRiMP%2FnvqGiDd7YhkYd8%3D) |
| --- |

Don't specify any **Network Ranges**. This is a route-based policy and the VMware Edge router builds a single 0.0.0.0 - 255.255.255.255 security association with the Cato Cloud.
20. Go to the top of the **IPsec** screen and click **Save**.

Your site is now configured to connect to the Cato Cloud.
