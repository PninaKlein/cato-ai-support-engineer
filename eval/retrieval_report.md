# Retrieval report

Generated 2026-12-04 10:10 UTC by `python -m eval.retrieval_metrics`. Pipeline: dense (BAAI/bge-small-en-v1.5) top 20 + BM25 top 20, RRF k=60, rerank (Xenova/ms-marco-MiniLM-L-6-v2), keep 5 chunks.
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
