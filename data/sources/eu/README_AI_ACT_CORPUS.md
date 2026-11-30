# TECREG — AI Act corpus (3 legal texts × EN/FR × XHTML/PDF)

**RAG extraction inputs: the six official XHTML files below.**
The six PDFs are reading/reference copies; any locally generated PDFs are **not official PDF renditions**.
The consolidation is a reading aid; authentic legislation is in the Official Journal.
The presence of source files does not establish that the RAG index has been built.

## Canonical XHTML source corpus (6 files)

- [`corpus/REG-001_AI_Act_EN_consolidated_2026-07-27.html`](corpus/REG-001_AI_Act_EN_consolidated_2026-07-27.html) — SHA-256 `5e7719f77e8a606b257dc25958ee3222c4383300a5a34270a5b850a2ce8b8715` · [official CELLAR](https://publications.europa.eu/resource/cellar/b1730fb2-8f1c-11f1-9262-01aa75ed71a1.0001.03/DOC_1)
- [`corpus/REG-001_AI_Act_FR_consolidated_2026-07-27.html`](corpus/REG-001_AI_Act_FR_consolidated_2026-07-27.html) — SHA-256 `248c47ff5dd6583d98711347541047e7a2b83d5122174312558a8a17d90b81f8` · [official CELLAR](https://publications.europa.eu/resource/cellar/b1730fb2-8f1c-11f1-9262-01aa75ed71a1.0011.02/DOC_1)
- [`corpus/REG-001_AI_Act_2024-1689_EN_OJ.html`](corpus/REG-001_AI_Act_2024-1689_EN_OJ.html) — SHA-256 `8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a` · [official CELLAR](https://publications.europa.eu/resource/cellar/dc8116a1-3fe6-11ef-865a-01aa75ed71a1.0006.03/DOC_1)
- [`corpus/REG-001_AI_Act_2024-1689_FR_OJ.html`](corpus/REG-001_AI_Act_2024-1689_FR_OJ.html) — SHA-256 `d8b1a7775f597dc8d49a2bdc91af0dca3bc12ac558b97504685f9534660bb44e` · [official CELLAR](https://publications.europa.eu/resource/cellar/dc8116a1-3fe6-11ef-865a-01aa75ed71a1.0009.03/DOC_1)
- [`corpus/REG-001A_AI_Act_Amendment_2026-1744_EN_OJ.html`](corpus/REG-001A_AI_Act_Amendment_2026-1744_EN_OJ.html) — SHA-256 `9d754652b867722807e4219c85912ce354233e58a1b4eb8c7752b4d1922993db` · [official CELLAR](https://publications.europa.eu/resource/cellar/b459c07f-86fb-11f1-bf5e-01aa75ed71a1.0006.03/DOC_1)
- [`corpus/REG-001A_AI_Act_Amendment_2026-1744_FR_OJ.html`](corpus/REG-001A_AI_Act_Amendment_2026-1744_FR_OJ.html) — SHA-256 `9f4fcd8d6f274684d5c0fe0309fc020bcda60190dac6f074f676a3352ff442ad` · [official CELLAR](https://publications.europa.eu/resource/cellar/b459c07f-86fb-11f1-bf5e-01aa75ed71a1.0009.03/DOC_1)

## PDF reference/reading copies (6 files)

- [`corpus/REG-001_AI_Act_EN_consolidated_2026-07-27.pdf`](corpus/REG-001_AI_Act_EN_consolidated_2026-07-27.pdf) — SHA-256 `1ccd38d1c78482cf2053b70110115adcc5080700acc8bd7bead8cb3579143ccf` — Existing PDF in TECREG (provenance not changed) · [underlying source](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:02024R1689-20260727)
- [`corpus/REG-001_AI_Act_FR_consolidated_2026-07-27.pdf`](corpus/REG-001_AI_Act_FR_consolidated_2026-07-27.pdf) — SHA-256 `8879525a3df3b20b4c6b50e7864b88e48b940a4e041f5a99419b2355fb0f9f09` — Official CELLAR PDF, CELEX content-negotiation · [underlying source](http://publications.europa.eu/resource/cellar/b1730fb2-8f1c-11f1-9262-01aa75ed71a1.0011.03/DOC_1)
- [`corpus/REG-001_AI_Act_2024-1689_EN_OJ.pdf`](corpus/REG-001_AI_Act_2024-1689_EN_OJ.pdf) — SHA-256 `bba630444b3278e881066774002a1d7824308934f49ccfa203e65be43692f55e` — Existing PDF in TECREG (provenance not changed) · [underlying source](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32024R1689)
- [`corpus/REG-001_AI_Act_2024-1689_FR_OJ.pdf`](corpus/REG-001_AI_Act_2024-1689_FR_OJ.pdf) — SHA-256 `c51f87b9ca120c1a9fbd706991f00eb8ef891d2960c3bc2bd46c046c312350eb` — Official CELLAR PDF, CELEX content-negotiation · [underlying source](http://publications.europa.eu/resource/cellar/dc8116a1-3fe6-11ef-865a-01aa75ed71a1.0009.01/DOC_1)
- [`corpus/REG-001A_AI_Act_Amendment_2026-1744_EN_OJ.pdf`](corpus/REG-001A_AI_Act_Amendment_2026-1744_EN_OJ.pdf) — SHA-256 `0bea4d808256b08275777949ba9cb3c70b7d02e4ebb3ac9b205671b1f552d386` — Official CELLAR PDF, CELEX content-negotiation · [underlying source](http://publications.europa.eu/resource/cellar/b459c07f-86fb-11f1-bf5e-01aa75ed71a1.0006.01/DOC_1)
- [`corpus/REG-001A_AI_Act_Amendment_2026-1744_FR_OJ.pdf`](corpus/REG-001A_AI_Act_Amendment_2026-1744_FR_OJ.pdf) — SHA-256 `60122c171a5df13c892c8ce9e7aca1751823bb6a1190e6047d3f36d16c3f28e8` — Official CELLAR PDF, CELEX content-negotiation · [underlying source](http://publications.europa.eu/resource/cellar/b459c07f-86fb-11f1-bf5e-01aa75ed71a1.0009.01/DOC_1)

The 12 corpus files are stored together in [`corpus/`](corpus/). Git access on the Z4 workstation uses SSH (`git@github.com:Mircea11/tecreg.git`).
