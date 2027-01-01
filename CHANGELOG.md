## Unreleased

## 1.8.0 - 2027-01-01

### Added
- `gvdot.markup.with_line_breaks()` for conveniently building multi-line
  labels.

### Changed
- Updated the SQLite schema diagrammer example to be consistent with the
  `light` theme of [sqlitesd](https://github.com/escreven/sqlitesd).

### Fixed
- Backslashes are now consistently escaped.

## 1.7.0 - 2026-12-30

#### Added
- `force_ascii_svg_show()` works around a GitHub notebook rendering bug by
  causing `Dot.show()` to replace non-ASCII characters in SVG it displays with
  XML character references.

#### Fixed
- `Dot.show()` now displays images as SVG when extended `format` forms such as
  `svg:cairo` or `svg_inline` are specified.

## 1.6.2 - 2026-12-18

#### Changed
- `Dot.save()` now infers a requested format from any file extension.
  Previously it only inferred the most common and widely supported formats.

## 1.6.1 - 2026-12-15

#### Added
- `probe()` now accepts an optional `filename` argument from which it attempts
  to infer a target format in the same way `Dot.save()` does.

#### Changed
- Extended the sample `registration.sqlite` database used for the schema
  diagrammer example, and switched to using the `dot` layout engine.
- `markup.Font` element attribute `point_size` is now an `int` instead of a
  `float`. Graphviz truncates `point_size`, so accepting a `float` value is
  misleading.

#### Fixed
- The SQLite schema diagrammer example now handles schemas that have temporary
  tables and indexes obscuring main tables and indexes, and also rejects
  dangling foreign key references permitted by SQLite.

## [1.6.0] - 2026-11-23

#### Added
- Function `probe()` allows applications to determine if a required Graphviz
  program is available and supports the layout engine and output format
  required.  If the answer is negative, `probe()` raises a new descriptive
  exception `ProbeException`.
- Option `-showscripts` to `test/main.py` prints mock Graphviz program scripts
  used for testing.

#### Changed
- The document example generator makes most image backgrounds transparent.
- `InvocationException` diagnoses the issue and provides more informative
  messages.

#### Fixed
- A ``directory`` keyword value of ``"."`` now correctly causes ``program``
  to be interpreted as a path relative to ``.``.

## [1.5.0] - 2026-11-15

#### Added
- Module `gvdot.markup` defining several `Markup` subclasses making it easy to
  build Graphviz HTML strings.
- A [SQLite Schema
  Diagrammer](https://github.com/escreven/gvdot/blob/main/examples/sqlite-schema.ipynb)
  example using `gvdot.markup`.
- Option `-exclude` to `test/main.py` which avoids running tests with names
  matching the given pattern.
- Option `-showoutput` to `test/main.py` which displays test output even when
  tests succeed.
- Release candidate support in `op.sh` and `verify-pypi.yml`.

#### Changed
- Class `Markup` is no longer implemented as a dataclass and can now be
  subclassed to provide specialized markup generators.  As part of this change,
  property `Markup.markup` is now read-only and the string representation of a
  `Markup` instance is its HTML text.
- The base `Markup` class initializer raises a `ValueError` if its argument is
  not a `str`.
- The document example generator no longer includes whitespace on otherwise
  empty code lines.
- The backgrounds of images used in documentation are now transparent.
- `sphinx-design` extension cards are used instead of a simple TOC on the
  examples index page; similar cards are used on the overall index page.

## [1.4.0] - 2026-10-31

#### Added
- Multiple roles can now be assigned to nodes, edges, and graphs.
- Type `AttrSpec` which describes attribute values.  `AttrSpec` includes both
  the previously allowed `ID` and `None` types plus tuples of `ID` and
  `Ellipsis` values; the tuple forms support assigning multiple roles.
- `op.sh` actions `check-pypi` and `check-testpypi` install and test a
  specified gvdot version from PyPI or TestPyPI in virtual environments they
  create. Action `clean-venv` removes those environments.

#### Changed
- The test harness Graphviz install probe timeout is now 60 seconds, hopefully
  avoiding Windows runner timeouts.

## [1.3.1] - 2026-10-27

#### Changed
- The test harness probes the Graphviz installation before running tests.
- The first cells of the example notebooks probe the Graphviz installation.
- The Installation section of the doc plus `test/` and `examples/` READMEs have
  been updated to note the requirement to install `libgvplugin-neato-layout8`
  on Ubuntu 26.04 and later.

#### Fixed
- Included `ID` and `CompassPoint` descriptions in the Reference section of the
  doc.  This was broken by the move to a multi-module package.
- The Graphviz [install
  action](https://github.com/escreven/gvdot/blob/main/.github/actions/install-graphviz/action.yml)
  now installs `libgvplugin-neato-layout8` on Ubuntu. `apt-get install
  graphviz` on the most recent Ubuntu runner no longer installs the neato
  layout engine on its own.

## [1.3.0] - 2026-10-27

#### Added
- Function `impose_order()` which can improve the layout of undirected graphs
  rendered by program `dot`.
- `op.sh` now accepts a python interpreter specification option
  (`--python=PYTHON`).
- Custom style for the doc `:program:` role.

#### Changed
- Improved test harness DOT language analysis for testing impose_order().
- Restructured package from a single module to multiple files.

#### Fixed
- Catch `Exception` instead of `BaseException` in the test harness.
- Theme graph and default attributes now inherited correctly if an
  application subclasses `Dot`.
- Description of default attribute inheritance for node `b` in the Discussion
  &Gt; Subgraphs section of the doc.

## [1.2.5] - 2026-10-08

#### Changed
- IPython kernel warnings during testing are suppressed.
- Verify PyPI workflow tests oldest dependencies as well as latest.
- Verify PyPI workflow uses canary jobs

#### Fixed
- Extraneous op.sh command line arguments are disallowed.
- Dependency Watch workflow now tests Python 3.15
- Underscore escaped `role_` attributes are no longer equivalent to `role`.

## [1.2.4] - 2026-09-16

#### Added
- Python 3.15 support.

#### Changed
- [Coverage](https://coverage.readthedocs.io/en/7.16.1/) option ``--branch`` is
  now used for the `op.sh` coverage reports and GitHub workflows, strengthening
  code coverage assurance.

## [1.2.3] - 2026-09-04

#### Added
- Type `CompassPoint` for the values allowed as the last component of a DOT
  language port specification.

## [1.2.2] - 2026-03-10

#### Added
- Methods `to_svg()`, `save()`, and `show()` accept path-like `program`
  argument values.

#### Fixed
- Non-lowercase forms of DOT reserved words such as `Graph` or `STRICT` are
  quoted.
- Attribute names are quoted when required.

## [1.2.1] - 2026-02-20

#### Changed
- Documentation updates.

## [1.2.0] - 2026-02-17

#### Added
- Added class `Nonce`.  Nonces are placeholders that class `Dot` resolves to
  unique DOT language IDs when generating DOT language representations.
  Applications can use Nonces to create identifiers that do not conflict with
  each other or with identifiers derived from input values.

#### Changed
- Type union `ID` now includes `Nonce`.
- Examples updated to use `Nonce`.

## [1.1.0] - 2026-02-13

#### Added
- Class `Dot` now has a base class `Block` which implements most of `Dot`'s DOT
  language building methods, but not role definition, theme assignment,
  rendering, or conversion to DOT language text.

#### Changed
- Methods `subgraph()` and `subgraph_define()` now return `Block` instances
  instead of `Dot` instances.  This change enforces through types what were
  previously runtime facts: the objects returned by `subgraph()` and
  `subgraph_define()` could not have themes assigned, and could not be usefully
  copied, rendered, or converted to DOT language text.

## [1.0.0] - 2026-02-11

#### Changed
- `save()` no longer infers the TIFF format from the filename.  Older versions
  of Graphviz do not support TIFF.  Applications can still specify 'tiff' and
  any other format explicitly.

## [0.9.2] - 2026-02-09

#### Added
- `dpi`, `size`, and `ratio` are now arguments to all render methods.
- `ProcessException` and `TimeoutException` raised by render methods.  These
  exceptions are similar to the `subprocess` module `CalledProcessError` and
  `TimeoutExpired` exceptions but they guarantee the `stderr` text is a string.
- `ShowException` raised by `show()` as a catch-all sanitized exception.
- Render method `program` arguments can now be `PathLike` objects.

#### Changed
- Themes are now dynamic.  Instead of merging attribute assignments when
  `use_theme()` is called, themes are resolved at render time without affecting
  the Dot object.
- Moved narrative docstring text from class Dot to Overview section of doc.
- Significantly revised docstrings throughout.
- Switched to using term "establish" instead of "specify" for first assignment
  to default and graph attributes; "specify" is too common.
- Harmonized the parameters of `to_rendered`, `to_svg`, and `show`
- All render methods now call `to_rendered` to do the real work.
- Render methods throw `ProcessException` and `TimeoutException` instead of the
  similar `subprocess` exceptions.
- The "show source" capability of `show()` is now separated out as
  `show_source()`.
- Method `show()` now catches Graphviz program execution related exceptions and
  displays HTML via `Markdown` objects describing the issue, then raises a
  sanitized `ShowException`.

#### Fixed
- Clarified that amending endpoint order for non-multigraphs is supported;
  fixed error in endpoint order amending.
- `role` argument to `node_role()` type corrected to `str`.

#### Removed
- Ability to specify arbitrary -G, -N, -E command line attributes.  The most
  useful, and perhaps only useful capability enabled by these is to set output
  resolution, size, and aspect ratio, and these were added as direct
  parameters.

## [0.9.1] - 2026-02-03

First release.
