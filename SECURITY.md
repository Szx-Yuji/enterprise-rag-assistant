# Dependency security

Use Bun **1.4.2** at the repository root for the JavaScript workspace and uv
**0.11.28** with Python **3.14** for the backend. Commit `bun.lock` and `uv.lock`
with dependency changes. Use frozen installs; review release notes, lockfile
changes and compatibility before accepting upgrades.

```sh
bun --no-env-file install --frozen-lockfile --ignore-scripts
bun --no-env-file audit --json
uv export --frozen --all-groups --no-hashes --no-emit-workspace --no-annotate -o python-audit-requirements.txt
uv tool run --no-build pip-audit==2.10.1 --strict --no-deps --disable-pip -r python-audit-requirements.txt --format json
```

The export audits exact locked third-party versions without installing the
application or running package build hooks. The auditor itself installs from
wheels. The workspace constraints preserve patched transitive version floors.
Audit all dependencies, including development and build tools, before release.
CI retains the unfiltered Python and JavaScript reports as workflow artifacts.

Verification on 2026-10-21 passed all 58 backend tests against an isolated
PostgreSQL database, with email delivery mocked and external connections
blocked. Offline checks also covered PDF parsing/chunking, local Chroma
persistence/retrieval/deletion and isolation, and three RAG graph flows.
The frontend and complete application Docker image built successfully.

JavaScript dependency lifecycle scripts are disabled, with an empty
`trustedDependencies` list. Review a script's source before allowing it.
For Python installs, prefer wheels. The existing `emails` dependency requires
source-only `dkimpy==1.1.8`: its reviewed setuptools build reads the README and
copies package files, command entrypoints and man pages. Its PyPI source SHA-256
is `b5f60fb47bbf5d8d762f134bcea0c388eba6b498342a682a21f1686545094b77`.
Build only that reviewed source in isolation if a wheel is needed; this is not
blanket approval for other source builds or future dkimpy versions.

## Known advisories without a published fix

Reviewed on **2026-12-16**. The weekly workflow reports the exact findings
listed below as warnings when the scanner still has no fix for them. It fails
when it sees a new finding, a fix becomes available, or the scan fails without
a complete report. Pushes, pull requests, and manual runs enforce the raw audit
result. Review these findings again by **2027-01-16** or when either dependency
publishes a new release.

### ChromaDB 1.5.9

| GitHub advisory | PyPI identifier | Impact in Chroma server deployments |
| --- | --- | --- |
| [GHSA-f4j7-r4q5-qw2c](https://github.com/advisories/GHSA-f4j7-r4q5-qw2c) | PYSEC-2026-311 | Critical: model repository code execution through the collection creation HTTP endpoint |
| [GHSA-36p7-vc44-83pf](https://github.com/advisories/GHSA-36p7-vc44-83pf) | PYSEC-2026-3814 | Critical: model repository code execution through the collection update HTTP endpoint |
| [GHSA-2wm9-hf6c-p5cr](https://github.com/advisories/GHSA-2wm9-hf6c-p5cr) | PYSEC-2026-3813 | High: authenticated cross-tenant collection access |
| [GHSA-xph7-9rjv-w5fr](https://github.com/advisories/GHSA-xph7-9rjv-w5fr) | PYSEC-2026-3815 | High: SimpleRBACAuthorizationProvider ignores resource scope |

PyPI returns five records because PYSEC-2026-311 appears twice.

The current application constructs `Chroma` in
`backend/app/services/rag_service.py` with a local `persist_directory` and
explicit `OpenAIEmbeddings`. The locked LangChain wrapper selects
`chromadb.PersistentClient`, whose default implementation is local
`RustBindingsAPI`. The application generates collection names from UUIDs and
does not accept model repository configurations or `trust_remote_code`.
Compose and the backend entrypoint start the application API, without a Chroma
HTTP server. The Chroma server authentication and SimpleRBAC providers are not
configured in this deployment.

Reassess the exposure before adding a Chroma server, remote client, server
authorization provider, attacker-controlled model configuration, or an
environment override such as `CHROMA_API_IMPL`. Keep local configuration and
persisted files trusted.

### orjson 3.12.0

PyPI reports PYSEC-2026-4403, PYSEC-2026-4404, PYSEC-2026-4405, and
PYSEC-2026-4406 for this transitive dependency. PyPI also reports these entries
without a published fix for orjson 3.13.0 at the review date. The raw report
retains each finding for follow-up.
