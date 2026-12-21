# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.4.0] - 2026-12-21

### Added

- Add `-P`/`--project` to generate a `_CoqProject` file alongside the certificates.

### Changed

- Update all four certificate templates for Prosa v0.7, Rocq 9.2, and MathComp 2.6.
- Use `rocq compile`, `rocq check`, and `rocq makefile` throughout POET.
- Rename the timing fields in `stats.yaml` to `rocq_compile_time` and `rocq_check_time` per task, and `total_rocq_compile_time` and `total_rocq_check_time` for the whole run.
- Accept relative paths with `-p`/`--prosa`, including paths with spaces in generated projects.

### Fixed

- Include the Rocq templates and license in the wheel and source distribution.
- Require Python 3.12 or later to match the use of `typing.override`.

## [0.3.0] - 2026-01-15

### Changed

- Adopt [pyRTA](https://gitlab.mpi-sws.org/RT-PROOFS/pyRTA) for the computation of response-time bounds. 
- Switch to [pydantic](https://docs.pydantic.dev/latest/) for YAML parsing and validation.
- Refactor virtually all of the codebase, except for the certificate generation code.
- Consistently use type annotations everywhere. 

## [0.2.0] - 2026-01-10

### Changed

- Update POET to work with PROSA v0.6.

## [0.1.5] - 2023-04-01

### Changed

- Update POET to work with PROSA v0.5.

## [0.1.0] - 2022-11-11

Initial public release.
