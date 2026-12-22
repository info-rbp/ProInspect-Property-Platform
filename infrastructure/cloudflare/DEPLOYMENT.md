# Automatic development deployment

Repository info-rbp/ProInspect-Property-Platform, branch main, Worker proinspect-property-platform. Direct commits are authorised. Automatic builds are enabled; previews disabled. The locked npm dependencies and workspace scripts target core/. GitHub CI performs a build-only dry run with synthetic bindings. Cloudflare uses the actual dedicated resource variables.

- Build command: npm test && npm run build && npm run deploy:check
- Deploy command: npm run deploy
- Node.js: 22.23.5
- Build variables: PROINSPECT_D1_DATABASE_ID, PROINSPECT_D1_DATABASE_NAME, PROINSPECT_R2_BUCKET_NAME
- The existing user-selected build credential is configured; a dedicated credential remains recommended.

The initial Git-triggered build passed tests and dry run but upload was blocked by the existing API-managed Worker conflict. For the first source-controlled deployment only, the operator may explicitly use the force flag after verifying the intended Worker, bindings and domains. Return to the standard non-force deploy command after successful takeover. Keep --no-provision and explicit resource identifiers. Do not use force to overwrite unrelated Workers or changes. Record the deployed version, commit and HTTP/binding verification.
