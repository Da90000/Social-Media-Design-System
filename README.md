# Social Media Design System

A reusable reference library and working method for concept-led social media design. It contains the analysis of 573 saved reference images, the original files, a searchable offline gallery, design principles, creative templates, and a Soppiya example prompt.

## Start here

1. Read [Design principles](docs/design-principles.md).
2. Follow the [Creative workflow](docs/creative-workflow.md) for a new brief.
3. Fill in the [Creative brief](templates/creative-brief.md), then adapt the [Design prompt template](templates/design-prompt.md).
4. Review the result with the [Review checklist](docs/review-checklist.md).
5. Study the [revised Soppiya BD Fraud Checker concepts](prompts/soppiya/bd-fraud-checker-v2.md). The original unfolding-label prompt is retained as a rejected iteration.

## The reference study

The [29 November 2026 study](studies/design-ref-2026-11-29/READ-ME-ANALYSIS.md) reviews **573 image files across 23 folders**. All files were inspected in 74 contact sheets; 63 selected files were also enlarged across the four detailed reviews. The collection includes **501 byte-distinct files**, along with repeated exports, campaign collages, prompts and assets. These are file counts, not counts of independent creative ideas.

![Six recurring design approaches](studies/design-ref-2026-11-29/key-examples.jpg)

The main rule: **make a precise promise visible through a meaningful action, object, material or relationship.** Keep the product essential to the idea, then check hierarchy, exact copy, brand fidelity and alternative interpretations.

| Resource | Contents |
|---|---|
| [Full findings](studies/design-ref-2026-11-29/READ-ME-ANALYSIS.md) | Collection-wide design thinking, psychology, limits and all-folder map |
| [Fashion, winter and sports](studies/design-ref-2026-11-29/fashion-winter-sport-analysis.md) | 171 files across five folders |
| [Culture and conceptual work](studies/design-ref-2026-11-29/culture-concept-analysis.md) | 107 files across eight folders |
| [Product advertising](studies/design-ref-2026-11-29/product-analysis.md) | 129 files across nine folders |
| [Conceptual posters / flyer-design](studies/design-ref-2026-11-29/flyer-analysis.md) | 166 files, each indexed |
| [Image observations](studies/design-ref-2026-11-29/image-observations.json) | A concept note and report source for every image ID |
| [Manifest](studies/design-ref-2026-11-29/manifest.json) | Original filenames, dimensions, file hashes, folder IDs and exact-duplicate groups |
| [Taste profile](studies/design-ref-2026-11-29/taste-profile.json) | Transferable rules, observations and constraints |
| [Original references](references/images) | All 573 source files, preserved byte-for-byte |

## Open the gallery

After cloning, open `studies/design-ref-2026-11-29/index.html` in a browser. The gallery includes all five reports, image and concept search, a folder filter, exact-copy filtering, original-file links and contact sheets. It works offline. GitHub's file viewer displays the HTML source; clone or download the repository to use the interactive version.

Alternatively, serve the repository locally:

```sh
python -m http.server 8000
```

Then open `http://localhost:8000/studies/design-ref-2026-11-29/`.

## Rebuild and validate

Python 3.10+ and Pillow are used to rebuild the gallery. The committed gallery and previews can be opened without installing dependencies.

```sh
python -m pip install -r requirements.txt
python studies/design-ref-2026-11-29/build_gallery.py
python scripts/validate_repository.py
```

The optional browser check uses Node.js 22+ and a local Chrome/Chromium installation:

```sh
node studies/design-ref-2026-11-29/verify_gallery.mjs
```

Use `CHROME_PATH` if browser discovery needs an explicit executable path. This repository contains source and a local gallery; no hosted site or GitHub Pages deployment is implied.

## Repository map

```text
docs/                       Reusable design principles, workflow and review criteria
templates/                  Brief and generation-prompt templates
prompts/soppiya/             Revised concepts and the rejected first iteration
references/images/          Original reference files in their original folders
studies/design-ref-2026-11-29/
  *.md                      Full written analysis and complete concept indexes
  *.json, *.csv             Portable structured evidence and inventory
  index.html                Offline report and searchable gallery
  thumbnails/               Shared previews for byte-identical files
  contact-sheets/           All 74 reviewed sheets
  build_gallery.py          Portable gallery builder
  verify_gallery.mjs        Optional browser verification
scripts/                    Repository integrity validation
```

## Evidence and reuse

Observations describe the artwork. Interpretations of intended meaning are not personality diagnoses or proof of audience response. Product claims, prices, identities and metrics shown inside reference artwork were not independently verified.

The Soppiya example is a proposed promotional design. Its phone-number/courier-history capability is an explicit working assumption, and no finished artwork or verified app interface is included. Use current approved logo assets when executing it.

Reference images retain their original creators' rights. This repository applies no blanket license to third-party artwork. See [Reference provenance and reuse](references/README.md). Private company strategy, credentials and unrelated working files are not part of this repository.
