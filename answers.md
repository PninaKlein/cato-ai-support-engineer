# answers.md: the 35 KB questions answered by the agent

Generated 2026-12-05 14:12 UTC by `python -m eval.answers`, through `run_turn()`, the same code path as the chat. Each question is a new one-turn conversation.

**Asked as `maya.chen@meridian-air.com` (ACC-1011, Meridian Airlines), a healthy account, so answers are KB-only:** its sites have no telemetry anomalies, and it has two sites, so no site is assumed for a product question.

- KB snapshot: crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…
- Models: gemini-3.5-flash-lite, fallback openai/gpt-oss-120b
- 35 questions; actions: auto_resolve 33, needs_info 2
- Latency per question: median 3.7 s; tokens: median 3687, total 130736 (free tier, $0)
- Answers that mention a site or ticket: none

## Q01 (basic): What is the effective MTU over the Socket-to-PoP DTLS tunnel, and what does the Socket do with an oversized WAN packet that has the DF bit set?

The effective MTU over the Socket-to-PoP DTLS tunnel is 1383 bytes, as DTLS overhead reduces it from the typical 1500-byte Ethernet interface limit [socket-mtu-and-dtls-tunnels]. When an oversized WAN packet has the DF (Do Not Fragment) bit set, the Socket handles it by sending an ICMP Fragmentation Needed message back to the sender, which includes the acceptable MTU size of 1383 bytes to prompt the client to fragment the packet accordingly [socket-mtu-and-dtls-tunnels].

**Action:** auto_resolve

**Citations:**
- `socket-mtu-and-dtls-tunnels` (https://knowledge.catonetworks.com/socket-mtu-and-dtls-tunnels): Overview; DF Set; DF Not Set; Socket LAN Ports and Jumbo Frames; MTU Behavior with Multiple Active WAN Links; Off-Cloud Traffic

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `socket-mtu-and-dtls-tunnels#1` | DF Set | 5.58 | 0.0333 |
| `socket-mtu-and-dtls-tunnels#2` | DF Not Set | 5.23 | 0.0328 |
| `socket-mtu-and-dtls-tunnels#0` | Overview | 4.11 | 0.0320 |
| `socket-mtu-and-dtls-tunnels#4` | MTU Behavior with Multiple Active WAN Links | 3.21 | 0.0315 |
| `socket-mtu-and-dtls-tunnels#5` | Off-Cloud Traffic | 2.05 | 0.0310 |

**Latency:** 5.6 s · **tokens:** 3266 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q02 (basic): Do Cato Sockets support jumbo frames on LAN ports? What happens to a 9000-byte frame received on a LAN port?

Cato does not support jumbo frames on Socket LAN ports. When the Socket receives a packet larger than 1500 bytes on a LAN port, it checks the Do Not Fragment (DF) bit. If the DF bit is not set, the Socket accepts the packet and fragments it to comply with the 1500-byte limit. If the DF bit is set, the Socket drops the packet and sends an ICMP Fragmentation Needed message back to the sender.

**Action:** auto_resolve

**Citations:**
- `socket-mtu-and-dtls-tunnels` (https://knowledge.catonetworks.com/socket-mtu-and-dtls-tunnels): Overview; DF Set; DF Not Set; Socket LAN Ports and Jumbo Frames; MTU Behavior with Multiple Active WAN Links; Off-Cloud Traffic

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `socket-mtu-and-dtls-tunnels#3` | Socket LAN Ports and Jumbo Frames | 5.49 | 0.0333 |
| `cato-socket-software-end-of-support-policy#1` | Cato Socket | 2.11 | 0.0156 |
| `faq-x1700-socket-hardware-update-x1700b#0` | FAQ - X1700 Socket Hardware Update (X1700B) | -0.26 | 0.0147 |
| `exchanging-socket-ports#3` | Socket Ports Destinations for the X1600 Socket | -0.59 | 0.0143 |
| `partner-advanced-replacement-program#2` | What happens next? | -0.96 | 0.0164 |

**Latency:** 3.2 s · **tokens:** 4416 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q03 (intermediate): A Socket site has two active WAN links with discovered MTUs of 1450 and 1383 bytes. Which MTU is used downstream, and do passive links affect it?

For Socket sites deployed with multiple active WAN links, the downstream MTU (PoP to Socket) is determined by checking the maximum packet size that can pass through without fragmentation per WAN link, and the lowest MTU discovered is applied across all downstream tunnels (socket-mtu-and-dtls-tunnels). Therefore, with discovered MTUs of 1450 bytes and 1383 bytes, the downstream MTU used will be 1383 bytes (socket-mtu-and-dtls-tunnels). Passive WAN links do not influence the MTU used for active tunnels (socket-mtu-and-dtls-tunnels).

**Action:** auto_resolve

**Citations:**
- `socket-mtu-and-dtls-tunnels` (https://knowledge.catonetworks.com/socket-mtu-and-dtls-tunnels): Overview; DF Set; DF Not Set; Socket LAN Ports and Jumbo Frames; MTU Behavior with Multiple Active WAN Links; Off-Cloud Traffic

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `socket-mtu-and-dtls-tunnels#4` | MTU Behavior with Multiple Active WAN Links | 4.45 | 0.0333 |
| `configuring-the-connection-sla-settings-for-active-active-socket-sites#0` | Configuring the Connection SLA Settings for Active/Active Socket Sites | 1.73 | 0.0278 |
| `performance-issues-for-socket-sites-troubleshooting#9` | Performance Consideration: Active/Active WAN Throughput | 1.29 | 0.0159 |
| `what-are-cato-sockets#9` | High Availability | 0.86 | 0.0278 |
| `routing-traffic-to-an-off-cloud-link#9` | Off-Cloud Traffic and Active/Passive Deployments | 0.50 | 0.0143 |

**Latency:** 4.2 s · **tokens:** 4487 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q04 (basic): What are the default BGP Hold Time and keep-alive interval for a Cato site, and what happens if the two neighbors are configured with different Hold Times?

For a Cato site, the default BGP Hold Time is 60 seconds and the default keep-alive interval is 20 seconds. If neighbors have different Hold Time values, the smallest value is used for the pair, and both neighbors always use the same Hold Time value (configuring-bgp-neighbors-for-an-ipsec-connection).

**Action:** auto_resolve

**Citations:**
- `configuring-bgp-neighbors-for-an-ipsec-connection` (https://knowledge.catonetworks.com/configuring-bgp-neighbors-for-an-ipsec-connection): Advanced BGP Settings; BGP with Multiple Active IPsec IKEv2 Tunnels; Defining a BGP Neighbor

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `configuring-bgp-neighbors-for-an-ipsec-connection#1` | Advanced BGP Settings | 5.00 | 0.0323 |
| `configuring-bgp-neighbors-for-a-cato-socket#1` | Advanced BGP Settings | 4.89 | 0.0328 |
| `configuring-bgp-neighbors-for-an-ipsec-connection#2` | Advanced BGP Settings | 4.38 | 0.0323 |
| `configuring-bgp-neighbors-for-a-cato-socket#2` | Advanced BGP Settings | 4.14 | 0.0328 |
| `configuring-bgp-neighbors-for-a-cato-socket#6` | Defining a BGP Neighbor | 2.40 | 0.0312 |

**Latency:** 3.1 s · **tokens:** 3464 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q05 (basic): How many BGP routes can a Socket accept from a neighbor before the session is affected, and what are the two recommended ways to reduce the advertised routes?

To reduce advertised routes and overcome limitations on the number of route prefixes received by cloud providers or neighbors, you can use BGP summary routes (which aggregate multiple unique routes into a single prefix between /8 and /30, up to 256 summary routes per BGP peer) or configure BGP filtering options such as dropping dynamic IP addresses when necessary. Root cause: Configuring BGP summary routes minimizes the total amount of advertised route prefixes to stay within neighbor or cloud provider limits.

**Action:** auto_resolve

**Citations:**
- `working-with-bgp-summary-routes` (https://knowledge.catonetworks.com/working-with-bgp-summary-routes): Prerequisites for Using BGP Summary Routes; BGP Summary Routes Use Cases; Configuring BGP Summary Routes
- `configuring-bgp-neighbors-for-a-cato-socket` (https://knowledge.catonetworks.com/configuring-bgp-neighbors-for-a-cato-socket): Defining a BGP Neighbor

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `working-with-bgp-summary-routes#1` | Prerequisites for Using BGP Summary Routes | 2.68 | 0.0293 |
| `working-with-bgp-summary-routes#2` | BGP Summary Routes Use Cases | 2.58 | 0.0278 |
| `configuring-bgp-neighbors-for-a-cato-socket#5` | Defining a BGP Neighbor | 0.90 | 0.0304 |
| `configuring-bgp-neighbors-for-an-ipsec-connection#6` | Defining a BGP Neighbor | 0.63 | 0.0328 |
| `cloud-interconnect-for-gcp-public-cloud#10` | Defining the BGP Settings for the Site | 0.12 | 0.0152 |

**Latency:** 3.8 s · **tokens:** 3976 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q06 (intermediate): Which prerequisites and limits apply to BGP summary routes on Socket sites?

For Socket sites, BGP summary routes are supported on Sockets v19.x and higher, and the CIDR range for a BGP summary route must be between /8 and /30. Additionally, you can configure up to 256 summary routes per BGP peer and up to 5 communities per summary route.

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

**Latency:** 3.7 s · **tokens:** 3800 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q07 (intermediate): What are the default BFD timers Cato recommends for an IPsec site versus a Cloud Interconnect site, and what must you do after changing BFD timers?

For IPsec sites, Cato's recommended default BFD values are 1000 ms transmit, 1000 ms receive, and a multiplier of 5 (configuring-bfd-for-bgp-neighbors). For Cloud Interconnect sites, the default BFD values are 500 ms transmit, 500 ms receive, and a multiplier of 3 (configuring-bfd-for-bgp-neighbors). After you modify the BFD timers, make sure to disable and then enable the BFD session for the timers to be implemented; otherwise, your changes are ignored (configuring-bfd-for-bgp-neighbors).

**Action:** auto_resolve

**Citations:**
- `configuring-bfd-for-bgp-neighbors` (https://knowledge.catonetworks.com/configuring-bfd-for-bgp-neighbors): Configuring BFD for BGP Neighbors; Use Case; Known Limitations; Understanding BFD for BGP Enabled Sites; Using BFD for Cloud Interconnect Sites; Using BFD for IPsec Sites

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `configuring-bfd-for-bgp-neighbors#0` | Configuring BFD for BGP Neighbors | 1.69 | 0.0167 |
| `configuring-bfd-for-bgp-neighbors#3` | Understanding BFD for BGP Enabled Sites | 1.14 | 0.0152 |
| `configuring-bfd-for-bgp-neighbors#1` | Use Case | 1.01 | 0.0288 |
| `recommendations-for-ipsec-connections#8` | Default IPsec Connectivity Settings for Cloud Providers | 0.10 | 0.0278 |
| `cato-socket-vs-ipsec-sites-and-tunnels#0` | Cato Socket vs IPsec Sites and Tunnels | 0.00 | 0.0304 |

**Latency:** 3.5 s · **tokens:** 3467 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q08 (intermediate): On which site types does Cato support active BFD for BGP neighbors, and which UDP port does multi-hop BFD use?

Cato supports active BFD for BGP neighbors on **IPsec** and **Cloud Interconnect** site types. For multi‑hop BFD sessions, Cato uses **UDP port 4784**.

**Action:** auto_resolve

**Citations:**
- `configuring-bfd-for-bgp-neighbors` (https://knowledge.catonetworks.com/configuring-bfd-for-bgp-neighbors): Configuring BFD for BGP Neighbors; Use Case; Known Limitations; Understanding BFD for BGP Enabled Sites; Using BFD for Cloud Interconnect Sites; Using BFD for IPsec Sites

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `configuring-bfd-for-bgp-neighbors#0` | Configuring BFD for BGP Neighbors | 0.46 | 0.0333 |
| `configuring-bfd-for-bgp-neighbors#3` | Understanding BFD for BGP Enabled Sites | -1.20 | 0.0303 |
| `configuring-bfd-for-bgp-neighbors#5` | Using BFD for IPsec Sites | -1.56 | 0.0154 |
| `product-update-jan-22nd-2024#2` | New Features & Enhancements | -1.73 | 0.0308 |
| `recovery-mechanisms-for-cato-site-types#13` | BGP-Based Routing Resiliency | -2.71 | 0.0290 |

**Latency:** 3.2 s · **tokens:** 3687 · **models:** triage: gemini-3.5-flash-lite, resolution: openai/gpt-oss-120b (fallback: rate limit (429)) · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q09 (intermediate): A BGP session shows Disconnected. Which CMA views does the playbook use to find the disconnect reason and to verify the route table?

The BGP‑Disconnected playbook looks at a few CMA (Cato Management Application) views to surface the cause and confirm the routing table:

1. **Stories Workbench – Network XDR preset** – this view surfaces the “BGP session disconnected” story, which includes the incident timeline and the current socket status.
2. **Routing events view** – using the **BGP peers disconnected** filter (Routing → BGP Session → Disconnected) you can see the exact event that triggered the alert.
3. **BGP email notifications** – if enabled, the playbook also checks for the automated BGP‑peer email alerts.
4. **Monitoring → Routing Table** – this view lets you verify that the expected dynamic routes are present (or missing) for the site.
5. **Site → Site Configuration → BGP – Show BGP Status** – the real‑time BGP status page shows the session state and the prefixes being learned.

Together, these CMA views provide the reason for the disconnect and let you confirm whether the routing table reflects the expected BGP routes.

**Action:** auto_resolve

**Citations:**
- `xops-network-playbook-bgp-session-disconnected` (https://knowledge.catonetworks.com/xops-network-playbook-bgp-session-disconnected): XOps Network Playbook - BGP Session Disconnected; Showing BGP routes; Verifying the BGP Disconnected Status for Cloud Interconnect Sites; Testing the BGP Status

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `access-to-internal-resources-troubleshooting#15` | Resolving Routing issues | 2.04 | 0.0167 |
| `xops-network-playbook-bgp-session-disconnected#2` | Showing BGP routes | 1.60 | 0.0318 |
| `xops-network-playbook-bgp-session-disconnected#0` | XOps Network Playbook - BGP Session Disconnected | 1.33 | 0.0310 |
| `xops-network-playbook-bgp-session-disconnected#12` | Testing the BGP Status | 0.70 | 0.0311 |
| `xops-network-playbook-bgp-session-disconnected#3` | Verifying the BGP Disconnected Status for Cloud Interconnect Sites | 0.10 | 0.0304 |

**Latency:** 4.7 s · **tokens:** 4054 · **models:** triage: gemini-3.5-flash-lite, resolution: openai/gpt-oss-120b (fallback: rate limit (429)) · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q10 (basic): An IPsec IKEv2 site logs NO_PROPOSAL_CHOSEN. What does it mean and how do you find exactly which parameters are being proposed?

The NO_PROPOSAL_CHOSEN error indicates that one of the algorithms or DH groups configured in the Cato Management Application does not match the configuration of the remote peer. To confirm exactly which parameters are being proposed, you can download the packet capture (PCAP) file from the site's IPsec tab and inspect the IKE_AUTH message that contains the CHILD_SA proposal. Within the Security Association payload, review the Transform Payload to see the Encryption, Integrity, PFS (DH group), and other attributes offered by the peer proposing the CHILD_SA. Root cause: The NO_PROPOSAL_CHOSEN error occurs because there is a mismatch between the algorithms or DH groups configured in CMA and the settings on the remote peer.

**Action:** auto_resolve

**Citations:**
- `ipsec-site-connectivity-troubleshooting` (https://knowledge.catonetworks.com/ipsec-site-connectivity-troubleshooting): Troubleshooting Disconnected or Unstable IPSec Site in CMA
- `xops-network-playbook-ipsec-phase2-failure` (https://knowledge.catonetworks.com/xops-network-playbook-ipsec-phase2-failure): XOps Network Playbook - IPsec Phase2 Failure; Symptoms; Using the Story Drill-down; Review Tunnel Timeline; Step 2 - Resolving Discovered Issues; TS UNACCEPTABLE; Raising Cases to Cato Support

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `xops-network-playbook-ipsec-phase2-failure#4` | Step 2 - Resolving Discovered Issues | 3.69 | 0.0328 |
| `ipsec-site-connectivity-troubleshooting#6` | Troubleshooting Disconnected or Unstable IPSec Site in CMA | 3.36 | 0.0318 |
| `xops-network-playbook-ipsec-phase2-failure#3` | Review Tunnel Timeline | 2.14 | 0.0314 |
| `troubleshooting-ipsec-connectivity#8` | Timeline Log Failure Connectivity Messages | 0.99 | 0.0311 |
| `configuring-ipsec-ikev2-sites#17` | Default IKEv2 Parameters for the Site | -2.62 | 0.0290 |

**Latency:** 3.6 s · **tokens:** 4733 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q11 (advanced): Why does a Cisco ASA return TS_UNACCEPTABLE to a Cato IPsec proposal, and how can it be fixed?

When creating a child SA, Cato sends multiple traffic selectors in the same TS payload in accordance with RFC 7295, but third-party solutions such as Cisco ASAs only support a single TS in each child SA and will send a TS_UNACCEPTABLE message in response xops-network-playbook-ipsec-phase2-failure. To fix this, you can configure your account or a specific IPsec IKEv2 site to send each TS in a separate packet by enabling this configuration under Site Configuration > Advanced Configuration xops-network-playbook-ipsec-phase2-failure.

**Action:** auto_resolve

**Citations:**
- `xops-network-playbook-ipsec-phase2-failure` (https://knowledge.catonetworks.com/xops-network-playbook-ipsec-phase2-failure): XOps Network Playbook - IPsec Phase2 Failure; Symptoms; Using the Story Drill-down; Review Tunnel Timeline; Step 2 - Resolving Discovered Issues; TS UNACCEPTABLE; Raising Cases to Cato Support

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `xops-network-playbook-ipsec-phase2-failure#6` | TS UNACCEPTABLE | 4.10 | 0.0333 |
| `configuring-ipsec-ikev2-sites#18` | Sending a Single Traffic Selector for IKEv2 Sites | 3.49 | 0.0320 |
| `ipsec-tunnel-fails-to-establish-with-ts-unacceptable-meraki-vpn-health-check#0` | Issue | 3.46 | 0.0303 |
| `xops-network-playbook-ipsec-phase2-failure#5` | TS UNACCEPTABLE | 2.72 | 0.0301 |
| `working-with-advanced-configuration-for-the-account#8` | IKEv2 Sites Sending a Single TS per Payload | 2.57 | 0.0296 |

**Latency:** 5.5 s · **tokens:** 3984 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q12 (basic): Which IPsec encryption algorithms does Cato recommend for sites with 100 Mbps or more, and why?

For IPsec sites with bandwidth of 100Mbps or more, Cato recommends using only the AES 128 GCM-16 or AES 256 GCM-16 algorithms (cato-cloud-thresholds-and-limits). These guidelines reflect that GCM encryption is more efficient and scalable than CBC, enabling better performance and reliability for high-throughput encrypted traffic in the Cato Cloud (cato-cloud-thresholds-and-limits).

**Action:** auto_resolve

**Citations:**
- `cato-cloud-thresholds-and-limits` (https://knowledge.catonetworks.com/cato-cloud-thresholds-and-limits): Supported Encryption Algorithms Based on IPsec Site Bandwidth; Supported Throughput for Cato Sites; Throughput for the Socket Sites; Throughput for vSocket Sites; Throughput for IPsec and Cloud Interconnect Sites; Supported Throughput for Cato Clients

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `cato-cloud-thresholds-and-limits#4` | Supported Encryption Algorithms Based on IPsec Site Bandwidth | 4.90 | 0.0325 |
| `recommendations-for-ipsec-connections#4` | Selecting Specific Encryption Algorithms | 4.55 | 0.0331 |
| `configuring-ipsec-ikev2-sites#8` | Prerequisites | 3.58 | 0.0323 |
| `configuring-ipsec-ikev1-sites#3` | Configuring an IPsec IKEv1 Site | 3.51 | 0.0313 |
| `cato-socket-vs-ipsec-sites-and-tunnels#0` | Cato Socket vs IPsec Sites and Tunnels | 2.79 | 0.0149 |

**Latency:** 4.1 s · **tokens:** 4652 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q13 (basic): Why does Cato recommend selecting 'Initiate connection by Cato' for IKEv2 sites?

Cato recommends selecting 'Initiate connection by Cato' for IKEv2 sites because edge devices often have long delays between reconnect attempts, causing the VPN negotiation process to take a long time when initiated by the edge device, whereas Cato initiating the connection makes the negotiation much faster and minimizes downtime (recommendations-for-ipsec-connections, configuring-sites-with-ipsec-connections).

**Action:** auto_resolve

**Citations:**
- `recommendations-for-ipsec-connections` (https://knowledge.catonetworks.com/recommendations-for-ipsec-connections): Using IKEv1 or IKEv2; Use Cato as a Connection Initiator; Default IPsec Connectivity Settings for Cloud Providers; Select the Exact Configuration Settings
- `configuring-sites-with-ipsec-connections` (https://knowledge.catonetworks.com/configuring-sites-with-ipsec-connections): Configuring IKEv2 Settings

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `recommendations-for-ipsec-connections#7` | Use Cato as a Connection Initiator | 5.45 | 0.0333 |
| `cato-ipsec-guide-ikev1-vs-ikev2#3` | Switching from IKEv1 to IKEv2 in the Cato Management Application | 4.47 | 0.0315 |
| `selecting-the-connection-type-for-a-site#1` | Which IPsec Connection Type Do I Use? | 2.83 | 0.0323 |
| `configuring-sites-with-ipsec-connections#6` | Configuring IKEv2 Settings | 2.71 | 0.0306 |
| `recommendations-for-ipsec-connections#6` | Using IKEv1 or IKEv2 | 2.31 | 0.0285 |

**Latency:** 10.9 s · **tokens:** 3677 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q14 (intermediate): What is the maximum length of the IPsec pre-shared key, and what is lost when a site's Connection Type is changed from IKEv1 to IKEv2?

You can set the IPsec shared secret (PSK) up to 64 characters (POL-CRED, configuring-ipsec-ikev1-sites).

**Action:** auto_resolve

**Citations:**
- `POL-CRED` (data/policies/POL-CRED.md): POL-CRED: Credential hygiene in support conversations (internal policy)
- `configuring-ipsec-ikev1-sites` (https://knowledge.catonetworks.com/configuring-ipsec-ikev1-sites): Configuring an IPsec IKEv1 Site

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `POL-CRED#0` | POL-CRED: Credential hygiene in support conversations (internal policy) | -1.64 | 0.0164 |
| `configuring-ipsec-ikev1-sites#5` | Configuring an IPsec IKEv1 Site | -1.83 | 0.0154 |
| `configuring-ipsec-ikev1-sites#3` | Configuring an IPsec IKEv1 Site | -2.11 | 0.0328 |
| `sample-procedure-adding-a-site-with-ipsec-ikev1#1` | Example of Creating a New IPsec IKEv1Site | -2.71 | 0.0152 |
| `configuring-ipsec-ikev1-sites#4` | Configuring an IPsec IKEv1 Site | -3.00 | 0.0296 |

**Latency:** 3.7 s · **tokens:** 3870 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q15 (advanced): A tunnel to Azure comes up but fails at rekey. What Azure behaviour around PFS/DH groups explains this?

Azure handles PFS differently depending on whether it is the initiator or responder for a Child SA (ESP SA). When Azure is the initiator, it does not send a DH group by default, which can cause a failure if a DH group is configured under the Auth Message Parameter section in the Cato Management Application during a CREATE_CHILD_SA exchange recommendations-for-ipsec-connections. Root cause: Mismatched DH group settings between Azure and Cato during the rekey process lead to the tunnel failing to establish the ESP SA.

**Action:** auto_resolve

**Citations:**
- `recommendations-for-ipsec-connections` (https://knowledge.catonetworks.com/recommendations-for-ipsec-connections): Selecting a Suitable Diffie-Helman Group; Configuring Child Security Association (SA); Selecting Specific Encryption Algorithms; Configuring Primary and Secondary Connections; Using IKEv1 or IKEv2; Default IPsec Connectivity Settings for Cloud Providers

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `recommendations-for-ipsec-connections#2` | Selecting a Suitable Diffie-Helman Group | 2.45 | 0.0328 |
| `recommendations-for-ipsec-connections#8` | Default IPsec Connectivity Settings for Cloud Providers | 2.04 | 0.0331 |
| `ipsec-site-connectivity-troubleshooting#6` | Troubleshooting Disconnected or Unstable IPSec Site in CMA | -1.05 | 0.0156 |
| `recommendations-for-ipsec-connections#3` | Configuring Child Security Association (SA) | -1.56 | 0.0164 |
| `xops-network-playbook-ipsec-phase2-failure#4` | Step 2 - Resolving Discovered Issues | -1.71 | 0.0159 |

**Latency:** 4.0 s · **tokens:** 4280 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q16 (basic): What are the requirements for enabling IP Overlapping between sites, and what is the default Cato system range?

Hello. Regarding your question about IP overlapping, make sure that your account meets the following requirements before enabling IP Overlapping: the account must NOT use Static Range Translation, one range must be smaller and fully contained within the other range, all Sockets in the account must be version 6.1 and higher, each site must have a unique IP address for the Native Range without duplication between different sites, and the IP range for remote access users or the default Cato system range cannot be contained within an overlapping range [configuring-your-account-to-support-ip-overlapping]. The default Cato system range is 10.254.254.0/24 [configuring-your-account-to-support-ip-overlapping].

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

**Latency:** 4.7 s · **tokens:** 2907 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q17 (basic): Which alternate UDP port can DTLS tunnels use, when is it recommended, and what are the version prerequisites?

Cato lets you configure UDP port 1337 as a preferred DTLS port for Socket and Client traffic to improve connectivity in locations with restrictive network controls or traffic filtering, such as China, where DTLS tunnels using UDP port 443 can experience packet loss [using-an-alternate-udp-port-for-socket-and-client-dtls-traffic]. As a best practice, Cato recommends configuring this alternate UDP port for accounts with Socket sites and Client users located in China [using-an-alternate-udp-port-for-socket-and-client-dtls-traffic]. The version prerequisites are Socket v26 and higher for Socket sites, and Windows Client v6.4 and higher for Client traffic (noting that for Client traffic, this feature is supported only for Windows) [using-an-alternate-udp-port-for-socket-and-client-dtls-traffic]. You can enable this account-level setting from the System Settings page under Resources > System Settings [using-an-alternate-udp-port-for-socket-and-client-dtls-traffic].

**Action:** auto_resolve

**Citations:**
- `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic` (https://knowledge.catonetworks.com/using-an-alternate-udp-port-for-socket-and-client-dtls-traffic): Using an Alternate UDP Port for Socket and Client DTLS Traffic; Prerequisites; Configuring the Alternate DTLS UDP Port

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic#1` | Prerequisites | 3.43 | 0.0320 |
| `understanding-cato-networking-in-china#6` | UDP Port 1337 for China Socket and Client DTLS Traffic | 3.31 | 0.0318 |
| `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic#0` | Using an Alternate UDP Port for Socket and Client DTLS Traffic | 3.24 | 0.0320 |
| `using-an-alternate-udp-port-for-socket-and-client-dtls-traffic#2` | Configuring the Alternate DTLS UDP Port | 1.76 | 0.0323 |
| `account-network-settings#4` | [Using an Alternate UDP Port for Socket and Client DTLS Traffic](https://knowledge.catonetworks.com/docs/using-an-alternate-udp-port-for-socket-and-client-dtls-traffic.md) | 1.60 | 0.0325 |

**Latency:** 3.8 s · **tokens:** 2628 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q18 (basic): Why might throughput drop for a Socket placed behind a third-party firewall, and what is the recommended fix?

If you notice reduced throughput for a Cato Socket, one possible cause is a third-party firewall with UDP Flooding protection enabled by default, which can limit traffic sent over the Cato DTLS tunnels [performance-troubleshooting-socket-behind-a-third-party-firewall]. Root cause: UDP Flooding protection on a third-party firewall restricts traffic traversing Cato DTLS tunnels. To address this, Cato Networks recommends disabling the UDP Flooding protection in your firewall and running a speed test to compare the impact on your network throughput [performance-troubleshooting-socket-behind-a-third-party-firewall]. Please note that we checked events across all sites, so could you please confirm which specific site you are referring to so we can assist you further?

**Action:** needs_info

**Citations:**
- `performance-troubleshooting-socket-behind-a-third-party-firewall` (https://knowledge.catonetworks.com/performance-troubleshooting-socket-behind-a-third-party-firewall): Challenge

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `performance-troubleshooting-socket-behind-a-third-party-firewall#0` | Challenge | 3.41 | 0.0331 |
| `cato-sockets#9` | [Performance Troubleshooting: Socket Behind a Third-Party Firewall](https://knowledge.catonetworks.com/docs/performance-troubleshooting-socket-behind-a-third-party-firewall.md) | 2.80 | 0.0328 |
| `directory-services-and-user-awareness-errors-troubleshooting#13` | Troubleshooting Connectivity to the DC | 0.62 | 0.0159 |
| `configuring-the-rbi-service-for-browsing-sessions#9` | Step 3: Creating an Internet Firewall Rule for Remote Browsing | -2.39 | 0.0154 |
| `best-practices-to-measure-last-mile-performance#2` | Preparing for Performance Test | -2.64 | 0.0164 |

**Latency:** 3.8 s · **tokens:** 3201 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q19 (basic): How does the secondary Socket decide to take over in a Socket HA pair, and what does it do right after taking over?

When a failover occurs, the secondary Socket takes over as the Master Socket when it stops receiving HA keepalive messages from the primary Socket for three seconds, provided its LAN port is in the connected state (what-is-socket-ha). Alternatively, during a manual failover triggered from the CMA, the CMA instructs the primary Socket to stop sending VRRP packets, allowing the secondary Socket to detect the failure and take over (manually-activate-socket-ha-failover). Right after taking over, the newly designated master Socket sends a gratuitous ARP broadcast and begins responding to ARP broadcast requests for the site's LAN IP address (socket-high-availability-failover-fails-due-to-meraki-switch-garp-limitation). Additionally, after approximately 120 seconds, the CMA displays the status as Not Ready (In HA Failover) and both sockets will appear as Master (manually-activate-socket-ha-failover).

**Action:** auto_resolve

**Citations:**
- `manually-activate-socket-ha-failover` (https://knowledge.catonetworks.com/manually-activate-socket-ha-failover): Manually Activate Socket HA Failover; How Manual Failover Works; Prerequisites; Activating Manual HA Failover; Reverting to the Primary Socket
- `what-is-socket-ha` (https://knowledge.catonetworks.com/what-is-socket-ha): Socket HA with a Single LAN Port; Do Internet Connectivity Issues Cause Socket Failover?
- `socket-high-availability-failover-fails-due-to-meraki-switch-garp-limitation` (https://knowledge.catonetworks.com/socket-high-availability-failover-fails-due-to-meraki-switch-garp-limitation): Issue

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `manually-activate-socket-ha-failover#1` | How Manual Failover Works | 2.16 | 0.0164 |
| `what-is-socket-ha#16` | Do Internet Connectivity Issues Cause Socket Failover? | 1.49 | 0.0323 |
| `socket-high-availability-failover-fails-due-to-meraki-switch-garp-limitation#0` | Issue | 1.12 | 0.0268 |
| `manually-activate-socket-ha-failover#0` | Manually Activate Socket HA Failover | 0.69 | 0.0265 |
| `what-is-socket-ha#10` | Socket HA with a Single LAN Port | 0.19 | 0.0161 |

**Latency:** 3.1 s · **tokens:** 3434 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q20 (intermediate): What is an HA split-brain condition, how do you recognise it in CMA, and which Socket carries traffic while it lasts?

A split-brain condition occurs when both Sockets assume the Master role simultaneously, which can happen due to a LAN connectivity problem that prevents HA keepalive messages from reaching the secondary Socket [what-is-socket-ha]. Root cause: LAN connectivity issues or missing keepalive messages prevent the secondary Socket from receiving HA heartbeats, causing both Sockets to act as Master [what-is-socket-ha]. You can recognize this in the Cato Management Application (CMA) by checking the Socket page, where both the primary and secondary Sockets display a status of Master, the Keepalive condition shows as Failed, and the overall HA Status is displayed as NOT READY [what-is-socket-ha]. During a split-brain condition, specific processes ensure that only the secondary Socket handles site traffic [what-is-socket-ha]. For downstream traffic from the PoP to the site, the PoP detects that the secondary Socket is the Master and sets the preferred metric for its tunnels so traffic is routed exclusively to it [what-is-socket-ha]. For upstream traffic from the site to the PoP, the secondary Socket changes its HA state to Master and sends a GARP message to the LAN to update ARP and MAC tables, routing upstream traffic solely through the secondary Socket [what-is-socket-ha].

**Action:** auto_resolve

**Citations:**
- `what-is-socket-ha` (https://knowledge.catonetworks.com/what-is-socket-ha): Socket HA and Split-Brain Condition; HA Socket Connectivity to the Cato Cloud; LAN Connectivity and Socket HA

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `what-is-socket-ha#6` | Socket HA and Split-Brain Condition | 2.72 | 0.0333 |
| `aws-ha-vsocket-troubleshooting#8` | Troubleshooting HA Status Not Ready | 1.42 | 0.0310 |
| `configuring-high-availability-ha-for-gcp-vsocket-sites-using-terraform#11` | Known Limitations | 0.06 | 0.0159 |
| `manually-activate-socket-ha-failover#1` | How Manual Failover Works | -0.43 | 0.0313 |
| `azure-ha-vsocket-troubleshooting#12` | Troubleshooting HA Status Not Ready | -0.46 | 0.0299 |

**Latency:** 4.8 s · **tokens:** 4124 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q21 (basic): Can an X1600 and an X1600 LTE Socket form an HA pair? What about X1500 and X1500B?

Socket HA sites can use two Sockets with the same Socket type, but you cannot use different Socket types together (what-is-socket-ha). Therefore, an X1600 and an X1600 LTE Socket cannot form an HA pair (what-is-socket-ha). On the other hand, you can use any two Socket X1500 A/B/C models in the same HA site, meaning an X1500 and an X1500B can form an HA pair (what-is-socket-ha).

**Action:** auto_resolve

**Citations:**
- `what-is-socket-ha` (https://knowledge.catonetworks.com/what-is-socket-ha): Socket High Availability and Different Socket Models; Understanding Socket High Availability and Failover; Sample Socket HA Failover

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `what-is-socket-ha#1` | Socket High Availability and Different Socket Models | 1.70 | 0.0333 |
| `hardware#2` | Licensing | 1.36 | 0.0147 |
| `faq-x1700-socket-hardware-update-x1700b#0` | FAQ - X1700 Socket Hardware Update (X1700B) | 1.15 | 0.0296 |
| `product-lifecycle-notice-end-of-support-for-cato-socket-hardware#3` | Who Do I Talk to If I Have Questions? | -1.80 | 0.0156 |
| `configuring-and-monitoring-socket-wi-fi-networks#1` | HA Configurations for Socket Wi-Fi Networks | -1.81 | 0.0145 |

**Latency:** 3.4 s · **tokens:** 3985 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q22 (basic): What are the prerequisites for triggering a manual HA failover from CMA, and what status is expected about two minutes later?

Before triggering a manual HA failover, make sure that both Sockets are running Socket version 24 or higher, and that the HA state is Ready in the CMA [manually-activate-socket-ha-failover]. After approximately 120 seconds, the CMA displays the status as Not Ready (In HA Failover) and both Sockets will appear as Master, indicating that the Secondary has taken ownership [manually-activate-socket-ha-failover].

**Action:** auto_resolve

**Citations:**
- `manually-activate-socket-ha-failover` (https://knowledge.catonetworks.com/manually-activate-socket-ha-failover): Manually Activate Socket HA Failover; How Manual Failover Works; Prerequisites; Activating Manual HA Failover; Reverting to the Primary Socket

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `manually-activate-socket-ha-failover#2` | Prerequisites | 3.34 | 0.0328 |
| `manually-activate-socket-ha-failover#1` | How Manual Failover Works | 2.67 | 0.0333 |
| `manually-activate-socket-ha-failover#0` | Manually Activate Socket HA Failover | 1.26 | 0.0304 |
| `product-updates-november-10-2025#3` | New Features & Enhancements | 0.27 | 0.0310 |
| `what-is-socket-ha#19` | Defining Notifications for Socket High Availability Failover | -0.97 | 0.0141 |

**Latency:** 6.5 s · **tokens:** 3059 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q23 (intermediate): Which conditions generate an 'HA Not Ready' connectivity event, and when is 'HA Ready' generated afterwards?

An 'HA Not Ready' connectivity event is generated when there is a failover in an HA configuration where the original secondary Socket reports as primary and the original primary Socket is disconnected, or when both Sockets in an HA configuration report as the primary Socket for 30 seconds [monitoring-your-site-with-connectivity-events]. An 'HA Ready' event is generated when one Socket in an HA configuration reports as the primary Socket and the other reports as secondary for 30 seconds following an HA Not Ready event [monitoring-your-site-with-connectivity-events].

**Action:** auto_resolve

**Citations:**
- `monitoring-your-site-with-connectivity-events` (https://knowledge.catonetworks.com/monitoring-your-site-with-connectivity-events): Overview of Connectivity Event Types

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `xops-network-playbook-ha-status-is-not-ready#0` | Overview | 3.43 | 0.0164 |
| `aws-ha-vsocket-troubleshooting#8` | Troubleshooting HA Status Not Ready | 3.19 | 0.0265 |
| `monitoring-your-site-with-connectivity-events#4` | Overview of Connectivity Event Types | 1.99 | 0.0331 |
| `manually-activate-socket-ha-failover#2` | Prerequisites | 1.52 | 0.0276 |
| `socket-ha-status-troubleshooting#1` | Symptoms | 1.46 | 0.0149 |

**Latency:** 3.0 s · **tokens:** 3457 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q24 (basic): After how long is a 'Disconnected' connectivity event generated for an active link, and after how long is 'Connected' generated?

For an active link, a Connected event is generated after a tunnel is connected to the PoP for 30 seconds. A Disconnected event is generated if the tunnel to the PoP is disconnected for more than 2 and a half minutes.

**Action:** auto_resolve

**Citations:**
- `monitoring-your-site-with-connectivity-events` (https://knowledge.catonetworks.com/monitoring-your-site-with-connectivity-events): Overview of Connectivity Event Types; Enabling Connectivity Alerts; Example of a Connectivity Event

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `monitoring-your-site-with-connectivity-events#3` | Overview of Connectivity Event Types | 2.31 | 0.0318 |
| `working-with-link-health-rules#6` | Example Connectivity Health Rules and Behaviors | 2.29 | 0.0308 |
| `working-with-link-health-rules#5` | Example Connectivity Health Rules and Behaviors | 1.68 | 0.0164 |
| `working-with-link-health-rules#4` | Managing Health Rules | 1.34 | 0.0303 |
| `part-1-the-socket-interfaces-and-precedence#8` | When Does the Socket Activate the Passive Link? | 1.04 | 0.0267 |

**Latency:** 3.9 s · **tokens:** 4482 · **models:** triage: openai/gpt-oss-120b (fallback: rate limit (429)), resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q25 (intermediate): When all active links have unacceptable SLA, how does the Socket evaluate moving to another PoP, and how long does the evaluation take?

When the Socket detects that **all active links are delivering an unacceptable SLA** (e.g., packet‑loss above the configured threshold), it starts an **initial connectivity‑SLA evaluation period** for the current PoP. During this period the Socket measures the SLA every 10 seconds for a total of **40 – 50 seconds**. If, after this window, the links are still unacceptable, the Socket will **connect to a different PoP** and repeat the same 40‑50 second evaluation there. Should the new PoP provide acceptable SLA, traffic is shifted to it; otherwise the Socket may fall back to the original PoP after the attempts.

In short, the evaluation lasts up to 50 seconds, with checks at 10‑second intervals, and the Socket will move to another PoP if the SLA remains unacceptable after that period.

**Action:** auto_resolve

**Citations:**
- `understanding-acceptable-and-unacceptable-sla-for-sites` (https://knowledge.catonetworks.com/understanding-acceptable-and-unacceptable-sla-for-sites): Operating with Unacceptable SLA; Example of Remedy Actions for Unacceptable SLA; Example of Connecting to a Different PoP for Unacceptable Connectivity SLA; Reconnecting to the Original PoP

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `understanding-acceptable-and-unacceptable-sla-for-sites#8` | Example of Connecting to a Different PoP for Unacceptable Connectivity SLA | 6.90 | 0.0325 |
| `understanding-acceptable-and-unacceptable-sla-for-sites#9` | Example of Connecting to a Different PoP for Unacceptable Connectivity SLA | 5.50 | 0.0308 |
| `understanding-acceptable-and-unacceptable-sla-for-sites#6` | Operating with Unacceptable SLA | 5.38 | 0.0313 |
| `configuring-the-connection-sla-settings-for-active-passive-socket-sites#2` | Example of Unacceptable SLA | 5.25 | 0.0315 |
| `understanding-acceptable-and-unacceptable-sla-for-sites#7` | Example of Remedy Actions for Unacceptable SLA | 5.15 | 0.0325 |

**Latency:** 3.7 s · **tokens:** 4029 · **models:** triage: openai/gpt-oss-120b (fallback: rate limit (429)), resolution: openai/gpt-oss-120b (fallback: rate limit (429)) · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q26 (basic): What does Last Mile Monitoring probe by default, how many probes can a rule carry, and what is the default probe interval?

By default, the Last Mile Monitoring feature measures the quality for the ISP links to facebook.com, google.com, and amazon.com (last-mile-monitoring-probes-and-connectivity). A rule can carry up to 5 probes (last-mile-monitoring-probes-and-connectivity). The default probe interval is 60 seconds (last-mile-monitoring-probes-and-connectivity).

**Action:** auto_resolve

**Citations:**
- `last-mile-monitoring-probes-and-connectivity` (https://knowledge.catonetworks.com/last-mile-monitoring-probes-and-connectivity): Last Mile Monitoring Probes and Connectivity; Probes; Enabling the Last Mile Monitoring Probes Policy; Configuring the Last Mile Monitoring Probe Policy; Configure a Last Mile Monitoring Policy Rule

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `last-mile-monitoring-probes-and-connectivity#4` | Configure a Last Mile Monitoring Policy Rule | 2.90 | 0.0320 |
| `last-mile-monitoring-probes-and-connectivity#3` | Configuring the Last Mile Monitoring Probe Policy | 2.89 | 0.0333 |
| `last-mile-monitoring-probes-and-connectivity#0` | Last Mile Monitoring Probes and Connectivity | 1.95 | 0.0305 |
| `last-mile-monitoring-probes-and-connectivity#1` | Probes | 1.91 | 0.0309 |
| `last-mile-monitoring-probes-and-connectivity#2` | Enabling the Last Mile Monitoring Probes Policy | 1.20 | 0.0318 |

**Latency:** 3.6 s · **tokens:** 2943 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q27 (basic): Which KPIs can a Link Quality rule monitor, and what should you export from a Link Quality SLA story to raise a case with the ISP?

Each Link Quality rule can monitor one or more of these KPIs: Packet Loss, Jitter, Latency, and Congestion (xops-network-playbook-link-quality-sla). When raising a case with your ISP, you should open the Actions menu in the top-right corner of the Story and select Export data to ISP template, choosing the relevant time range and link to review the ping and traceroute test results provided ((Optional) Step 2 - Review Ping & Traceroute data).

**Action:** auto_resolve · **issues:** citation dropped: (Optional) Step 2 - Review Ping & Traceroute data

**Citations:**
- `xops-network-playbook-link-quality-sla` (https://knowledge.catonetworks.com/xops-network-playbook-link-quality-sla): XOps Network Playbook - Link Quality SLA; Step 1 - Verifying the Link Quality Is Impacted; Reviewing Site Network Analytics; (Optional) Step 2 - Review Ping & Traceroute data; Step 3 - Troubleshooting Link Quality Issues

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `xops-network-playbook-link-quality-sla#0` | XOps Network Playbook - Link Quality SLA | 2.39 | 0.0333 |
| `configuring-the-connection-sla-settings-for-active-active-socket-sites#2` | Link Health Evaluation | 1.15 | 0.0282 |
| `xops-network-playbook-link-quality-sla#3` | (Optional) Step 2 - Review Ping & Traceroute data | 0.14 | 0.0328 |
| `working-with-link-health-rules#7` | Monitoring Link Quality with Health Rules | 0.04 | 0.0152 |
| `understanding-acceptable-and-unacceptable-sla-for-sites#4` | Operating within Acceptable SLA | -0.65 | 0.0145 |

**Latency:** 3.0 s · **tokens:** 3764 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q28 (intermediate): After a Socket upgrade the site is down and events show 'No open tunnel after grace time'. How long is the grace period, and what must be done before rebooting the Socket?

The socket upgrade grace period is 17 minutes, as indicated by socket-upgrade-failure-troubleshooting. Before rebooting a physical Socket, on-site personnel must collect console logs via a console cable because Socket logs get lost after a reboot, which is crucial for root cause analysis (socket-upgrade-failure-troubleshooting, xops-network-playbook-socket-offline-after-upgrade). Could you please let me know which specific site is affected so we can investigate further?

**Action:** needs_info

**Citations:**
- `socket-upgrade-failure-troubleshooting` (https://knowledge.catonetworks.com/socket-upgrade-failure-troubleshooting): Tunnel Fails to Establish after an Upgrade; CMA Manual Upgrade; Resolving Inaccessible Socket after an Upgrade; Raising cases to Cato Support
- `xops-network-playbook-socket-offline-after-upgrade` (https://knowledge.catonetworks.com/xops-network-playbook-socket-offline-after-upgrade): Step 3 - Resolving Socket Inaccessible after an upgrade

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `socket-upgrade-failure-troubleshooting#11` | CMA Manual Upgrade | 3.49 | 0.0154 |
| `socket-ha-status-troubleshooting#5` | Resolving Incompatible Versions | 3.36 | 0.0152 |
| `socket-upgrade-failure-troubleshooting#10` | Tunnel Fails to Establish after an Upgrade | 3.12 | 0.0325 |
| `socket-upgrade-failure-troubleshooting#12` | Resolving Inaccessible Socket after an Upgrade | 2.79 | 0.0161 |
| `xops-network-playbook-socket-offline-after-upgrade#3` | Step 3 - Resolving Socket Inaccessible after an upgrade | 2.21 | 0.0297 |

**Latency:** 3.5 s · **tokens:** 3775 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q29 (intermediate): What connectivity requirement about upstream TLS inspection applies to Socket upgrades, and which ports must be connected for a gradual upgrade on an X1700?

For gradual Socket upgrades on an X1700, the required ports to connect to the Cato Cloud are Port 1 or Port 9 (available with the add-on card) [connectivity-requirements-for-socket-upgrades]. Additionally, HTTPS traffic from the Socket's WAN IP address must be excluded from any upstream SSL/TLS inspection performed by another device, as TLS inspection in the upstream direction will cause the upgrade process to fail [connectivity-requirements-for-socket-upgrades].

**Action:** auto_resolve

**Citations:**
- `connectivity-requirements-for-socket-upgrades` (https://knowledge.catonetworks.com/connectivity-requirements-for-socket-upgrades): Connectivity Requirements for Socket Upgrades; Socket Port Requirements; Connectivity Requirements

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `connectivity-requirements-for-socket-upgrades#1` | Socket Port Requirements | 2.98 | 0.0328 |
| `connectivity-requirements-for-socket-upgrades#2` | Connectivity Requirements | 2.67 | 0.0331 |
| `product-updates-march-2-2026#2` | New Features & Enhancements | -0.42 | 0.0145 |
| `product-update-december-26th-2022#0` | New Features & Enhancements | -0.85 | 0.0303 |
| `connectivity-requirements-for-socket-upgrades#0` | Connectivity Requirements for Socket Upgrades | -1.20 | 0.0159 |

**Latency:** 2.9 s · **tokens:** 3380 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q30 (basic): A pinned banking app breaks with TLS inspection on. What does Cato recommend, and which operating systems are bypassed from TLS inspection automatically?

For applications with strict security controls like pinned banking apps that fail under TLS inspection, Cato recommends configuring a targeted TLS inspection bypass rule for that application or service, or using the TLS Inspection Configuration Wizard to bypass sensitive domains with minimal configuration (tls-inspection-troubleshooting). Cato manages default TLS inspection rules at the top of the rulebase that automatically bypass specific apps, operating systems, and clients known to cause issues (configuring-tls-inspection-policy-for-the-account).

**Action:** auto_resolve

**Citations:**
- `tls-inspection-troubleshooting` (https://knowledge.catonetworks.com/tls-inspection-troubleshooting): Troubleshooting Failing Application; Unsupported Protocols and Legacy Systems
- `configuring-tls-inspection-policy-for-the-account` (https://knowledge.catonetworks.com/configuring-tls-inspection-policy-for-the-account): Cato Default Bypass Rules for Applications; Default Bypass Rules

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `tls-inspection-troubleshooting#18` | Unsupported Protocols and Legacy Systems | 3.38 | 0.0325 |
| `understanding-cato-autonomous-policies#7` | Related Articles | 2.54 | 0.0152 |
| `configuring-tls-inspection-policy-for-the-account#15` | Default Bypass Rules | 1.68 | 0.0286 |
| `configuring-tls-inspection-policy-for-the-account#1` | Cato Default Bypass Rules for Applications | 1.40 | 0.0167 |
| `tls-inspection-troubleshooting#8` | Troubleshooting Failing Application | 1.14 | 0.0320 |

**Latency:** 3.4 s · **tokens:** 3655 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q31 (basic): Users see certificate warnings when opening blocked HTTPS sites even though TLS inspection is disabled. Why, and what fixes it?

Cato Networks acts as a man-in-the-middle to serve block pages for HTTPS websites even when TLS Inspection is disabled, which causes users to see certificate warnings if the Cato Certificate is not installed on their computer or browser (certificate-warnings-with-blocked-https-websites). To prevent these certificate warnings, you need to install the Cato Certificate on the users' computers and browsers (certificate-warnings-with-blocked-https-websites).

**Action:** auto_resolve

**Citations:**
- `certificate-warnings-with-blocked-https-websites` (https://knowledge.catonetworks.com/certificate-warnings-with-blocked-https-websites): Certificate Warnings with Blocked HTTPS Websites

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `certificate-warnings-with-blocked-https-websites#0` | Certificate Warnings with Blocked HTTPS Websites | 6.60 | 0.0317 |
| `accessing-an-untrusted-website-is-blocked-even-though-tls-inspection-is-disabled#1` | Troubleshooting | 5.38 | 0.0333 |
| `certificate-management#2` | [Certificate Warnings with Blocked HTTPS Websites](https://knowledge.catonetworks.com/docs/certificate-warnings-with-blocked-https-websites.md) | 5.13 | 0.0318 |
| `tls-inspection-troubleshooting#10` | Troubleshooting Hostname Mismatch | 4.35 | 0.0149 |
| `tls-inspection-troubleshooting#1` | Symptoms | 3.65 | 0.0287 |

**Latency:** 3.2 s · **tokens:** 3420 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q32 (intermediate): How do IPS allowlist rules differ from firewall rules in matching, and how can a rule be created directly from a block event?

Hello. Regarding how IPS allowlist rules differ from firewall rules, all matching IPS allowlist rules are applied to traffic, whereas the ordered firewall rulebase only applies the first matching rule, meaning multiple allowlist rules will each generate an event [allowlisting-ips-signatures]. To create an IPS allowlist rule directly from a block event, you can go to Home > Events, select the IPS preset, locate and expand the event for the signature ID, and click the link for the signature in the signature id field to open the New Allow List panel, review the settings, and click Save [allowlisting-ips-signatures].

**Action:** auto_resolve

**Citations:**
- `allowlisting-ips-signatures` (https://knowledge.catonetworks.com/allowlisting-ips-signatures): Allowlisting IPS Signatures; Working with the IPS Allowlist Rulebase; Creating an IPS Allowlist Rule from a Block Event; Managing IPS Allowlist Rules; Manually Creating an IPS Allowlist Rule

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `allowlisting-ips-signatures#5` | Creating an IPS Allowlist Rule from a Block Event | 4.30 | 0.0325 |
| `allowlisting-ips-signatures#4` | Working with the IPS Allowlist Rulebase | 3.48 | 0.0331 |
| `customizing-the-dns-protections-for-ips#10` | Allowlisting DNS Traffic | 2.75 | 0.0147 |
| `allowlisting-ips-signatures#0` | Allowlisting IPS Signatures | 2.58 | 0.0325 |
| `allowlisting-ips-signatures#7` | Manually Creating an IPS Allowlist Rule | 2.42 | 0.0312 |

**Latency:** 3.6 s · **tokens:** 3543 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q33 (basic): How many egress public IPs are included in an account's default license, and what does Cato recommend for VoIP egress rules?

By default, your account license includes 3 unique Cato-allocated public IP addresses that can be used by any PoP [how-to-configure-a-network-rule-to-egress-traffic]. For VoIP traffic and other sensitive applications, Cato recommends configuring network rules with only one egress IP address and enabling the Preferred IP for SIP Traffic advanced setting to ensure the connection state is maintained and consistency is preserved [how-to-configure-a-network-rule-to-egress-traffic].

**Action:** auto_resolve

**Citations:**
- `how-to-configure-a-network-rule-to-egress-traffic` (https://knowledge.catonetworks.com/how-to-configure-a-network-rule-to-egress-traffic): Allocating IPs for your Account; Egressing Traffic for Static Hosts (Optional); Configuring a Network Rule to Egress Traffic to a Static IP; Using Egress IPs for VoIP Traffic

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `how-to-configure-a-network-rule-to-egress-traffic#2` | Allocating IPs for your Account | 2.42 | 0.0331 |
| `working-with-cato-license-types#10` | Understanding the IPs Section | 0.03 | 0.0323 |
| `how-to-configure-a-network-rule-to-egress-traffic#8` | Using Egress IPs for VoIP Traffic | -0.06 | 0.0161 |
| `voip-troubleshooting#7` | Cannot Make Outgoing Calls | -0.09 | 0.0164 |
| `network-rule-evaluation-troubleshooting#20` | Egress PoP Selection Change | -0.34 | 0.0310 |

**Latency:** 3.1 s · **tokens:** 3536 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q34 (basic): How long is a Cato MFA token valid, and when does Cato ask for the code again on a trusted device?

The validity period of a Cato MFA token can be configured by administrators up to 30 days in the Cato Management Application [how-cato-mfa-and-expiration-mechanism-works]. On a trusted device, Cato will request the code again when the token duration expires or if the geolocation changes to a different country, assuming the user selected the option to trust the device when connecting [configuring-the-authentication-policy-for-cato-clients, how-cato-mfa-and-expiration-mechanism-works]. Root cause: MFA token validity and re-prompt behavior are governed by the configured token duration and trusted device settings in the Cato policy [configuring-the-authentication-policy-for-cato-clients, how-cato-mfa-and-expiration-mechanism-works].

**Action:** auto_resolve

**Citations:**
- `managing-sdp-clients-with-the-cato-user-portal` (https://knowledge.catonetworks.com/managing-sdp-clients-with-the-cato-user-portal): Working with Trusted Devices; Showing the Trusted Devices; Changing the MFA Settings
- `configuring-the-authentication-policy-for-cato-clients` (https://knowledge.catonetworks.com/configuring-the-authentication-policy-for-cato-clients): Configuring the Authentication Policy for All Users
- `how-cato-mfa-and-expiration-mechanism-works` (https://knowledge.catonetworks.com/how-cato-mfa-and-expiration-mechanism-works): How Cato MFA and Expiration Mechanism Works

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `managing-sdp-clients-with-the-cato-user-portal#5` | Working with Trusted Devices | 5.73 | 0.0325 |
| `configuring-the-authentication-policy-for-cato-clients#4` | Configuring the Authentication Policy for All Users | 4.29 | 0.0315 |
| `how-cato-mfa-and-expiration-mechanism-works#0` | How Cato MFA and Expiration Mechanism Works | 4.12 | 0.0331 |
| `understanding-expiring-session-for-users#0` | Understanding Expiring Session for Users | 3.23 | 0.0145 |
| `configuring-safenet-trusted-access-sso#5` | Step 3: Configure the Token Validity | 2.45 | 0.0303 |

**Latency:** 5.7 s · **tokens:** 4585 · **models:** triage: openai/gpt-oss-120b (fallback: rate limit (429)), resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…

## Q35 (intermediate): Scheduled SCIM provisioning failed overnight. What are the playbook's three troubleshooting moves?

When responding to Network XOps stories regarding failed scheduled SCIM provisioning, the playbook recommends approaching the problem in a systematic manner: first, verify that the issue is ongoing, then troubleshoot it, and finally confirm that the problem is resolved [xops-network-playbook-scim-provisioning-failed]. Additionally, common troubleshooting steps include validating admin credentials by going to the SCIM Application under Provisioning, updating credentials, expanding Admin Credentials, and clicking Test Connection [scim-sync-and-provisioning-troubleshooting]. You should also check mandatory attributes and ensure that users and groups are assigned to the enterprise application in the Azure portal [scim-sys-and-provisioning-troubleshooting].

**Action:** auto_resolve

**Citations:**
- `xops-network-playbook-scim-provisioning-failed` (https://knowledge.catonetworks.com/xops-network-playbook-scim-provisioning-failed): XOps Network Playbook - SCIM Provisioning Failed; Step 2 - Troubleshooting SCIM Sync Failure; Incident Timeline
- `scim-sync-and-provisioning-troubleshooting` (https://knowledge.catonetworks.com/scim-sync-and-provisioning-troubleshooting): Symptoms; Users Are Not Getting Provisioned to CMA

**Top retrieved chunks** (question search; rerank score, fused RRF score):

| Chunk | Section | Rerank | Fused |
|---|---|---|---|
| `xops-network-playbook-scim-provisioning-failed#8` | Incident Timeline | 5.16 | 0.0300 |
| `xops-network-playbook-scim-provisioning-failed#0` | XOps Network Playbook - SCIM Provisioning Failed | 5.11 | 0.0325 |
| `xops-network-playbook-scim-provisioning-failed#3` | Step 2 - Troubleshooting SCIM Sync Failure | 3.98 | 0.0320 |
| `scim-sync-and-provisioning-troubleshooting#4` | Users Are Not Getting Provisioned to CMA | 3.51 | 0.0147 |
| `scim-sync-and-provisioning-troubleshooting#1` | Symptoms | 3.42 | 0.0269 |

**Latency:** 5.4 s · **tokens:** 3016 · **models:** triage: gemini-3.5-flash-lite, resolution: gemini-3.5-flash-lite · **KB snapshot:** crawled 2026-12-01T10:24:04Z, 1536 articles, llms.txt sha256 a28b57470551…
