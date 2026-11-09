"""Sphinx configuration for the st_minecraft documentation."""

import st_minecraft

project: str = "st_minecraft"
author: str = "Chris Geron, Adrian Oeyen & sk stiftung jugend und medien der Sparkasse KölnBonn"
copyright: str = f"2025, {author}"
release: str = st_minecraft.__version__
version: str = ".".join(release.split(".")[:2])

extensions: list[str] = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "myst_parser",
]

source_suffix: dict[str, str] = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

exclude_patterns: list[str] = ["_build"]

# autodoc
autodoc_member_order: str = "bysource"
autodoc_typehints: str = "description"
autodoc_default_options: dict[str, bool | str] = {
    "members": True,
    "show-inheritance": True,
    "exclude-members": "model_config",
}

# napoleon (google style docstrings)
napoleon_google_docstring: bool = True
napoleon_numpy_docstring: bool = False

# myst
myst_heading_anchors: int = 3
suppress_warnings: list[str] = ["myst.header"]

# html
html_theme: str = "sphinx_rtd_theme"
html_title: str = f"{project} {release}"
