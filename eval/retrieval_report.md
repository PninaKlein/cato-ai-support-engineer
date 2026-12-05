# Retrieval report

Generated 2026-12-05 16:21 UTC by `python -m eval.retrieval_metrics`. Pipeline: dense (BAAI/bge-small-en-v1.5) top 20 + BM25 top 20, RRF k=60, rerank (Xenova/ms-marco-MiniLM-L-6-v2), keep 5 chunks.
Article level: a question counts as a hit if any of its gold articles is among the articles of the top 5 chunks. Gold labels are ours (eval/gold_labels.jsonl); 35/35 hand-verified so far.

| Metric | Value |
|---|---|
| recall@5 (hybrid + rerank) | 0.971 |
| MRR (hybrid + rerank) | 0.952 |
| recall@20 (dense only) | 1.000 |

## Threshold
Top rerank score on hits: min 0.79, median 5.75. Current `RETRIEVAL_THRESHOLD` = -3.0; questions below it: none.
Tuned on these same 35 questions, which are all answerable from the KB, so it only shows that in-domain questions pass; there is no out-of-domain set to measure refusals.

## Per question
| Q | rank | dense@20 | top score | gold | top-5 articles |
|---|---|---|---|---|---|
| Q01 | 1 | yes | 6.01 | socket-mtu-and-dtls-tunnels | socket-mtu-and-dtls-tunnels |
| Q02 | 1 | yes | 7.69 | socket-mtu-and-dtls-tunnels | socket-mtu-and-dtls-tunnels, exchanging-socket-ports, showing-the-site-network-analytics, cato-socket-software-end-of-support-policy |
| Q03 | 1 | yes | 8.32 | socket-mtu-and-dtls-tunnels | socket-mtu-and-dtls-tunnels, cato-socket-link-sla-architecture, what-are-cato-sockets |
| Q04 | 1 | yes | 7.61 | configuring-bgp-neighbors-for-a-cato-socket, configuring-bgp-neighbors-for-an-ipsec-connection | configuring-bgp-neighbors-for-a-cato-socket, configuring-bgp-neighbors-for-an-ipsec-connection |
| Q05 | - | yes | 2.97 | xops-network-playbook-bgp-prefix-exhaustion | configuring-bgp-neighbors-for-a-cato-socket, configuring-bgp-neighbors-for-an-ipsec-connection, working-with-bgp-summary-routes, using-bgp-in-the-cato-cloud |
| Q06 | 1 | yes | 6.40 | working-with-bgp-summary-routes | working-with-bgp-summary-routes, configuring-bgp-neighbors-for-a-cato-socket, cloud-interconnect-for-azure-public-cloud, product-update-oct-30th-2023 |
| Q07 | 1 | yes | 3.27 | configuring-bfd-for-bgp-neighbors | configuring-bfd-for-bgp-neighbors, recommendations-for-ipsec-connections |
| Q08 | 1 | yes | 6.59 | configuring-bfd-for-bgp-neighbors | configuring-bfd-for-bgp-neighbors, using-bgp-in-the-cato-cloud, recovery-mechanisms-for-cato-site-types |
| Q09 | 1 | yes | 5.80 | xops-network-playbook-bgp-session-disconnected | xops-network-playbook-bgp-session-disconnected |
| Q10 | 1 | yes | 5.08 | ipsec-site-connectivity-troubleshooting, xops-network-playbook-ipsec-phase2-failure | xops-network-playbook-ipsec-phase2-failure, ipsec-site-connectivity-troubleshooting, troubleshooting-ipsec-connectivity, configuring-ipsec-ikev2-sites |
| Q11 | 1 | yes | 4.57 | configuring-ipsec-ikev2-sites, working-with-advanced-configuration-for-the-account, xops-network-playbook-ipsec-phase2-failure | xops-network-playbook-ipsec-phase2-failure, configuring-ipsec-ikev2-sites, working-with-advanced-configuration-for-the-account, ipsec-tunnel-fails-to-establish-with-ts-unacceptable-meraki-vpn-health-check |
| Q12 | 1 | yes | 7.09 | cato-cloud-thresholds-and-limits, recommendations-for-ipsec-connections | cato-cloud-thresholds-and-limits, recommendations-for-ipsec-connections, configuring-ipsec-ikev1-sites, configuring-ipsec-ikev2-sites |
| Q13 | 1 | yes | 8.13 | recommendations-for-ipsec-connections | recommendations-for-ipsec-connections, cato-ipsec-guide-ikev1-vs-ikev2, selecting-the-connection-type-for-a-site, configuring-sites-with-ipsec-connections |
| Q14 | 1 | yes | 0.79 | cato-ipsec-guide-ikev1-vs-ikev2, configuring-ipsec-ikev1-sites, configuring-ipsec-ikev2-sites | configuring-ipsec-ikev1-sites, configuring-ipsec-ikev2-sites, sample-procedure-adding-a-site-with-ipsec-ikev1, sample-procedure-adding-a-site-with-ipsec-ikev2 |
| Q15 | 1 | yes | 1.10 | recommendations-for-ipsec-connections | recommendations-for-ipsec-connections, changing-azure-vsockets-to-a-different-vm-size, azure-ha-vsocket-troubleshooting |
| Q16 | 1 | yes | 8.16 | configuring-your-account-to-support-ip-overlapping | configuring-your-account-to-support-ip-overlapping, what-is-cato-private-access, configuring-system-settings-for-the-account, working-with-the-cato-system-range |
| Q17 | 1 | yes | 5.56 | using-an-alternate-udp-port-for-socket-and-client-dtls-traffic | using-an-alternate-udp-port-for-socket-and-client-dtls-traffic, understanding-cato-networking-in-china, account-network-settings |
| Q18 | 1 | yes | 5.63 | performance-troubleshooting-socket-behind-a-third-party-firewall | performance-troubleshooting-socket-behind-a-third-party-firewall, cato-sockets, what-is-the-socket-next-gen-lan-firewall, directory-services-and-user-awareness-errors-troubleshooting, troubleshooting-socket-site-packet-loss |
| Q19 | 1 | yes | 4.11 | what-is-socket-ha | what-is-socket-ha |
| Q20 | 1 | yes | 4.41 | what-is-socket-ha | what-is-socket-ha, manually-activate-socket-ha-failover, aws-ha-vsocket-troubleshooting |
| Q21 | 1 | yes | 6.71 | what-is-socket-ha | what-is-socket-ha, x1600-socket-wifi-faq, x1600-socket-deployment-guide-1, x1600-cellular-socket-frequency-bands |
| Q22 | 1 | yes | 5.34 | manually-activate-socket-ha-failover | manually-activate-socket-ha-failover, product-updates-november-10-2025 |
| Q23 | 1 | yes | 4.31 | monitoring-your-site-with-connectivity-events | monitoring-your-site-with-connectivity-events, aws-ha-vsocket-troubleshooting, xops-network-playbook-ha-status-is-not-ready, socket-ha-status-troubleshooting |
| Q24 | 1 | yes | 7.06 | monitoring-your-site-with-connectivity-events | monitoring-your-site-with-connectivity-events, analyzing-events-in-your-network, understanding-socket-connectivity-event-message-fields, working-with-link-health-rules |
| Q25 | 1 | yes | 7.06 | understanding-acceptable-and-unacceptable-sla-for-sites | understanding-acceptable-and-unacceptable-sla-for-sites, configuring-the-connection-sla-settings-for-active-passive-socket-sites |
| Q26 | 1 | yes | 5.54 | last-mile-monitoring-probes-and-connectivity | last-mile-monitoring-probes-and-connectivity, experience-monitoring-configuring-the-experience-monitoring-probes-and-policy |
| Q27 | 1 | yes | 3.26 | xops-network-playbook-link-quality-sla | xops-network-playbook-link-quality-sla, working-with-link-health-rules, retrieving-diagnostic-data-with-site-operations-story-actions, configuring-the-connection-sla-settings-for-active-active-socket-sites |
| Q28 | 1 | yes | 7.66 | socket-upgrade-failure-troubleshooting, xops-network-playbook-socket-offline-after-upgrade | socket-upgrade-failure-troubleshooting, socket-ha-status-troubleshooting |
| Q29 | 1 | yes | 5.70 | connectivity-requirements-for-socket-upgrades | connectivity-requirements-for-socket-upgrades, socket-x1700-deployment-guide, cato-socket-connection-prerequisites-and-known-limitations, product-update-december-26th-2022 |
| Q30 | 3 | yes | 4.94 | best-practices-for-tls-inspection, configuring-tls-inspection-policy-for-the-account | tls-inspection-troubleshooting, understanding-cato-autonomous-policies, configuring-tls-inspection-policy-for-the-account, using-the-tls-inspection-configuration-wizard, testing-tls-inspection-in-the-cato-cloud |
| Q31 | 1 | yes | 7.76 | certificate-warnings-with-blocked-https-websites | certificate-warnings-with-blocked-https-websites, accessing-an-untrusted-website-is-blocked-even-though-tls-inspection-is-disabled, certificate-management, tls-inspection-troubleshooting |
| Q32 | 1 | yes | 6.76 | allowlisting-ips-signatures | allowlisting-ips-signatures, traffic-intermittently-fails-to-match-firewall-rules |
| Q33 | 1 | yes | 4.76 | how-to-configure-a-network-rule-to-egress-traffic | how-to-configure-a-network-rule-to-egress-traffic, working-with-cato-license-types, hardware, network-rule-evaluation-troubleshooting |
| Q34 | 1 | yes | 6.77 | how-cato-mfa-and-expiration-mechanism-works | how-cato-mfa-and-expiration-mechanism-works, managing-sdp-clients-with-the-cato-user-portal, configuring-the-authentication-policy-for-cato-clients, sso-session-behavior-for-windows-sdp-client, configuring-safenet-trusted-access-sso |
| Q35 | 1 | yes | 4.76 | xops-network-playbook-scim-provisioning-failed | xops-network-playbook-scim-provisioning-failed, xops-network-playbooks-1 |

## Failure analysis

Each failing query is followed through the pipeline: the best rank of the expected article in the dense top 20, the BM25 top 20, after RRF fusion and after the cross-encoder rerank (the agent keeps the top 5). Ranks are recomputed by `eval/retrieval_metrics.py`; the classification, cause and fix are our analysis, kept in `eval/retrieval_cases.json`. Question-set failures are every question whose gold article is not ranked first. Conversation cases are the articles the scenario eval reported as missing; their queries are the ones the agent issued in the final scenario eval run (eval/scenario_runs.jsonl, run 1).

| Case | Expected article | Dense | BM25 | Fused | Rerank | Outcome | Class |
|---|---|---|---|---|---|---|---|
| Q05 | xops-network-playbook-bgp-prefix-exhaustion | 8 | - | 11 | 12 | not in top 5 | lost at rerank |
| Q30 | best-practices-for-tls-inspection, configuring-tls-inspection-policy-for-the-account | 2 | 7 | 5 | 3 | top 5 | not a retrieval failure (gold label narrower than the KB) |
| SC-01 turn 1 | configuring-bgp-neighbors-for-a-cato-socket | 1 | 4 | 1 | 3 | sent (including 'Advanced BGP Settings', which holds 'the smallest Hold Time is used for the pair'); not cited | not a retrieval failure (sent, not used) |
| SC-02 turn 2 | xops-network-playbook-link-quality-sla | - | - | - | - | not sent; two monitoring-page articles from the finding searches took the KB budget | not a candidate (question); lost at rerank (finding) |
| SC-06 turn 1 | xops-network-playbook-link-quality-sla | - | - | - | - | not sent; 13 excerpts trimmed by the prompt cap | not a candidate (question); lost at rerank (finding) |
| SC-08 turn 1 | cato-ipsec-guide-ikev1-vs-ikev2 | - | - | - | - | not sent; POL-CRED was a search hit but trimmed by the prompt cap (pinning bug, fixed in this change) | not a candidate (cross-reference); policy lost to the prompt cap |
| SC-11 turn 1 | recommendations-for-ipsec-connections | - | - | - | - | not sent; the phase-2 playbook was sent | not a candidate |
| SC-12 turn 2 | xops-network-playbook-socket-offline-after-upgrade | - | 9 | 18 | 2 | retrieved at rank 2 but not sent: trimmed by the prompt cap | retrieved, lost to the prompt cap (crowded out by finding articles) |

**Q05** (`xops-network-playbook-bgp-prefix-exhaustion`). The answer is split across two playbook chunks: the 1,024-route limit is in 'Check BGP Status' (#3), stated inside a procedure ('confirm the number of routes has reached the limit of 1024 routes') rather than as a fact, and the two reduction methods are in #4. #4 is a dense candidate (rank 8) but BM25 misses it; #3 is not a candidate at all (dense rank 74). The question's wording ('accept ... from a neighbor', 'reduce the advertised routes') matches the BGP-neighbor configuration article's 'Accept' section almost word for word, so the cross-encoder ranks four neighbor-configuration chunks above the playbook. None of them contains the limit.
Top reranked chunks: `configuring-bgp-neighbors-for-a-cato-socket#5`, `configuring-bgp-neighbors-for-an-ipsec-connection#6`, `working-with-bgp-summary-routes#1`. *Fix:* Merge a short procedural section with its neighbours when chunking, or expand a hit to its neighbouring sections (already done in conversations, not in this metric); a query rewrite that turns 'how many routes can a Socket accept' into 'route limit' would let BM25 find #3.

**Q30** (`best-practices-for-tls-inspection, configuring-tls-inspection-policy-for-the-account`). The top hit, 'TLS Inspection Troubleshooting > Unsupported Protocols and Legacy Systems', answers the first half almost verbatim ('A mobile app (e.g., banking or security app) ... enforces certificate pinning ... the correct action is to bypass TLS Inspection'), but it is not one of our gold articles. The second half (which operating systems are bypassed automatically) is in the gold chunk 'Default Bypass Rules' at rank 3. Both halves are in the top 5; only MRR is affected.
Top reranked chunks: `tls-inspection-troubleshooting#18`, `understanding-cato-autonomous-policies#7`, `configuring-tls-inspection-policy-for-the-account#15`. *Fix:* None needed for retrieval. The hand-verified gold labels are left unchanged, so the metric stays conservative.

**SC-01 turn 1** (`configuring-bgp-neighbors-for-a-cato-socket`). Retrieval found the article (dense and fused rank 1) and the chunk with the Hold Time rule reached the prompt. The model answered from the route-limit playbook and did not use or cite the neighbor article.
Top reranked chunks: `socket-version-26-0-release-notes#6`, `understanding-bgp-configuration-changes-for-socket-sites#1`, `configuring-bgp-neighbors-for-a-cato-socket#6`. *Fix:* Generation, not retrieval: a finding for the timer mismatch (customer 10/30 vs Cato default 60/20) would make the model address it.

**SC-02 turn 2** (`xops-network-playbook-link-quality-sla`). The customer's words ('slow', 'all websites and Teams') never appear in the playbook, which talks about 'link quality SLA'. The finding 'Last-mile quality alert ... packet loss and jitter' ranks the playbook 1st in BM25, but the cross-encoder prefers a monitoring drill-down page, and a finding search keeps only its top hit. The numeric finding ('WAN1 packet loss avg 6.54%, jitter p95 ...') matches nothing useful in dense or BM25.
Top reranked chunks: `no-internet-error-on-windows-ncsi-troubleshooting#0`, `the-user-experience-monitoring-drill-down-page-remote-and-office-users#24`, `microsoft-teams-configuring-the-experience-monitoring-ucaas-connector#3`. *Fix:* Map finding types to their playbooks by rule (a last-mile alert or high loss -> the link-quality playbook), as POL-SEC is pinned for security, or word findings in KB vocabulary ('link quality SLA degraded: packet loss, jitter').

**SC-06 turn 1** (`xops-network-playbook-link-quality-sla`). Same as SC-02. The churn message ('THIRD time', 'evaluating Zscaler') pulls report-generation articles; the last-mile alert finding has the playbook at BM25 rank 14 and rerank 17, and the disconnect finding retrieves an X1600 cellular article.
Top reranked chunks: `generating-dem-site-experience-reports#2`, `generating-a-site-network-story-report#3`, `generating-a-security-events-report#2`. *Fix:* As SC-02.

**SC-08 turn 1** (`cato-ipsec-guide-ikev1-vs-ikev2`). The guide is expected only because POL-CRED refers to it by title ('IPsec PSKs may be up to 64 characters (see "Cato IPsec Guide: IKEv1 vs IKEv2")'); the customer never asks about key length or IKE versions, so no search finds it. Separately, POL-CRED itself was retrieved at rank 1 but sat behind a long finding article and was trimmed: the pinning only added policies that were not already retrieved, so it did not move this one to the front.
Top reranked chunks: `POL-CRED#0`, `cato-cloud-to-fortigate-via-ha-ipsec-tunnels#9`, `troubleshooting-ipsec-connectivity#0`. *Fix:* Pinning now always moves pinned policies to the front (with a test). Following article titles referenced inside pinned policies would bring in the guide.

**SC-11 turn 1** (`recommendations-for-ipsec-connections`). The recommendations article is needed for 'use AES-GCM', which follows from the encryption mismatch in the IPsec telemetry (Cato AES-GCM-256 vs the peer's AES-CBC-256). Our IPsec finding only reports 'tunnel down, last error NO_PROPOSAL_CHOSEN', so neither the question nor the findings mention encryption, and the phase-2 playbook (correctly) wins.
Top reranked chunks: `why-do-routes-to-ipsec-sites-still-exist-in-socket-even-though-ipsec-tunnels-are#2`, `xops-network-playbook-ipsec-phase2-failure#3`, `ipsec-site-connectivity-troubleshooting#6`. *Fix:* Add a rule-based finding for the proposal mismatch ('IPsec encryption mismatch: Cato AES-GCM-256, peer AES-CBC-256'); its search would find the GCM recommendation.

**SC-12 turn 2** (`xops-network-playbook-socket-offline-after-upgrade`). The question search ranks the playbook 2nd. But the two finding searches ('WAN1 packet loss avg 13.32% ...', '1 disconnects ...') return weak matches (rerank 1.31 and -1.80, both above the -3.0 cut-off), each is expanded to up to 1,200 tokens and placed first, and the 20,000-character prompt cap then trims the question's hits.
Top reranked chunks: `socket-upgrade-failure-troubleshooting#12`, `xops-network-playbook-socket-offline-after-upgrade#3`, `cato-socket-rma-process#2`. *Fix:* Accept a finding hit only above a higher score (e.g. 2.0) and cap finding articles at two; or always keep the question's top hit ahead of finding articles.

**Patterns.** (1) Customer wording and KB wording differ ("slow" vs "link quality SLA"; a limit stated inside a procedure), so the question search alone often misses playbooks. (2) Telemetry findings worded as raw numbers retrieve generic monitoring pages, and weak finding hits crowd the question's hits out of the prompt. (3) Articles expected only through a policy's cross-reference are never searched for. (4) Two cases are not retrieval failures: the content was found and the gold label or the generation is the gap.
