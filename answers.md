# answers.md: the 35 KB questions answered by the agent

Generated 2026-12-06 12:39 UTC by `python -m eval.answers`, through `run_turn()`, the same code path as the chat. Each question is a new one-turn conversation.

**Asked as `maya.chen@meridian-air.com` (ACC-1011, Meridian Airlines), a healthy account, so answers are KB-only:** its sites have no telemetry anomalies, and it has two sites, so no site is assumed for a product question.

- KB snapshot: crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…
- Models: gemini-3.5-flash-lite, fallback openai/gpt-oss-120b
- 35 questions; actions: auto_resolve 35
- Latency per question: median 2.9 s; tokens: median 4156, total 146666 (free tier, $0)
- Answers that mention a site or ticket: none

## Q01 (basic): What is the effective MTU over the Socket-to-PoP DTLS tunnel, and what does the Socket do with an oversized WAN packet that has the DF bit set?

The effective MTU over the Socket-to-PoP DTLS tunnel is 1383 bytes due to DTLS overhead [socket-mtu-and-dtls-tunnels]. When an oversized WAN packet has the DF bit set, the Socket handles it by sending an ICMP Fragmentation Needed message back to the sender containing the acceptable MTU size [socket-mtu-and-dtls-tunnels].

**Action:** auto_resolve

**Citations:**
- `socket-mtu-and-dtls-tunnels` (https://knowledge.catonetworks.com/socket-mtu-and-dtls-tunnels): Overview; DF Set; DF Not Set; Socket LAN Ports and Jumbo Frames; MTU Behavior with Multiple Active WAN Links; Off-Cloud Traffic

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `socket-mtu-and-dtls-tunnels#1` | DF Set | 5.66 | 0.0333 |
| `socket-mtu-and-dtls-tunnels#2` | DF Not Set | 5.21 | 0.0328 |
| `socket-mtu-and-dtls-tunnels#0` | Overview | 3.77 | 0.0320 |
| `socket-mtu-and-dtls-tunnels#4` | MTU Behavior with Multiple Active WAN Links | 3.31 | 0.0315 |
| `socket-mtu-and-dtls-tunnels#5` | Off-Cloud Traffic | 1.97 | 0.0310 |

**Latency:** 4.5 s · **tokens:** 3637 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q02 (basic): Do Cato Sockets support jumbo frames on LAN ports? What happens to a 9000-byte frame received on a LAN port?

Cato Sockets do not support jumbo frames on LAN ports [socket-mtu-and-dtls-tunnels]. When a 9000-byte frame (or any packet larger than 1500 bytes) is received on a LAN port, the Socket checks the Do Not Fragment (DF) bit [socket-mtu-and-dtls-tunnels]. If the DF bit is not set, the Socket accepts the packet and fragments it to comply with the 1500-byte limit; if the DF bit is set, it drops the packet and sends an ICMP Fragmentation Needed message back to the sender [socket-mtu-and-dtls-tunnels].

**Action:** auto_resolve

**Citations:**
- `socket-mtu-and-dtls-tunnels` (https://knowledge.catonetworks.com/socket-mtu-and-dtls-tunnels): Overview; DF Set; DF Not Set; Socket LAN Ports and Jumbo Frames; MTU Behavior with Multiple Active WAN Links; Off-Cloud Traffic

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `socket-mtu-and-dtls-tunnels#3` | Socket LAN Ports and Jumbo Frames | 4.97 | 0.0333 |
| `cato-socket-software-end-of-support-policy#1` | Cato Socket | 0.68 | 0.0154 |
| `partner-advanced-replacement-program#2` | What happens next? | -1.71 | 0.0164 |
| `faq-x1700-socket-hardware-update-x1700b#0` | FAQ - X1700 Socket Hardware Update (X1700B) | -2.35 | 0.0147 |
| `supported-socket-transceivers-and-usb-ethernet-adapters#6` | X1500 and X1600 Sockets Support USB Ethernet Adapters | -2.97 | 0.0164 |

**Latency:** 3.0 s · **tokens:** 5115 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q03 (intermediate): A Socket site has two active WAN links with discovered MTUs of 1450 and 1383 bytes. Which MTU is used downstream, and do passive links affect it?

For downstream traffic (PoP to Socket), the lowest MTU discovered across active links is applied, so an MTU of 1383 bytes is used [socket-mtu-and-dtls-tunnels]. Passive WAN links do not influence the MTU used for active tunnels [socket-mtu-and-dtls-tunnels].

**Action:** auto_resolve

**Citations:**
- `socket-mtu-and-dtls-tunnels` (https://knowledge.catonetworks.com/socket-mtu-and-dtls-tunnels): Overview; DF Set; DF Not Set; Socket LAN Ports and Jumbo Frames; MTU Behavior with Multiple Active WAN Links; Off-Cloud Traffic

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `socket-mtu-and-dtls-tunnels#4` | MTU Behavior with Multiple Active WAN Links | 4.48 | 0.0333 |
| `connecting-sites-to-the-cato-cloud#3` | Sockets vs IPsec Sites | -0.71 | 0.0161 |
| `updating-the-socket-wan-interface-bandwidth#1` | Enforcement Licenses | -1.02 | 0.0284 |
| `performance-issues-for-socket-sites-troubleshooting#9` | Performance Consideration: Active/Active WAN Throughput | -1.10 | 0.0159 |
| `socket-mtu-and-dtls-tunnels#5` | Off-Cloud Traffic | -1.41 | 0.0315 |

**Latency:** 2.9 s · **tokens:** 4593 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q04 (basic): What are the default BGP Hold Time and keep-alive interval for a Cato site, and what happens if the two neighbors are configured with different Hold Times?

The default BGP Hold Time for a Cato site is 60 seconds and the default keep-alive interval is 20 seconds [configuring-bgp-neighbors-for-an-ipsec-connection]. If neighbors have different Hold Time values, the smallest value is used for the pair, and both neighbors always use the same Hold Time value [configuring-bgp-neighbors-for-an-ipsec-connection].

**Action:** auto_resolve

**Citations:**
- `configuring-bgp-neighbors-for-an-ipsec-connection` (https://knowledge.catonetworks.com/configuring-bgp-neighbors-for-an-ipsec-connection): Advanced BGP Settings; BGP with Multiple Active IPsec IKEv2 Tunnels; Defining a BGP Neighbor

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `configuring-bgp-neighbors-for-an-ipsec-connection#1` | Advanced BGP Settings | 5.47 | 0.0323 |
| `configuring-bgp-neighbors-for-a-cato-socket#1` | Advanced BGP Settings | 5.39 | 0.0328 |
| `configuring-bgp-neighbors-for-an-ipsec-connection#2` | Advanced BGP Settings | 4.92 | 0.0323 |
| `configuring-bgp-neighbors-for-a-cato-socket#2` | Advanced BGP Settings | 4.75 | 0.0328 |
| `configuring-bgp-neighbors-for-a-cato-socket#6` | Defining a BGP Neighbor | 2.81 | 0.0312 |

**Latency:** 2.9 s · **tokens:** 3892 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q05 (basic): How many BGP routes can a Socket accept from a neighbor before the session is affected, and what are the two recommended ways to reduce the advertised routes?

To reduce advertised BGP routes and overhead, you can configure BGP summary routes or use BGP filtering [working-with-bgp-summary-routes][configuring-bgp-neighbors-for-a-cato-socket]. To configure summary routes, navigate to Network > Sites, select your site, go to Site Settings > BGP, edit or add a BGP neighbor, select Summary routes in the Policy section, add your summary routes in CIDR notation, and click Apply [working-with-bgp-summary-routes].

**Action:** auto_resolve

**Citations:**
- `working-with-bgp-summary-routes` (https://knowledge.catonetworks.com/working-with-bgp-summary-routes): Prerequisites for Using BGP Summary Routes; BGP Summary Routes Use Cases; Configuring BGP Summary Routes
- `configuring-bgp-neighbors-for-a-cato-socket` (https://knowledge.catonetworks.com/configuring-bgp-neighbors-for-a-cato-socket): Defining a BGP Neighbor

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `working-with-bgp-summary-routes#1` | Prerequisites for Using BGP Summary Routes | 2.41 | 0.0291 |
| `working-with-bgp-summary-routes#2` | BGP Summary Routes Use Cases | 1.53 | 0.0278 |
| `configuring-bgp-neighbors-for-a-cato-socket#5` | Defining a BGP Neighbor | 0.38 | 0.0302 |
| `socket-version-25-0-release-notes#3` | Known Limitations | -0.31 | 0.0167 |
| `configuring-bgp-neighbors-for-an-ipsec-connection#6` | Defining a BGP Neighbor | -0.50 | 0.0328 |

**Latency:** 2.8 s · **tokens:** 4074 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q06 (intermediate): Which prerequisites and limits apply to BGP summary routes on Socket sites?

For Socket sites, BGP summary routes are supported on Sockets v19.x and higher, and the CIDR range must be between /8 and /30 [working-with-bgp-summary-routes]. The configuration limits are up to 256 summary routes per BGP peer and up to 5 communities per summary route [working-with-bgp-summary-routes].

**Action:** auto_resolve

**Citations:**
- `working-with-bgp-summary-routes` (https://knowledge.catonetworks.com/working-with-bgp-summary-routes): Prerequisites for Using BGP Summary Routes; BGP Summary Routes Use Cases; Configuring BGP Summary Routes

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `working-with-bgp-summary-routes#1` | Prerequisites for Using BGP Summary Routes | 4.18 | 0.0333 |
| `configuring-bgp-neighbors-for-a-cato-socket#5` | Defining a BGP Neighbor | 2.18 | 0.0290 |
| `product-updates-november-30-2026#2` | New Features & Enhancements | 1.93 | 0.0164 |
| `cloud-interconnect-for-azure-public-cloud#14` | Defining the BGP Settings for the Site | 1.31 | 0.0280 |
| `working-with-bgp-summary-routes#2` | BGP Summary Routes Use Cases | 1.31 | 0.0304 |

**Latency:** 2.6 s · **tokens:** 4223 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q07 (intermediate): What are the default BFD timers Cato recommends for an IPsec site versus a Cloud Interconnect site, and what must you do after changing BFD timers?

For IPsec sites, Cato's recommended default BFD values are 1000 ms transmit, 1000 ms receive, and a multiplier of 5 [configuring-bfd-for-bgp-neighbors]. For Cloud Interconnect sites, the default values are 500 ms transmit, 500 ms receive, and a multiplier of 3 [configuring-bfd-for-bgp-neighbors]. After modifying the BFD timers, you must disable and then enable the BFD session for the changes to take effect [configuring-bfd-for-bgp-neighbors].

**Action:** auto_resolve

**Citations:**
- `configuring-bfd-for-bgp-neighbors` (https://knowledge.catonetworks.com/configuring-bfd-for-bgp-neighbors): Configuring BFD for BGP Neighbors; Use Case; Known Limitations; Understanding BFD for BGP Enabled Sites; Using BFD for Cloud Interconnect Sites; Using BFD for IPsec Sites

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `configuring-bfd-for-bgp-neighbors#0` | Configuring BFD for BGP Neighbors | 1.79 | 0.0167 |
| `configuring-bfd-for-bgp-neighbors#1` | Use Case | 1.39 | 0.0299 |
| `configuring-bfd-for-bgp-neighbors#3` | Understanding BFD for BGP Enabled Sites | 1.08 | 0.0159 |
| `cato-socket-vs-ipsec-sites-and-tunnels#0` | Cato Socket vs IPsec Sites and Tunnels | 0.97 | 0.0320 |
| `recommendations-for-ipsec-connections#8` | Default IPsec Connectivity Settings for Cloud Providers | 0.23 | 0.0276 |

**Latency:** 2.9 s · **tokens:** 3869 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q08 (intermediate): On which site types does Cato support active BFD for BGP neighbors, and which UDP port does multi-hop BFD use?

Cato supports active (asynchronous) BFD for BGP neighbors on **IPsec sites** and **Cloud Interconnect sites**.  Passive‑mode BFD is available on all site types, including Sockets and vSockets.  For multi‑hop BFD sessions, Cato uses **UDP port 4784**.

If you need guidance on enabling BFD for a specific site, let us know the site ID and we can walk you through the configuration steps.

**Action:** auto_resolve

**Citations:**
- `configuring-bfd-for-bgp-neighbors` (https://knowledge.catonetworks.com/configuring-bfd-for-bgp-neighbors): Configuring BFD for BGP Neighbors; Use Case; Known Limitations; Understanding BFD for BGP Enabled Sites; Using BFD for Cloud Interconnect Sites; Using BFD for IPsec Sites

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `configuring-bfd-for-bgp-neighbors#0` | Configuring BFD for BGP Neighbors | 3.92 | 0.0331 |
| `configuring-bfd-for-bgp-neighbors#3` | Understanding BFD for BGP Enabled Sites | 3.74 | 0.0301 |
| `recovery-mechanisms-for-cato-site-types#13` | BGP-Based Routing Resiliency | 2.13 | 0.0156 |
| `using-bgp-in-the-cato-cloud#9` | Before You Begin Using BGP | 1.87 | 0.0312 |
| `using-bgp-in-the-cato-cloud#1` | How Does Cato Support BGP? | 1.62 | 0.0302 |

**Latency:** 3.3 s · **tokens:** 4536 · **models:** triage: gemini-3.5-flash-lite, resolution: openai/gpt-oss-120b (fallback: rate limit (429)) · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q09 (intermediate): A BGP session shows Disconnected. Which CMA views does the playbook use to find the disconnect reason and to verify the route table?

The BGP‑Session‑Disconnected playbook uses two CMA (Cato Management Application) views:

1. **Events view** – Home > Events.  Select the **BGP peers disconnected** preset to see the list of BGP disconnect events and the associated error code, which tells you why the session went down [xops-network-playbook-bgp-session-disconnected][xops-network-playbook-bgp-session-disconnected].
2. **Site configuration / routing view** – Network > Sites > *<site name>* > Site Configuration > BGP (to see the BGP weight/metric) and the **Routing** tab for the site’s routing table.  This lets you verify that the routes are being advertised and that the correct metric is applied [access-to-internal-resources-troubleshooting].

**Next steps**
1. Open the Events page, apply the **BGP peers disconnected** preset, and note the disconnect error code.
2. Navigate to the affected site’s **Site Configuration > BGP** page to review the weight/metric settings.
3. Open the site’s **Routing** tab and confirm the expected routes appear with the correct metrics.

If you need further assistance interpreting the error code or the routing table, let me know which site you’re looking at and we can dive deeper.

**Action:** auto_resolve

**Citations:**
- `xops-network-playbook-bgp-session-disconnected` (https://knowledge.catonetworks.com/xops-network-playbook-bgp-session-disconnected): XOps Network Playbook - BGP Session Disconnected; Step 2 - Troubleshooting the BGP Disconnected Status; Clarify BGP Session Disconnection Reason
- `access-to-internal-resources-troubleshooting` (https://knowledge.catonetworks.com/access-to-internal-resources-troubleshooting): Resolving Routing issues; Resolving False Positive IPS/Anti-Malware blocks; Firewall Rule Ordering; Resolving Domain Name Mismatching Issues

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `access-to-internal-resources-troubleshooting#15` | Resolving Routing issues | 2.09 | 0.0297 |
| `xops-network-playbook-bgp-session-disconnected#0` | XOps Network Playbook - BGP Session Disconnected | 1.59 | 0.0318 |
| `xops-network-playbook-bgp-session-disconnected#4` | Step 2 - Troubleshooting the BGP Disconnected Status | 1.05 | 0.0291 |
| `xops-network-playbook-cloud-interconnect-site-is-disconnected#2` | The site is down due to a disconnected BGP session | 0.64 | 0.0286 |
| `xops-network-playbook-bgp-session-disconnected#5` | Clarify BGP Session Disconnection Reason | 0.55 | 0.0321 |

**Latency:** 15.1 s · **tokens:** 4460 · **models:** triage: gemini-3.5-flash-lite, resolution: openai/gpt-oss-120b (fallback: rate limit (429)) · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q10 (basic): An IPsec IKEv2 site logs NO_PROPOSAL_CHOSEN. What does it mean and how do you find exactly which parameters are being proposed?

The NO_PROPOSAL_CHOSEN error indicates that one of the algorithms or DH groups configured in the Cato Management Application does not match the configuration of your remote peer [ipsec-site-connectivity-troubleshooting]. To find exactly which parameters are being proposed, download the packet capture (PCAP) file from the site's IPsec tab and inspect the IKE_AUTH message containing the CHILD_SA proposal, specifically reviewing the Transform Payload within the Security Association payload [xops-network-playbook-ipsec-phase2-failure].

**Action:** auto_resolve

**Citations:**
- `ipsec-site-connectivity-troubleshooting` (https://knowledge.catonetworks.com/ipsec-site-connectivity-troubleshooting): Troubleshooting Disconnected or Unstable IPSec Site in CMA
- `xops-network-playbook-ipsec-phase2-failure` (https://knowledge.catonetworks.com/xops-network-playbook-ipsec-phase2-failure): XOps Network Playbook - IPsec Phase2 Failure; Symptoms; Using the Story Drill-down; Review Tunnel Timeline; Step 2 - Resolving Discovered Issues; TS UNACCEPTABLE; Raising Cases to Cato Support

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `xops-network-playbook-ipsec-phase2-failure#4` | Step 2 - Resolving Discovered Issues | 3.00 | 0.0321 |
| `ipsec-site-connectivity-troubleshooting#6` | Troubleshooting Disconnected or Unstable IPSec Site in CMA | 2.00 | 0.0164 |
| `troubleshooting-ipsec-connectivity#8` | Timeline Log Failure Connectivity Messages | 0.76 | 0.0296 |
| `xops-network-playbook-ipsec-phase2-failure#3` | Review Tunnel Timeline | -0.34 | 0.0167 |
| `cato-ipsec-guide-ikev1-vs-ikev2#3` | Switching from IKEv1 to IKEv2 in the Cato Management Application | -0.42 | 0.0262 |

**Latency:** 3.3 s · **tokens:** 5012 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q11 (advanced): Why does a Cisco ASA return TS_UNACCEPTABLE to a Cato IPsec proposal, and how can it be fixed?

Root cause: A Cisco ASA sends a TS_UNACCEPTABLE message because it only supports a single traffic selector (TS) in each child SA, whereas Cato sends multiple TS in the same payload by default [xops-network-playbook-ipsec-phase2-failure]. To fix this, enable the configuration to send each TS in a separate packet under Site Configuration > Advanced Configuration [xops-network-playbook-ipsec-phase2-failure].

**Action:** auto_resolve

**Citations:**
- `xops-network-playbook-ipsec-phase2-failure` (https://knowledge.catonetworks.com/xops-network-playbook-ipsec-phase2-failure): XOps Network Playbook - IPsec Phase2 Failure; Symptoms; Using the Story Drill-down; Review Tunnel Timeline; Step 2 - Resolving Discovered Issues; TS UNACCEPTABLE; Raising Cases to Cato Support

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `xops-network-playbook-ipsec-phase2-failure#6` | TS UNACCEPTABLE | 3.63 | 0.0331 |
| `configuring-ipsec-ikev2-sites#18` | Sending a Single Traffic Selector for IKEv2 Sites | 2.91 | 0.0323 |
| `ipsec-tunnel-fails-to-establish-with-ts-unacceptable-meraki-vpn-health-check#0` | Issue | 1.93 | 0.0301 |
| `xops-network-playbook-ipsec-phase2-failure#5` | TS UNACCEPTABLE | 1.70 | 0.0304 |
| `ipsec-tunnel-fails-to-establish-with-ts-unacceptable-meraki-vpn-health-check#1` | Environment | 1.65 | 0.0292 |

**Latency:** 3.1 s · **tokens:** 4357 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q12 (basic): Which IPsec encryption algorithms does Cato recommend for sites with 100 Mbps or more, and why?

For IPsec sites with bandwidth of 100 Mbps or more, Cato recommends using only the AES 128 GCM-16 or AES 256 GCM-16 algorithms [cato-cloud-thresholds-and-limits][recommendations-for-ipsec-connections]. GCM encryption is recommended because it is more efficient and scalable than CBC, which enables better performance and reliability for high-throughput encrypted traffic in the Cato Cloud [cato-cloud-thresholds-and-limits][recommendations-for-ipsec-connections].

**Action:** auto_resolve

**Citations:**
- `cato-cloud-thresholds-and-limits` (https://knowledge.catonetworks.com/cato-cloud-thresholds-and-limits): Supported Encryption Algorithms Based on IPsec Site Bandwidth; Supported Throughput for Cato Sites; Throughput for the Socket Sites; Throughput for vSocket Sites; Throughput for IPsec and Cloud Interconnect Sites; Supported Throughput for Cato Clients
- `recommendations-for-ipsec-connections` (https://knowledge.catonetworks.com/recommendations-for-ipsec-connections): Selecting Specific Encryption Algorithms

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `cato-cloud-thresholds-and-limits#4` | Supported Encryption Algorithms Based on IPsec Site Bandwidth | 5.46 | 0.0321 |
| `recommendations-for-ipsec-connections#4` | Selecting Specific Encryption Algorithms | 4.67 | 0.0325 |
| `configuring-ipsec-ikev1-sites#3` | Configuring an IPsec IKEv1 Site | 4.31 | 0.0317 |
| `configuring-ipsec-ikev2-sites#8` | Prerequisites | 3.80 | 0.0325 |
| `cato-socket-vs-ipsec-sites-and-tunnels#0` | Cato Socket vs IPsec Sites and Tunnels | 2.09 | 0.0152 |

**Latency:** 3.2 s · **tokens:** 5107 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q13 (basic): Why does Cato recommend selecting 'Initiate connection by Cato' for IKEv2 sites?

Cato recommends selecting 'Initiate connection by Cato' because edge devices typically use long delays between reconnect attempts and take a long time to negotiate, whereas Cato can initiate the connection much faster and minimize downtime [recommendations-for-ipsec-connections][configuring-sites-with-ipsec-connections].

**Action:** auto_resolve

**Citations:**
- `recommendations-for-ipsec-connections` (https://knowledge.catonetworks.com/recommendations-for-ipsec-connections): Use Cato as a Connection Initiator; Default IPsec Connectivity Settings for Cloud Providers; Select the Exact Configuration Settings
- `configuring-sites-with-ipsec-connections` (https://knowledge.catonetworks.com/configuring-sites-with-ipsec-connections): Selecting the IPsec IKEv1 Connection Type; Configuring IKEv2 Settings

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `recommendations-for-ipsec-connections#7` | Use Cato as a Connection Initiator | 6.38 | 0.0333 |
| `cato-ipsec-guide-ikev1-vs-ikev2#3` | Switching from IKEv1 to IKEv2 in the Cato Management Application | 5.71 | 0.0325 |
| `selecting-the-connection-type-for-a-site#1` | Which IPsec Connection Type Do I Use? | 4.33 | 0.0323 |
| `configuring-sites-with-ipsec-connections#6` | Configuring IKEv2 Settings | 4.06 | 0.0315 |
| `configuring-sites-with-ipsec-connections#1` | Selecting the IPsec IKEv1 Connection Type | 3.57 | 0.0161 |

**Latency:** 2.8 s · **tokens:** 3924 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q14 (intermediate): What is the maximum length of the IPsec pre-shared key, and what is lost when a site's Connection Type is changed from IKEv1 to IKEv2?

The IPsec pre-shared key (PSK) can be set up to 64 characters [configuring-ipsec-ikev1-sites]. When changing a site connection type from IKEv1 to IKEv2, make sure your edge device supports the specific IKEv2 parameters available in the Cato Management Application; otherwise, use IKEv1 [recommendations-for-ipsec-connections]. To update these settings, navigate to Network > Sites, select the site, and go to Site Settings > IPsec [configuring-ipsec-ikev1-sites].

**Action:** auto_resolve

**Citations:**
- `configuring-ipsec-ikev1-sites` (https://knowledge.catonetworks.com/configuring-ipsec-ikev1-sites): Configuring an IPsec IKEv1 Site
- `recommendations-for-ipsec-connections` (https://knowledge.catonetworks.com/recommendations-for-ipsec-connections): Using IKEv1 or IKEv2

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `configuring-ipsec-ikev1-sites#3` | Configuring an IPsec IKEv1 Site | -0.93 | 0.0328 |
| `POL-CRED#0` | POL-CRED: Credential hygiene in support conversations (internal policy) | -1.34 | 0.0164 |
| `configuring-ipsec-ikev1-sites#5` | Configuring an IPsec IKEv1 Site | -1.65 | 0.0154 |
| `sample-procedure-adding-a-site-with-ipsec-ikev1#1` | Example of Creating a New IPsec IKEv1Site | -2.10 | 0.0152 |
| `recommendations-for-ipsec-connections#6` | Using IKEv1 or IKEv2 | -2.67 | 0.0309 |

**Latency:** 2.9 s · **tokens:** 4638 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q15 (advanced): A tunnel to Azure comes up but fails at rekey. What Azure behaviour around PFS/DH groups explains this?

Azure handles PFS differently based on whether it acts as the initiator or responder for a Child SA: when Azure is the initiator, it does not send a DH group by default, whereas as a responder it accepts a DH group from the peer [recommendations-for-ipsec-connections]. To ensure compatibility, either set the DH group to None under the Auth Message Parameters section in the Cato Management Application or configure a custom policy in Azure that matches your Cato configuration [recommendations-for-ipsec-connections].

**Action:** auto_resolve

**Citations:**
- `recommendations-for-ipsec-connections` (https://knowledge.catonetworks.com/recommendations-for-ipsec-connections): Selecting a Suitable Diffie-Helman Group; Configuring Child Security Association (SA); Default IPsec Connectivity Settings for Cloud Providers; Select the Exact Configuration Settings

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `recommendations-for-ipsec-connections#8` | Default IPsec Connectivity Settings for Cloud Providers | 2.48 | 0.0331 |
| `recommendations-for-ipsec-connections#2` | Selecting a Suitable Diffie-Helman Group | 1.62 | 0.0328 |
| `recommendations-for-ipsec-connections#3` | Configuring Child Security Association (SA) | -1.41 | 0.0164 |
| `ipsec-site-connectivity-troubleshooting#6` | Troubleshooting Disconnected or Unstable IPSec Site in CMA | -2.05 | 0.0156 |
| `xops-network-playbook-ipsec-phase2-failure#4` | Step 2 - Resolving Discovered Issues | -2.83 | 0.0159 |

**Latency:** 3.2 s · **tokens:** 4314 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q16 (basic): What are the requirements for enabling IP Overlapping between sites, and what is the default Cato system range?

To enable IP Overlapping between sites, your account must meet the following requirements: it must NOT use Static Range Translation, one range must be smaller and fully contained within the other, all Sockets must be version 6.1 or higher, each site must have a unique IP address for its Native Range, and the Cato system range or remote access user IP range cannot be contained within an overlapping range [configuring-your-account-to-support-ip-overlapping]. The default Cato system range is 10.254.254.0/24 [configuring-your-account-to-support-ip-overlapping].

**Action:** auto_resolve

**Citations:**
- `configuring-your-account-to-support-ip-overlapping` (https://knowledge.catonetworks.com/configuring-your-account-to-support-ip-overlapping): Overview of IP Overlapping and the Cato Cloud; Requirements for IP Overlapping; Enabling IP Overlapping for the Account; Example of IP Overlapping Between Sites

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `configuring-your-account-to-support-ip-overlapping#1` | Requirements for IP Overlapping | 6.49 | 0.0333 |
| `configuring-your-account-to-support-ip-overlapping#0` | Overview of IP Overlapping and the Cato Cloud | 2.73 | 0.0306 |
| `configuring-system-settings-for-the-account#1` | Configuring Static Range Translation | 1.86 | 0.0308 |
| `troubleshooting-scenarios-for-issues-with-the-cato-client#7` | Cato Client IP Range Conflicts with Local Network | 1.86 | 0.0306 |
| `what-is-cato-private-access#8` | Mergers and Acquisitions with Overlapping IP Environments | 1.69 | 0.0284 |

**Latency:** 2.7 s · **tokens:** 3293 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q17 (basic): Which alternate UDP port can DTLS tunnels use, when is it recommended, and what are the version prerequisites?

Cato allows configuring UDP port 1337 as the preferred alternate DTLS port, falling back to port 443 [using-an-alternate-udp-port-for-socket-and-client-dtls-traffic]. This is recommended as a best practice for accounts with Socket sites and Client users located in regions with restrictive network controls or traffic filtering like China, where UDP port 443 can experience packet loss [using-an-alternate-udp-port-for-socket-and-client-dtls-traffic]. The version prerequisites are Socket v26 and higher for Socket sites, and Windows Client v6.4 and higher for Client traffic [using-an-alternate-udp-port-for-socket-and-client-dtls-traffic].

**Action:** auto_resolve

**Citations:**
- `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic` (https://knowledge.catonetworks.com/using-an-alternate-udp-port-for-socket-and-client-dtls-traffic): Using an Alternate UDP Port for Socket and Client DTLS Traffic; Prerequisites; Configuring the Alternate DTLS UDP Port

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic#1` | Prerequisites | 3.63 | 0.0323 |
| `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic#0` | Using an Alternate UDP Port for Socket and Client DTLS Traffic | 3.50 | 0.0325 |
| `understanding-cato-networking-in-china#6` | UDP Port 1337 for China Socket and Client DTLS Traffic | 3.29 | 0.0315 |
| `account-network-settings#4` | [Using an Alternate UDP Port for Socket and Client DTLS Traffic](https://knowledge.catonetworks.com/docs/using-an-alternate-udp-port-for-socket-and-client-dtls-traffic.md) | 1.98 | 0.0323 |
| `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic#2` | Configuring the Alternate DTLS UDP Port | 1.92 | 0.0323 |

**Latency:** 2.6 s · **tokens:** 3422 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q18 (basic): Why might throughput drop for a Socket placed behind a third-party firewall, and what is the recommended fix?

Throughput can drop when a Cato Socket sits behind a third‑party firewall because the firewall often applies UDP‑flood protection, deep‑packet inspection, MTU limits or QoS shaping to the DTLS tunnel traffic. These controls can throttle or fragment the packets, causing the observed slowdown.

**Recommended fix**
1. Log into the firewall and **disable the UDP‑flood (or similar rate‑limiting) protection** for the Cato tunnel ports.
2. Verify the firewall MTU matches the Cato Socket’s MTU (typically 1500 bytes) – adjust the MTU or enable fragmentation if needed.
3. Review any QoS or traffic‑shaping policies that affect UDP/DTLS traffic and either raise the limit or exclude the Cato tunnel from shaping.
4. If the firewall performs deep‑packet inspection, consider disabling it for the Cato tunnel or moving the Socket out of the firewall path.
5. After making the changes, run a speed test to confirm the throughput has returned to expected levels.

These steps address the most common firewall‑related causes of reduced Socket throughput. [performance-troubleshooting-socket-behind-a-third-party-firewall]

**Action:** auto_resolve

**Citations:**
- `performance-troubleshooting-socket-behind-a-third-party-firewall` (https://knowledge.catonetworks.com/performance-troubleshooting-socket-behind-a-third-party-firewall): Challenge

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `cato-sockets#9` | [Performance Troubleshooting: Socket Behind a Third-Party Firewall](https://knowledge.catonetworks.com/docs/performance-troubleshooting-socket-behind-a-third-party-firewall.md) | 4.62 | 0.0295 |
| `performance-troubleshooting-socket-behind-a-third-party-firewall#0` | Challenge | 4.57 | 0.0323 |
| `troubleshooting-socket-site-packet-loss#4` | **2. Cato discarded** | -0.11 | 0.0152 |
| `cato-cloud-thresholds-and-limits#6` | Throughput for the Socket Sites | -0.50 | 0.0147 |
| `packet-loss-mitigation-for-multi-tunnel-links#4` | Considering the Links Bandwidth Configuration | -0.81 | 0.0149 |

**Latency:** 4.4 s · **tokens:** 5401 · **models:** triage: openai/gpt-oss-120b (fallback: rate limit (429)), resolution: openai/gpt-oss-120b (fallback: rate limit (429)) · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q19 (basic): How does the secondary Socket decide to take over in a Socket HA pair, and what does it do right after taking over?

In a Socket HA pair, the primary Socket holds the Master status and the secondary holds the Standby status during normal operation [what-is-socket-ha]. The secondary Socket takes over and becomes the Master when it stops receiving HA keepalive messages from the primary Socket for three seconds while its own LAN port is in the connected state, or if the primary Socket loses Internet connectivity on all Cato links for more than 10 seconds and stops transmitting keepalive messages [what-is-socket-ha]. If the secondary Socket remains active for more than 35 seconds after taking over, a Socket Fail-Over event is generated [what-is-socket-ha].

**Action:** auto_resolve

**Citations:**
- `what-is-socket-ha` (https://knowledge.catonetworks.com/what-is-socket-ha): Understanding Socket High Availability and Failover; Socket HA with a Single LAN Port; Do Internet Connectivity Issues Cause Socket Failover?; Socket HA Failover Events; Defining Notifications for Socket High Availability Failover

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `what-is-socket-ha#18` | Socket HA Failover Events | 2.34 | 0.0286 |
| `what-is-socket-ha#10` | Socket HA with a Single LAN Port | 2.31 | 0.0156 |
| `manually-upgrading-a-socket#6` | Manually Upgrading for HA Deployments | 1.43 | 0.0147 |
| `what-is-socket-ha#2` | Understanding Socket High Availability and Failover | 1.13 | 0.0164 |
| `what-is-socket-ha#16` | Do Internet Connectivity Issues Cause Socket Failover? | 0.74 | 0.0149 |

**Latency:** 3.1 s · **tokens:** 3618 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q20 (intermediate): What is an HA split-brain condition, how do you recognise it in CMA, and which Socket carries traffic while it lasts?

A split-brain condition occurs when both Sockets hold the Master role simultaneously, typically caused by a LAN connectivity problem that prevents HA keepalive messages from reaching the secondary Socket [what-is-socket-ha]. In the Cato Management Application (CMA), you can recognize it when both the primary and secondary Sockets show a **Master** status, the **Keepalive** condition is **Failed**, and the HA **Status** displays as **NOT READY** [what-is-socket-ha]. During this time, the secondary Socket handles all site traffic: downstream traffic is routed to it because the PoP detects it as the new Master and updates the preferred metric, while upstream traffic is directed there because the secondary Socket sends a GARP message to the LAN to update ARP and MAC tables [what-is-socket-ha].

**Action:** auto_resolve

**Citations:**
- `what-is-socket-ha` (https://knowledge.catonetworks.com/what-is-socket-ha): Socket HA and Split-Brain Condition; HA Socket Connectivity to the Cato Cloud; LAN Connectivity and Socket HA; Socket HA with a Single LAN Port; Socket HA with Multiple LAN Ports

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `what-is-socket-ha#6` | Socket HA and Split-Brain Condition | 3.78 | 0.0333 |
| `aws-ha-vsocket-troubleshooting#8` | Troubleshooting HA Status Not Ready | 0.89 | 0.0315 |
| `what-is-socket-ha#11` | Socket HA with Multiple LAN Ports | 0.70 | 0.0328 |
| `manually-activate-socket-ha-failover#1` | How Manual Failover Works | 0.26 | 0.0296 |
| `what-is-socket-ha#10` | Socket HA with a Single LAN Port | 0.09 | 0.0318 |

**Latency:** 3.4 s · **tokens:** 4587 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q21 (basic): Can an X1600 and an X1600 LTE Socket form an HA pair? What about X1500 and X1500B?

Socket HA sites require two Sockets with the same Socket type, so mixing an X1600 and an X1600 LTE is not supported, but you can use any two X1500 A/B/C models in an HA pair [what-is-socket-ha].

**Action:** auto_resolve

**Citations:**
- `what-is-socket-ha` (https://knowledge.catonetworks.com/what-is-socket-ha): Socket High Availability and Different Socket Models

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `hardware#2` | Licensing | 2.38 | 0.0161 |
| `what-is-socket-ha#1` | Socket High Availability and Different Socket Models | 2.06 | 0.0333 |
| `socket-high-availability-failover-fails-due-to-meraki-switch-garp-limitation#0` | Issue | 0.86 | 0.0149 |
| `socket-ha-status-troubleshooting#0` | Overview | 0.20 | 0.0152 |
| `configuring-a-kvm-vsocket-in-proxmox-ve#14` | High Availability (HA) Deployment | -0.03 | 0.0145 |

**Latency:** 5.5 s · **tokens:** 3233 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q22 (basic): What are the prerequisites for triggering a manual HA failover from CMA, and what status is expected about two minutes later?

Before triggering a manual HA failover, ensure both Sockets are running Socket version 24 or higher and the HA state is Ready in the CMA [manually-activate-socket-ha-failover]. Approximately 120 seconds after triggering, both Sockets will appear as Master, and the status will display as Not Ready (In HA Failover) [manually-activate-socket-ha-failover].

**Action:** auto_resolve

**Citations:**
- `manually-activate-socket-ha-failover` (https://knowledge.catonetworks.com/manually-activate-socket-ha-failover): Manually Activate Socket HA Failover; How Manual Failover Works; Prerequisites; Activating Manual HA Failover; Reverting to the Primary Socket

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `manually-activate-socket-ha-failover#0` | Manually Activate Socket HA Failover | 1.04 | 0.0308 |
| `manually-activate-socket-ha-failover#2` | Prerequisites | 0.08 | 0.0328 |
| `manually-activate-socket-ha-failover#1` | How Manual Failover Works | 0.06 | 0.0331 |
| `product-updates-november-10-2025#3` | New Features & Enhancements | 0.02 | 0.0315 |
| `socket-high-availability-failover-fails-due-to-meraki-switch-garp-limitation#0` | Issue | -3.13 | 0.0256 |

**Latency:** 2.8 s · **tokens:** 3096 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q23 (intermediate): Which conditions generate an 'HA Not Ready' connectivity event, and when is 'HA Ready' generated afterwards?

An 'HA Not Ready' connectivity event is generated when there is a failover in an HA configuration where the original secondary Socket reports as primary and the original primary Socket is disconnected, or when both Sockets report as the primary Socket for 30 seconds [monitoring-your-site-with-connectivity-events]. An 'HA Ready' event is generated when one Socket reports as primary and the other reports as secondary for 30 seconds following an HA Not Ready event [monitoring-your-site-with-connectivity-events].

**Action:** auto_resolve

**Citations:**
- `monitoring-your-site-with-connectivity-events` (https://knowledge.catonetworks.com/monitoring-your-site-with-connectivity-events): Overview of Connectivity Event Types

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `xops-network-playbook-ha-status-is-not-ready#0` | Overview | 2.50 | 0.0164 |
| `aws-ha-vsocket-troubleshooting#8` | Troubleshooting HA Status Not Ready | 2.23 | 0.0265 |
| `socket-ha-status-troubleshooting#1` | Symptoms | 1.15 | 0.0149 |
| `monitoring-your-site-with-connectivity-events#4` | Overview of Connectivity Event Types | 0.93 | 0.0331 |
| `manually-activate-socket-ha-failover#2` | Prerequisites | 0.87 | 0.0276 |

**Latency:** 2.8 s · **tokens:** 3862 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q24 (basic): After how long is a 'Disconnected' connectivity event generated for an active link, and after how long is 'Connected' generated?

For an active link, a Connected event is generated after the tunnel is connected to the PoP for 30 seconds [monitoring-your-site-with-connectivity-events], and a Disconnected event is generated if the tunnel to the PoP is disconnected for more than 2.5 minutes [monitoring-your-site-with-connectivity-events].

**Action:** auto_resolve

**Citations:**
- `monitoring-your-site-with-connectivity-events` (https://knowledge.catonetworks.com/monitoring-your-site-with-connectivity-events): Overview of Connectivity Event Types; Enabling Connectivity Alerts; Example of a Connectivity Event

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `monitoring-your-site-with-connectivity-events#3` | Overview of Connectivity Event Types | 3.62 | 0.0323 |
| `monitoring-your-site-with-connectivity-events#4` | Overview of Connectivity Event Types | 1.72 | 0.0299 |
| `working-with-link-health-rules#6` | Example Connectivity Health Rules and Behaviors | 1.57 | 0.0315 |
| `analyzing-events-in-your-network#1` | Overview | 1.04 | 0.0167 |
| `working-with-link-health-rules#3` | Managing Health Rules | 1.03 | 0.0316 |

**Latency:** 2.9 s · **tokens:** 4309 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q25 (intermediate): When all active links have unacceptable SLA, how does the Socket evaluate moving to another PoP, and how long does the evaluation take?

When the Socket sees that **all active links** are below the acceptable SLA thresholds (e.g., packet‑loss, latency, or jitter), it marks the site as having *unacceptable SLA* and begins the PoP‑switch remediation flow.

1. **Initial SLA evaluation** – The Socket starts a short‑term evaluation window of **40‑50 seconds**, checking the link metrics every 10 seconds. If any link meets the SLA, the Socket stays on the current PoP; if **all links remain unacceptable**, the Socket proceeds to the next step.
2. **PoP selection** – With no acceptable active link, the Socket either activates a lower‑precedence passive link (if configured) or, when no passive link meets the SLA, it **connects to a different PoP**. The same 40‑50 second evaluation is performed for the new PoP.
3. **Re‑evaluation** – After the new PoP is selected, the Socket repeats the 40‑50 second SLA check. If the links to the new PoP meet the thresholds, the connection is kept; otherwise, the Socket may try another PoP.
4. **Return to preferred PoP** – If the original (nearest) PoP becomes healthy again, the Socket will attempt to reconnect to it after **60 minutes**, verifying that the SLA is acceptable before switching back.

The overall evaluation period for deciding whether to move to another PoP is therefore **up to 40‑50 seconds per attempt**, with checks every 10 seconds, and a 60‑minute back‑off before trying the original PoP again. This behavior is described in the Cato knowledge base under *Operating with Unacceptable SLA* and *Example of Connecting to a Different PoP for Unacceptable Connectivity SLA* [understanding-acceptable-and-unacceptable-sla-for-sites] and the *Using Cato Smart SLA* section which notes the 10‑minute broader SLA window for link health decisions [configuring-the-connection-sla-settings-for-active-passive-socket-sites].

**Action:** auto_resolve

**Citations:**
- `understanding-acceptable-and-unacceptable-sla-for-sites` (https://knowledge.catonetworks.com/understanding-acceptable-and-unacceptable-sla-for-sites): Operating with Unacceptable SLA; Example of Connecting to a Different PoP for Unacceptable Connectivity SLA; Reconnecting to the Original PoP
- `configuring-the-connection-sla-settings-for-active-passive-socket-sites` (https://knowledge.catonetworks.com/configuring-the-connection-sla-settings-for-active-passive-socket-sites): Using Cato Smart SLA

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `understanding-acceptable-and-unacceptable-sla-for-sites#8` | Example of Connecting to a Different PoP for Unacceptable Connectivity SLA | 6.35 | 0.0325 |
| `understanding-acceptable-and-unacceptable-sla-for-sites#6` | Operating with Unacceptable SLA | 6.00 | 0.0309 |
| `configuring-the-connection-sla-settings-for-active-passive-socket-sites#4` | Using Cato Smart SLA | 5.49 | 0.0265 |
| `what-is-cato-sd-wan#6` | Connection Health | 5.06 | 0.0156 |
| `understanding-acceptable-and-unacceptable-sla-for-sites#9` | Example of Connecting to a Different PoP for Unacceptable Connectivity SLA | 5.05 | 0.0304 |

**Latency:** 4.0 s · **tokens:** 4715 · **models:** triage: openai/gpt-oss-120b (fallback: rate limit (429)), resolution: openai/gpt-oss-120b (fallback: rate limit (429)) · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q26 (basic): What does Last Mile Monitoring probe by default, how many probes can a rule carry, and what is the default probe interval?

By default, Last Mile Monitoring probes measure quality for ISP links to facebook.com, google.com, and amazon.com (or www.amazon.com) [last-mile-monitoring-probes-and-connectivity]. Each rule can carry up to 5 probes [last-mile-monitoring-probes-and-connectivity], and the default probe interval is 60 seconds [last-mile-monitoring-probes-and-connectivity].

**Action:** auto_resolve

**Citations:**
- `last-mile-monitoring-probes-and-connectivity` (https://knowledge.catonetworks.com/last-mile-monitoring-probes-and-connectivity): Last Mile Monitoring Probes and Connectivity; Probes; Enabling the Last Mile Monitoring Probes Policy; Configuring the Last Mile Monitoring Probe Policy; Configure a Last Mile Monitoring Policy Rule

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `last-mile-monitoring-probes-and-connectivity#3` | Configuring the Last Mile Monitoring Probe Policy | 2.92 | 0.0333 |
| `last-mile-monitoring-probes-and-connectivity#4` | Configure a Last Mile Monitoring Policy Rule | 2.63 | 0.0320 |
| `last-mile-monitoring-probes-and-connectivity#1` | Probes | 2.20 | 0.0309 |
| `last-mile-monitoring-probes-and-connectivity#2` | Enabling the Last Mile Monitoring Probes Policy | 1.29 | 0.0318 |
| `the-user-experience-monitoring-drill-down-page-remote-and-office-users#16` | Connection Details > Last Mile | 1.00 | 0.0275 |

**Latency:** 2.9 s · **tokens:** 3639 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q27 (basic): Which KPIs can a Link Quality rule monitor, and what should you export from a Link Quality SLA story to raise a case with the ISP?

A Link Quality health rule can monitor any of the following KPIs:
- Packet Loss
- Jitter
- Latency (Distance in ms)
- Congestion
These thresholds are evaluated with an OR relationship, so an alert is generated when any one exceeds its configured limit [xops-network-playbook-link-quality-sla][working-with-link-health-rules].

When you need to open a case with your ISP, export the diagnostic data from the Link Quality SLA story:
1. Open the story drill‑down page for the affected site.
2. Click **Actions** → **Export data to ISP template**.
3. Select the incident timestamp and the specific link.
4. Retrieve the **Traceroute** and **ICMP (ping)** results shown in the **Underlay Raw Data** panel.
5. Copy the data and attach it to your support case with the ISP.
These exported ping and traceroute results provide the ISP with the necessary last‑mile connectivity evidence [xops-network-playbook-link-quality-sla][retrieving-diagnostic-data-with-site-operations-story-actions].

**Action:** auto_resolve

**Citations:**
- `xops-network-playbook-link-quality-sla` (https://knowledge.catonetworks.com/xops-network-playbook-link-quality-sla): XOps Network Playbook - Link Quality SLA; Step 1 - Verifying the Link Quality Is Impacted; Reviewing Site Network Analytics; (Optional) Step 2 - Review Ping & Traceroute data; Step 3 - Troubleshooting Link Quality Issues
- `working-with-link-health-rules` (https://knowledge.catonetworks.com/working-with-link-health-rules): Monitoring Link Quality with Health Rules
- `retrieving-diagnostic-data-with-site-operations-story-actions` (https://knowledge.catonetworks.com/retrieving-diagnostic-data-with-site-operations-story-actions): Retrieving and Exporting Traceroute and ICMP Results

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `xops-network-playbook-link-quality-sla#0` | XOps Network Playbook - Link Quality SLA | 3.88 | 0.0333 |
| `working-with-link-health-rules#7` | Monitoring Link Quality with Health Rules | 1.53 | 0.0152 |
| `xops-network-playbook-link-quality-sla#3` | (Optional) Step 2 - Review Ping & Traceroute data | 1.29 | 0.0328 |
| `retrieving-diagnostic-data-with-site-operations-story-actions#1` | Retrieving and Exporting Traceroute and ICMP Results | -0.26 | 0.0318 |
| `configuring-the-connection-sla-settings-for-active-active-socket-sites#2` | Link Health Evaluation | -1.01 | 0.0143 |

**Latency:** 4.1 s · **tokens:** 5089 · **models:** triage: openai/gpt-oss-120b (fallback: rate limit (429)), resolution: openai/gpt-oss-120b (fallback: rate limit (429)) · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q28 (intermediate): After a Socket upgrade the site is down and events show 'No open tunnel after grace time'. How long is the grace period, and what must be done before rebooting the Socket?

The grace period for a Socket upgrade is 10 minutes (or up to 17 minutes depending on reporting) [socket-upgrade-failure-troubleshooting][connectivity-requirements-for-socket-upgrades]. Before rebooting the Socket, you must connect a console cable to collect the console logs, as Socket logs get lost after a reboot [socket-upgrade-failure-troubleshooting].

**Action:** auto_resolve

**Citations:**
- `socket-upgrade-failure-troubleshooting` (https://knowledge.catonetworks.com/socket-upgrade-failure-troubleshooting): Tunnel is Established After an Upgrade Failure; Tunnel Fails to Establish after an Upgrade; CMA Manual Upgrade; Resolving Inaccessible Socket after an Upgrade; Raising cases to Cato Support
- `connectivity-requirements-for-socket-upgrades` (https://knowledge.catonetworks.com/connectivity-requirements-for-socket-upgrades): Connectivity Requirements

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `socket-upgrade-failure-troubleshooting#10` | Tunnel Fails to Establish after an Upgrade | 2.32 | 0.0331 |
| `connectivity-requirements-for-socket-upgrades#2` | Connectivity Requirements | 2.24 | 0.0303 |
| `socket-upgrade-failure-troubleshooting#8` | Tunnel is Established After an Upgrade Failure | 2.22 | 0.0321 |
| `socket-upgrade-failure-troubleshooting#11` | CMA Manual Upgrade | 1.43 | 0.0271 |
| `socket-upgrade-failure-troubleshooting#12` | Resolving Inaccessible Socket after an Upgrade | 1.06 | 0.0159 |

**Latency:** 2.6 s · **tokens:** 4089 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q29 (intermediate): What connectivity requirement about upstream TLS inspection applies to Socket upgrades, and which ports must be connected for a gradual upgrade on an X1700?

For gradual Socket upgrades on an X1700, connect Port 1 or Port 9 (available with the add-on card) to the Cato Cloud [connectivity-requirements-for-socket-upgrades]. Additionally, HTTPS traffic from the Socket's WAN IP address must be excluded from any upstream device's SSL/TLS inspection to prevent upgrade failure [connectivity-requirements-for-socket-upgrades].

**Action:** auto_resolve

**Citations:**
- `connectivity-requirements-for-socket-upgrades` (https://knowledge.catonetworks.com/connectivity-requirements-for-socket-upgrades): Connectivity Requirements for Socket Upgrades; Socket Port Requirements; Connectivity Requirements

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `connectivity-requirements-for-socket-upgrades#1` | Socket Port Requirements | 4.35 | 0.0325 |
| `connectivity-requirements-for-socket-upgrades#2` | Connectivity Requirements | 4.17 | 0.0331 |
| `connectivity-requirements-for-socket-upgrades#0` | Connectivity Requirements for Socket Upgrades | 1.10 | 0.0161 |
| `product-updates-march-2-2026#2` | New Features & Enhancements | -0.66 | 0.0152 |
| `understanding-cato-s-managed-socket-upgrade-service#0` | Understanding Cato's Managed Socket Upgrade Service | -0.70 | 0.0149 |

**Latency:** 2.7 s · **tokens:** 3788 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q30 (basic): A pinned banking app breaks with TLS inspection on. What does Cato recommend, and which operating systems are bypassed from TLS inspection automatically?

For applications with strict security controls like pinned banking apps that fail under TLS inspection, Cato recommends configuring a targeted domain or FQDN-based exclusion to permanently bypass that traffic, rather than disabling inspection broadly [tls-inspection-troubleshooting]. Additionally, Cato manages default bypass rules at the top of the rulebase that automatically bypass specific apps, operating systems, and clients known to cause issues [configuring-tls-inspection-policy-for-the-account].

**Action:** auto_resolve

**Citations:**
- `tls-inspection-troubleshooting` (https://knowledge.catonetworks.com/tls-inspection-troubleshooting): Troubleshooting Failing Application; Unsupported Protocols and Legacy Systems
- `configuring-tls-inspection-policy-for-the-account` (https://knowledge.catonetworks.com/configuring-tls-inspection-policy-for-the-account): Default Bypass Rules

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `tls-inspection-troubleshooting#18` | Unsupported Protocols and Legacy Systems | 2.52 | 0.0323 |
| `tls-inspection-troubleshooting#8` | Troubleshooting Failing Application | 2.06 | 0.0313 |
| `understanding-cato-autonomous-policies#7` | Related Articles | 1.67 | 0.0284 |
| `using-the-tls-inspection-configuration-wizard#1` | Overview | 0.33 | 0.0310 |
| `configuring-tls-inspection-policy-for-the-account#15` | Default Bypass Rules | 0.31 | 0.0278 |

**Latency:** 2.7 s · **tokens:** 4156 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q31 (basic): Users see certificate warnings when opening blocked HTTPS sites even though TLS inspection is disabled. Why, and what fixes it?

Cato acts as a man-in-the-middle to serve block pages for HTTPS websites even when TLS inspection is disabled, which triggers certificate warnings if the Cato Certificate is not installed [certificate-warnings-with-blocked-https-websites][best-practices-for-tls-inspection]. Next step: Install the Cato Certificate on users' computers and browsers [certificate-warnings-with-blocked-https-websites].

**Action:** auto_resolve

**Citations:**
- `certificate-warnings-with-blocked-https-websites` (https://knowledge.catonetworks.com/certificate-warnings-with-blocked-https-websites): Certificate Warnings with Blocked HTTPS Websites
- `best-practices-for-tls-inspection` (https://knowledge.catonetworks.com/best-practices-for-tls-inspection): Decrypting Traffic with Cato Certificate

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `certificate-warnings-with-blocked-https-websites#0` | Certificate Warnings with Blocked HTTPS Websites | 6.92 | 0.0317 |
| `accessing-an-untrusted-website-is-blocked-even-though-tls-inspection-is-disabled#1` | Troubleshooting | 5.47 | 0.0333 |
| `certificate-management#2` | [Certificate Warnings with Blocked HTTPS Websites](https://knowledge.catonetworks.com/docs/certificate-warnings-with-blocked-https-websites.md) | 5.01 | 0.0318 |
| `tls-inspection-troubleshooting#10` | Troubleshooting Hostname Mismatch | 4.43 | 0.0152 |
| `best-practices-for-tls-inspection#2` | Decrypting Traffic with Cato Certificate | 3.91 | 0.0141 |

**Latency:** 3.0 s · **tokens:** 3818 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q32 (intermediate): How do IPS allowlist rules differ from firewall rules in matching, and how can a rule be created directly from a block event?

All matching IPS allowlist rules are applied to traffic, whereas the ordered firewall rulebase applies only the first matching rule [allowlisting-ips-signatures]. To create an IPS allowlist rule directly from a block event, go to Home > Events, select the IPS preset, expand the blocked event, and click the signature ID link to open the New Allow List panel, review the settings, and click Save [allowlisting-ips-signatures].

**Action:** auto_resolve

**Citations:**
- `allowlisting-ips-signatures` (https://knowledge.catonetworks.com/allowlisting-ips-signatures): Allowlisting IPS Signatures; Working with the IPS Allowlist Rulebase; Creating an IPS Allowlist Rule from a Block Event; Managing IPS Allowlist Rules; Manually Creating an IPS Allowlist Rule

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `allowlisting-ips-signatures#4` | Working with the IPS Allowlist Rulebase | 4.79 | 0.0331 |
| `recommendations-for-internet-and-wan-firewall-policies#1` | Planning the Firewall Security Policy | 2.24 | 0.0315 |
| `allowlisting-ips-signatures#7` | Manually Creating an IPS Allowlist Rule | 2.18 | 0.0318 |
| `allowlisting-ips-signatures#0` | Allowlisting IPS Signatures | 1.59 | 0.0325 |
| `traffic-intermittently-fails-to-match-firewall-rules#7` | 5. FQDN in the Rule | 1.35 | 0.0149 |

**Latency:** 2.7 s · **tokens:** 4311 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q33 (basic): How many egress public IPs are included in an account's default license, and what does Cato recommend for VoIP egress rules?

The default license for each account includes 3 unique public IP addresses that can be used by any PoP [how-to-configure-a-network-rule-to-egress-traffic]. For sensitive applications like VoIP, Cato recommends configuring only one egress IP address and enabling the Preferred IP for SIP Traffic advanced setting to ensure the connection state is maintained [how-to-configure-a-network-rule-to-egress-traffic].

**Action:** auto_resolve

**Citations:**
- `how-to-configure-a-network-rule-to-egress-traffic` (https://knowledge.catonetworks.com/how-to-configure-a-network-rule-to-egress-traffic): Allocating IPs for your Account; Egressing Traffic for Static Hosts (Optional); Configuring a Network Rule to Egress Traffic to a Static IP; Best Practices for Egressing Traffic; Using Egress IPs for VoIP Traffic

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `how-to-configure-a-network-rule-to-egress-traffic#2` | Allocating IPs for your Account | 2.29 | 0.0325 |
| `how-to-configure-a-network-rule-to-egress-traffic#8` | Using Egress IPs for VoIP Traffic | 0.24 | 0.0161 |
| `voip-troubleshooting#7` | Cannot Make Outgoing Calls | 0.20 | 0.0164 |
| `network-rule-evaluation-troubleshooting#20` | Egress PoP Selection Change | -0.39 | 0.0313 |
| `how-to-configure-a-network-rule-to-egress-traffic#6` | Best Practices for Egressing Traffic | -0.77 | 0.0154 |

**Latency:** 2.6 s · **tokens:** 4050 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q34 (basic): How long is a Cato MFA token valid, and when does Cato ask for the code again on a trusted device?

Cato supports token validity periods of up to 30 days for trusted devices [how-cato-mfa-and-expiration-mechanism-works]. Cato will ask for the authentication code again when that configured token validity duration expires, upon geo-changes to a different country, or immediately on the next login attempt if the device is not trusted [how-cato-mfa-and-expiration-mechanism-works, configuring-the-authentication-policy-for-cato-clients].

**Action:** auto_resolve

**Citations:**
- `how-cato-mfa-and-expiration-mechanism-works` (https://knowledge.catonetworks.com/how-cato-mfa-and-expiration-mechanism-works): How Cato MFA and Expiration Mechanism Works
- `configuring-the-authentication-policy-for-cato-clients` (https://knowledge.catonetworks.com/configuring-the-authentication-policy-for-cato-clients): Configuring the Authentication Policy for All Users

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `managing-sdp-clients-with-the-cato-user-portal#5` | Working with Trusted Devices | 5.22 | 0.0328 |
| `how-cato-mfa-and-expiration-mechanism-works#0` | How Cato MFA and Expiration Mechanism Works | 4.30 | 0.0331 |
| `configuring-the-authentication-policy-for-cato-clients#4` | Configuring the Authentication Policy for All Users | 4.23 | 0.0315 |
| `understanding-expiring-session-for-users#0` | Understanding Expiring Session for Users | 3.62 | 0.0272 |
| `configuring-safenet-trusted-access-sso#5` | Step 3: Configure the Token Validity | 2.98 | 0.0308 |

**Latency:** 2.9 s · **tokens:** 4579 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q35 (intermediate): Scheduled SCIM provisioning failed overnight. What are the playbook's three troubleshooting moves?

To troubleshoot a scheduled SCIM provisioning failure, verify the failure using the Stories Workbench by filtering for the SCIM indication or check the Event Dashboard for SCIM Provisioning events with a Failed action [xops-network-playbook-scim-provisioning-failed]. Next, perform an on-demand provisioning test from your IdP platform to check if it is an isolated incident or persists [xops-network-playbook-scim-provisioning-failed]. Finally, review any recent configuration changes or check status.catonetworks.com for maintenance activities if the sync continues to fail [xops-network-playbook-scim-provisioning-failed].

**Action:** auto_resolve

**Citations:**
- `xops-network-playbook-scim-provisioning-failed` (https://knowledge.catonetworks.com/xops-network-playbook-scim-provisioning-failed): XOps Network Playbook - SCIM Provisioning Failed; Step 1 - Verifying the SCIM Sync Failed; Using the Event; Step 2 - Troubleshooting SCIM Sync Failure; Perform On-Demand Provisioning; Incident Timeline

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `xops-network-playbook-scim-provisioning-failed#0` | XOps Network Playbook - SCIM Provisioning Failed | 6.19 | 0.0325 |
| `xops-network-playbook-scim-provisioning-failed#8` | Incident Timeline | 5.48 | 0.0302 |
| `xops-network-playbook-scim-provisioning-failed#3` | Step 2 - Troubleshooting SCIM Sync Failure | 5.34 | 0.0320 |
| `xops-network-playbooks-1#3` | [XOps Network Playbook - SCIM Provisioning Failed](https://knowledge.catonetworks.com/docs/xops-network-playbook-scim-provisioning-failed.md) | 4.32 | 0.0331 |
| `scim-provisioning-troubleshooting#1` | Troubleshooting | 4.08 | 0.0294 |

**Latency:** 2.8 s · **tokens:** 3860 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…
