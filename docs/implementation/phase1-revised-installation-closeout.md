# Phase 1 owner-revised installation closeout — 25 December 2026

## Determination

The owner-revised **application installation and supporting infrastructure implementation** is complete in disposable CI, not a persistent or production deployment, and not formal protected-release acceptance. The owner approved all four former evaluation applications, accepted intended software licence usage (including PropMS as-is), authorised single-owner Wiki approval and stable specification identifiers, and deferred comprehensive application-specific testing to the final stage. Phase 2 defines the actual business workflows and operating rules.

## Verified shared application candidate

- PR [#22](https://github.com/info-rbp/ProInspect-Property-Platform/pull/22), exact source merge commit `f414fe0c6522ec2262a3e6ff3f2fdad021f4634b`.
- ARM64 build, architecture, full app inventory verification, disposable installation, existing mandatory acceptance scenarios, backup and restoration, immutable image publication: all **passed** in run [51756719350](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51756719350), job 160002114159.
- Published image: `ghcr.io/info-rbp/proinspect-frappe@sha256:482209f2f8b6044613bfd51c131ebf35f9b15d5474fb5ad4bf4472fa7c27512d`. Immutable commit tag `sha-f414fe0c6522ec2262a3e6ff3f2fdad021f4634b`; local tested ID `sha256:33fb74721be9f41cffaa7bb9227bb78d7f51f0091620c981d89ca8c7793add7d`. Evidence artifact 17840361466. Protected digest acceptance and promotion to 16-dev were skipped, not passed.
- All 18 intended applications verified: Frappe, ERPNext, HRMS, CRM, Telephony, Helpdesk, Insights, Wiki, Payments, Learning, Australian Localisation, Builder, DocStudio, Doc Intelligence, PropMS, Frappoint, Frappe Appointment, ProInspect Connect. Flow 0.1.31 is supporting runtime, not a nineteenth site application.
- Previous 13-app and 15-app digests retained, including 15-app `sha256:53fcbd8a02411c176959fc68f3bb27491e9b980106dc2ddfd9dcae1b05e0d798`. No Cloudflare redeployment necessary for these changes.

## Verified isolated Suite infrastructure

PR [#21](https://github.com/info-rbp/ProInspect-Property-Platform/pull/21) merged into main `d697644ee00bf586c1facb86925822f54341fc4e`. Source `729d4d4b3137b883f575a565c6486bbc1a90aa66` passed all five jobs in run [51762978722](https://github.com/info-rbp/ProInspect-Property-Platform/actions/runs/51762978722).

| Component | Scope and result | Evidence |
| --- | --- | --- |
| Suite 0.1.0 | Independent ARM64 image build, dependencies, asset build, Redis connectivity, fresh MariaDB site install, migration and listed apps passed. Frappe 17.0.0-dev at dfe765d8226edb9210fb532b182617d4d8e08d8a; development candidate only. | Job 160022281184, local image ID sha256:f10c72a15b44d2069ea60eeb6716f696a12edfd2967679a295aa985ba87ea9f1; evidence artifact 17839878794 |
| Mailroom 0.0.1 | Independent ARM64 site build/install/migrate passed with Frappe 16.68.0 and Insights 3.52.2. | Job 160022281249, local image ID sha256:3ca09572a4301cb790035fe3d006ba6a0034bd9c61a774cf40dd6b81e574e684; evidence artifact 17839754183 |
| Meet SFU | ARM64 source build passed, not activated. | Job 160022281205, local image ID sha256:7beae3c9c44ededf89a8aa12e479d07f6af04562e3f2e430dfc5fe66d2ed456a |
| Optional recorder | ARM64 source build passed, not activated. | Job 160022281269, local image ID sha256:7d923f98fe3e79302a4000fc76dfdecf065eb6dcfd2fd157f9391d9e0dce5d61 |
| Stalwart 1.3.2 | Exact registry ARM64 pull verified; not started. | Job 160022280931, registry digest sha256:387e8b7a1ff8b51356c67b7f9df2e4832d6f9015ed17237324a5d0207619028a |

Suite requires a Frappe storage API absent from v16.68; it therefore uses the pinned independent v17 development revision. Shared and Mailroom remain on v16. No upstream licence notices changed. Suite and Mailroom dependency resolution and installed manifests are captured in the linked CI artifacts; local image IDs are **not** registry digests. Before persistent deployment, freeze reviewed transitive dependencies and media base image resolutions, publish/review immutable images, confirm v17 deployment suitability, and verify recovery, authentication, isolation, and service networking. No external mail, conferencing, real data, provider activation, browser testing or production deployment claimed.

## Wiki and next phases

Single-owner approval implementation is explicitly configured by a designated human, requires roles/reason/evidence, preserves the independent approval option and immutable scoped snapshots with stable SOT identifiers. Existing 70 Connect regression checks and required CI passed. No actual owner identity has been configured in a persistent Wiki; Google Drive remains authoritative for business specifications until persistent private Wiki/SSO and content migration are approved.

- Phase 2: prepare business specifications, ownership boundaries and workflows; avoid activating competing booking engines or financial, mail, AI or signing providers. Retain Doc Intelligence quarantine.
- Dedicated final testing: comprehensive application-specific, permission/data-isolation, workflow, live sandbox, integration and end-to-end tests; earlier targeted results are historical evidence only.
- Hosting and release: persistent Frappe, Wiki, MariaDB, Redis, Flow, Keycloak, PostgreSQL, Documenso, isolated Suite/Mailroom, optional media and mail connectivity, backup and monitoring. Owner expressly deferred hosting. No protected promotion or formal production sign-off.

All 19 approved application capabilities (18 shared plus Suite separately) have verified disposable installations; Mailroom/Insights support the independent mail site. This count does not double-count framework or Insights on separate sites, and does not treat supporting services as additional approved Frappe applications. No claim that the entire live platform is operational.
