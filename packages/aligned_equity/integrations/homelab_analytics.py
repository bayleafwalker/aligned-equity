"""Import-safe homelab-analytics registry hooks.

The initialization baseline deliberately registers no executable extensions or
publications. Publication metadata can be exposed to a duck-typed registry
without making homelab-analytics a core package dependency.
"""

from __future__ import annotations

from collections.abc import Iterator

from aligned_equity.hla_publications import HLA_PUBLICATION_METADATA, PublicationMetadata


def register_extensions(registry: object) -> None:
    register_publication_metadata(registry)


def register_pipeline_registries(**registries: object) -> None:
    _ = registries


def register_functions(registry: object) -> None:
    _ = registry


def register_capability_packs(registry: object) -> None:
    _ = registry


def iter_publication_metadata() -> Iterator[tuple[str, PublicationMetadata]]:
    yield from HLA_PUBLICATION_METADATA.items()


def register_publication_metadata(registry: object) -> None:
    register = getattr(registry, "register_publication_metadata", None)
    if not callable(register):
        return

    for publication_key, metadata in iter_publication_metadata():
        register(publication_key, metadata)
