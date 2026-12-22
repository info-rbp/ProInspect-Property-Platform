# Repository operations

Direct commits to main are authorised by the owner. Pull requests and feature branches are optional, not a mandatory release gate. Keep changes small and tested. Foundation CI and Worker Build Check remain enabled; the Cloudflare deployment build runs tests and a dry run before upload. Never expose credentials to fork workflows. Keep third-party actions pinned and review upgrades. The single remote development environment uses only test-prefixed hostnames and dedicated storage.

Do not change the repository's public visibility from automation. Switch to private before any proprietary or confidential material is committed; previous public clones and forks may persist. Verify collaborator access and third-party licence obligations before the transition.
