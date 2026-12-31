# Changelog

All notable changes to `template_data_descriptor` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[calendar versioning](docs/guides/versioning-and-releases.md) for new development.

## [Unreleased]

## [2026.12.31] (planned)

### Changed

- Use the planned development version for the package and manuscript.
  Check the deposited citation, CodeMeta and Zenodo records against the
  original export before accepting their separate version.

### Fixed

- Report malformed primary keys as validation errors in descriptor reports and
  release manifests. Missing and empty key lists still produce a warning.

## [0.2.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.

### Earlier releases

## [0.1.0] - 2026-07-10

### Added

- Initial public release of the FAIR data descriptor template (previous published version).
