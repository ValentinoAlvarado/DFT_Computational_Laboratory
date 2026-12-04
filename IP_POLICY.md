# DFT-STUDIO — Intellectual Property Policy

**Strategy:** Mixed  
**Status:** Initial governance policy; component-level licenses are not yet assigned.

## 1. Default rule

This repository does not grant a blanket open-source license. Unless a component contains an explicit license or written permission, no additional permission to copy, modify, redistribute, sublicense, or commercially exploit that component is granted by this repository.

A private GitHub repository is not an access-control boundary between folders. Every collaborator with repository access may be able to inspect its contents.

## 2. Component classifications

### OPEN

A component may be published as open source only when all of the following are recorded:

- Its exact repository path and responsible rights holder.
- The selected SPDX license identifier.
- A license file or unambiguous license notice covering that component.
- Third-party dependency and asset obligations.
- Approval to publish the code and its associated documentation or data.

No component is OPEN merely because it is stored in GitHub.

### COMMERCIAL

Commercial components are distributed under an explicit commercial agreement or license. Their source may remain private. Do not mix commercially restricted source into a public release without an approved distribution strategy.

### RESTRICTED

Restricted material includes trade secrets, credentials, private keys, confidential customer information, unpublished inventions awaiting an IP decision, and data whose terms prohibit repository storage or disclosure.

Do not commit secrets or confidential customer data. Use a separate private repository or controlled storage for restricted components where repository-wide access cannot be narrowed sufficiently.

## 3. Third-party material

Before adding code, data, fonts, images, sound, video, models, or other assets from third parties, record the source and applicable license or permission. Do not assume that access to an asset implies redistribution rights.

## 4. Contributions

Before accepting an external contribution, establish the contributor's authority to submit it and the terms under which it may be used. A future contribution agreement or contributor license agreement may be adopted if the project begins accepting external contributions.

## 5. Release gate

A release must not contain an unclassified component. The release checklist must verify:

1. Component classification.
2. Rights holder and provenance.
3. License compatibility.
4. Third-party notices.
5. Data and media permissions.
6. Approval to publish.

## 6. Scope and review

This document records the project's operational policy. It is not legal advice and does not replace a legal review of copyright, patents, contracts, privacy, or applicable Peruvian and international law.

The policy must be reviewed before the first public release or commercial distribution.
