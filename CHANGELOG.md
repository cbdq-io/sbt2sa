# Changelog


## 1.1.0 (2026-12-18)

### Features

* Add the THREAD_COUNT option. [Ben Dalling]

### Build

* Bump ghcr.io/devcontainers/features/python. [dependabot[bot]]

  Bumps ghcr.io/devcontainers/features/python from 1.8.1 to 1.8.2.

  ---
  updated-dependencies:
  - dependency-name: ghcr.io/devcontainers/features/python
    dependency-version: 1.8.2
    dependency-type: direct:production
    update-type: version-update:semver-patch
  ...

### Documentation

* Document TOPICS_AND_SUBSCRIPTIONS. [orazal12]


## 1.0.11 (2026-11-25)

### Build

* Bump cbdq-io/gitflow-action from 1.0.8 to 1.1.1. [dependabot[bot]]

  Bumps [cbdq-io/gitflow-action](https://github.com/cbdq-io/gitflow-action) from 1.0.8 to 1.1.1.
  - [Release notes](https://github.com/cbdq-io/gitflow-action/releases)
  - [Changelog](https://github.com/cbdq-io/gitflow-action/blob/develop/CHANGELOG.md)
  - [Commits](https://github.com/cbdq-io/gitflow-action/compare/1.0.8...1.1.1)

  ---
  updated-dependencies:
  - dependency-name: cbdq-io/gitflow-action
    dependency-version: 1.1.1
    dependency-type: direct:production
    update-type: version-update:semver-minor
  ...

* Bump ghcr.io/devcontainers/features/python. [dependabot[bot]]

  Bumps ghcr.io/devcontainers/features/python from 1.8.0 to 1.8.1.

  ---
  updated-dependencies:
  - dependency-name: ghcr.io/devcontainers/features/python
    dependency-version: 1.8.1
    dependency-type: direct:production
    update-type: version-update:semver-patch
  ...


## 1.0.10 (2026-11-05)

### Fix

* Exempted CVE-2026-114613 in .trivyignore with justification. [James Loughlin]

* Use async Service Bus client to resolve message processing failures. [Ben Dalling]

* Handle message lock errors better. [Ben Dalling]

### Build

* Bump ghcr.io/devcontainers/features/docker-in-docker. [dependabot[bot]]

  Bumps ghcr.io/devcontainers/features/docker-in-docker from 4.1.1 to 4.1.3.

  ---
  updated-dependencies:
  - dependency-name: ghcr.io/devcontainers/features/docker-in-docker
    dependency-version: 4.1.3
    dependency-type: direct:production
    update-type: version-update:semver-patch
  ...


## 1.0.9 (2026-10-14)

### Fix

* Replace BAD release 1.0.8. [Ben Dalling]

* Correct exception handling. [Ben Dalling]

* Remove changes introduced in 1.0.8. [Ben Dalling]


## 1.0.8 (2026-10-14)

### Fix

* Serialized receiver operations to prevent concurrent AMQP access during lock. [Ben Dalling]

### Build

* Bump ghcr.io/devcontainers/features/docker-in-docker. [dependabot[bot]]

  Bumps ghcr.io/devcontainers/features/docker-in-docker from 4.1.2 to 4.1.3.

  ---
  updated-dependencies:
  - dependency-name: ghcr.io/devcontainers/features/docker-in-docker
    dependency-version: 4.1.3
    dependency-type: direct:production
    update-type: version-update:semver-patch
  ...

* Bump ghcr.io/devcontainers/features/docker-in-docker. [dependabot[bot]]

  Bumps ghcr.io/devcontainers/features/docker-in-docker from 4.1.1 to 4.1.2.

  ---
  updated-dependencies:
  - dependency-name: ghcr.io/devcontainers/features/docker-in-docker
    dependency-version: 4.1.2
    dependency-type: direct:production
    update-type: version-update:semver-patch
  ...


## 1.0.7 (2026-09-23)

### Fix

* Release/1.0.7. [James Loughlin]

### Build

* Bump ghcr.io/devcontainers/features/docker-in-docker. [dependabot[bot]]

  Bumps ghcr.io/devcontainers/features/docker-in-docker from 4.1.0 to 4.1.1.

  ---
  updated-dependencies:
  - dependency-name: ghcr.io/devcontainers/features/docker-in-docker
    dependency-version: 4.1.1
    dependency-type: direct:production
    update-type: version-update:semver-patch
  ...

* Bump cbdq-io/gitflow-action from 1.0.7 to 1.0.8. [dependabot[bot]]

  Bumps [cbdq-io/gitflow-action](https://github.com/cbdq-io/gitflow-action) from 1.0.7 to 1.0.8.
  - [Release notes](https://github.com/cbdq-io/gitflow-action/releases)
  - [Changelog](https://github.com/cbdq-io/gitflow-action/blob/develop/CHANGELOG.md)
  - [Commits](https://github.com/cbdq-io/gitflow-action/compare/1.0.7...1.0.8)

  ---
  updated-dependencies:
  - dependency-name: cbdq-io/gitflow-action
    dependency-version: 1.0.8
    dependency-type: direct:production
    update-type: version-update:semver-patch
  ...


## 1.0.6 (2026-09-17)

### Fix

* Ensure the loader can handle binary data. [Ben Dalling]


## 1.0.5 (2026-09-02)

### Fix

* Resolve CVE-2026-53615. [Ben Dalling]

* Skip GitFlow and changelog workflows for dependabot PRs. [Ben Dalling]

### Build

* Bump ghcr.io/devcontainers/features/docker-in-docker. [dependabot[bot]]

  Bumps ghcr.io/devcontainers/features/docker-in-docker from 4.0.0 to 4.1.0.

  ---
  updated-dependencies:
  - dependency-name: ghcr.io/devcontainers/features/docker-in-docker
    dependency-version: 4.1.0
    dependency-type: direct:production
    update-type: version-update:semver-minor
  ...

* Bump cbdq-io/gitflow-action from 1.0.6 to 1.0.7. [dependabot[bot]]

  Bumps [cbdq-io/gitflow-action](https://github.com/cbdq-io/gitflow-action) from 1.0.6 to 1.0.7.
  - [Release notes](https://github.com/cbdq-io/gitflow-action/releases)
  - [Changelog](https://github.com/cbdq-io/gitflow-action/blob/develop/CHANGELOG.md)
  - [Commits](https://github.com/cbdq-io/gitflow-action/compare/1.0.6...1.0.7)

  ---
  updated-dependencies:
  - dependency-name: cbdq-io/gitflow-action
    dependency-version: 1.0.7
    dependency-type: direct:production
    update-type: version-update:semver-patch
  ...


## 1.0.4 (2026-08-12)

### Fix

* Add basic instructions for creating a release. [Ben Dalling]

* Trivy config. [Ben Dalling]

* Hadolint prefers UID over user name in Dockerfile. [Ben Dalling]

### Build

* Bump actions/setup-python from 6 to 7. [dependabot[bot]]

  Bumps [actions/setup-python](https://github.com/actions/setup-python) from 6 to 7.
  - [Release notes](https://github.com/actions/setup-python/releases)
  - [Commits](https://github.com/actions/setup-python/compare/v6...v7)

  ---
  updated-dependencies:
  - dependency-name: actions/setup-python
    dependency-version: '7'
    dependency-type: direct:production
    update-type: version-update:semver-major
  ...


## 1.0.3 (2026-07-21)

### Build

* Bump ghcr.io/devcontainers/features/docker-in-docker. [dependabot[bot]]

  Bumps ghcr.io/devcontainers/features/docker-in-docker from 3.1.0 to 4.0.0.

  ---
  updated-dependencies:
  - dependency-name: ghcr.io/devcontainers/features/docker-in-docker
    dependency-version: 4.0.0
    dependency-type: direct:production
    update-type: version-update:semver-major
  ...


## 1.0.2 (2026-06-29)

### Fix

* Update the version of the Git Flow workflow. [Ben Dalling]

### Build

* Bump actions/checkout from 6 to 7. [dependabot[bot]]

  Bumps [actions/checkout](https://github.com/actions/checkout) from 6 to 7.
  - [Release notes](https://github.com/actions/checkout/releases)
  - [Changelog](https://github.com/actions/checkout/blob/main/CHANGELOG.md)
  - [Commits](https://github.com/actions/checkout/compare/v6...v7)

  ---
  updated-dependencies:
  - dependency-name: actions/checkout
    dependency-version: '7'
    dependency-type: direct:production
    update-type: version-update:semver-major
  ...


## 1.0.1 (2026-06-03)

### Build

* Bump ghcr.io/devcontainers/features/docker-in-docker. [dependabot[bot]]

  Bumps ghcr.io/devcontainers/features/docker-in-docker from 2.17.0 to 3.0.1.

  ---
  updated-dependencies:
  - dependency-name: ghcr.io/devcontainers/features/docker-in-docker
    dependency-version: 3.0.1
    dependency-type: direct:production
    update-type: version-update:semver-major
  ...


## 1.0.0 (2026-05-14)

### Fix

* CVE-2026-44432 no longer on the image. [Ben Dalling]


## 0.1.0 (2026-04-22)

### Features

* Minimum viable product. [Ben Dalling]

### Fix

* Correct excessive logging. [Ben Dalling]

* Correct behaviour if change log is not present. [Ben Dalling]

### Build

* Bump aquasecurity/trivy-action from 0.35.0 to 0.36.0. [dependabot[bot]]

  Bumps [aquasecurity/trivy-action](https://github.com/aquasecurity/trivy-action) from 0.35.0 to 0.36.0.
  - [Release notes](https://github.com/aquasecurity/trivy-action/releases)
  - [Commits](https://github.com/aquasecurity/trivy-action/compare/0.35.0...v0.36.0)

  ---
  updated-dependencies:
  - dependency-name: aquasecurity/trivy-action
    dependency-version: 0.36.0
    dependency-type: direct:production
    update-type: version-update:semver-minor
  ...


