# Repository operations

Use short-lived feature branches and pull requests against main. Required CI: Foundation CI / foundation (expand as code is introduced). The repository owner should enable main branch rules requiring review and successful checks, deny force pushes/deletions and enable security scanning where eligible. These settings are not configured by source files.

Use separate development, staging and production GitHub environments when deployment begins. Production environment approval and secret access must be configured before adding deployment jobs. Never expose secrets to fork PR workflows. Keep third-party actions pinned and review upgrades.

Do not change the repository's public visibility from automation. Switch to private before any proprietary or confidential material is committed; previous public clones and forks may persist. Verify collaborator access and third-party licence obligations before the transition.
