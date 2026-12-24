### TL;DR

- Inventory img attributes in returned HTML, preserving the page URL and source line for each occurrence.
- Separate an absent alt attribute from an empty value, whitespace and nonempty text.
- Keep duplicate attributes and unavailable page observations visible as review work.
- Use the report to organize inspection; image purpose, text quality and accessibility conformance require human judgment.

An empty alt attribute and a missing alt attribute can look identical in a spreadsheet after careless normalization. They have different meanings in the markup. Keeping both the presence flag and the observed value gives a reviewer enough information to investigate the image in context.

This repository records image occurrences rather than downloading image assets. Its local pipeline reads a small set of saved HTML observations, classifies the alt attribute shape and writes JSON, CSV and a Markdown review list.

The optional collector obtains HTML through the [Nstdata Crawl Python SDK](https://docs.nstdata.io/docs/sdks/python/overview). Classification is performed by the project code. The Field Guide and Settings pages included with the repository are original fictional markup fixtures.

## Read the six-image example first

The offline example deliberately mixes several attribute states across two accepted pages.

Run the demo from the repository root with Python 3.10 or later:

```bash
python3 alt_audit.py demo --out runs/demo
```

Its observed result is:

```text
{"image_statuses": {"ambiguous_attributes_review": 1, "empty_review": 1, "missing": 1, "text_present": 2, "whitespace_review": 1}, "images": 6, "page_statuses": {"images_observed": 2, "not_checked": 1}}
Report: runs/demo/report.md
```

The gallery contains a missing alt attribute, an empty value, meaningful-looking sample text and whitespace. The settings page contains another nonempty value and a deliberately repeated alt attribute. A third observation represents an unsuccessful page request.

Open the committed [review list](examples/demo/report.md), [image CSV](examples/demo/images.csv) and [complete JSON report](examples/demo/report.json). The JSON keeps page coverage separate from image counts. A failed page therefore cannot be mistaken for a successfully inspected page containing no images.

The image URLs in the fictional markup are sample strings. No corresponding image asset needs to be fetched to inspect the attribute states.

## Preserve the distinction between missing and empty

The parser records both `alt_present` and `alt` before assigning a review category.

An img with no alt attribute receives `missing`. A present but empty or valueless attribute receives `empty_review`. Text made entirely of whitespace receives `whitespace_review`, and a nonempty string receives `text_present`.

The [WAI guidance on decorative images](https://www.w3.org/WAI/tutorials/images/decorative/) explains why an empty alternative can be appropriate. Whether an image is decorative depends on its role in the page. The tool does not decide that role from a filename, a blank string or an ARIA attribute.

A nonempty value is also not an approval of its quality. Text can be inaccurate, repetitive or unhelpful while still being present. Keep `text_present` as an inventory observation, then evaluate the wording against the image and its purpose.

## Keep page and image evidence distinct

Every image occurrence carries the source page URL, page number, collection time and one-based HTML line.

The record also preserves literal `src`, `srcset`, `data-src`, role and aria-hidden values when supplied. Those strings help identify the relevant template and markup. They are not a resolved currentSrc value or evidence that the browser downloaded that image.

The [HTML img reference](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/img) describes the element and its attributes. This inventory works on supplied HTML, not a computed accessibility tree. It does not determine CSS visibility, inspect shadow DOM or resolve responsive-image choices.

The scanner counts img tags present in the returned input, including markup that may be hidden or inside a template. CSS backgrounds, inline SVG and images represented through other mechanisms are outside this small tool's scope. Name those limits when sharing a report so a count is not mistaken for a complete visual inventory.

## Admit observations conservatively

The manifest records whether each page body is suitable for local inspection.

A page is accepted only when its task status is `completed`, success is explicitly true, target HTTP status is known 2xx, truncation is explicitly false and the body is nonempty UTF-8. Unknown truncation remains unknown and produces `not_checked`.

The tool accepts one to ten explicit observations and caps each document at 2 MiB. The [fixture manifest](fixtures/manifest.json) demonstrates the format. Paths must remain inside the manifest directory, which keeps a moved capture self-contained.

These rules do not establish visual completeness. They only define the observation inputs the local inventory will examine. Review a page in its intended browser state when dynamic content, lazy loading or interactive controls change which images appear.

## Collect HTML after validating the local workflow

Online collection needs a Python environment, the pinned SDK, authorized Crawl access and available credits.

The offline workflow and tests were executed. The real installed SDK was also checked against an original loopback HTTP response and content-reference read. A service capture with valid production credentials was not executed for this article.

Install the dependency on macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Replace [urls.txt](urls.txt) with up to ten distinct public page URLs you maintain or may collect. Export `NSTDATA_API_TOKEN` in the same terminal; a `.env` file alone is not loaded.

The following request calls the live service and uses credits. Its authenticated path is unverified; start with one approved page, then inspect its manifest and saved HTML:

```bash
python capture.py --urls urls.txt --out captures/first
python alt_audit.py audit --manifest captures/first/manifest.json --out runs/first
```

The collector requests HTML with main-content filtering disabled, so page regions outside an article can remain available. It does not guarantee that every browser state or image has been represented. Choose suitable readiness settings in a separately reviewed collector adaptation if your page needs additional interaction.

The [SDK usage guide](https://github.com/nstdata-ai/crawl-py/blob/main/docs/guide.md) explains how inline content and storage references are read. The script reads its body before closing the client, saves collection outcomes and leaves final acceptance to the analyzer. It does not automatically resubmit an uncertain request.

## Turn an attribute inventory into review work

The Markdown view prioritizes finding an occurrence, while JSON retains the underlying evidence.

Duplicate alt, src or srcset attributes produce `ambiguous_attributes_review`. The parser retains the first observed value and marks the ambiguity instead of silently treating the last value as authoritative. Check the original markup and browser behavior before repairing a shared component.

The CSV applies a limited apostrophe prefix to common formula-like display values. Use JSON for programmatic work requiring the original strings, and import untrusted CSV as text. Spreadsheet behavior can vary after editing and saving.

Run checks after changing extraction or classification:

```bash
python -m unittest discover -s tests -v
```

Install the SDK to include actual transport tests. Those tests need permission to bind a loopback port, use a fictional token and do not contact the service.

The demo returns `0` after producing its deliberate findings. A normal audit returns `2` when review categories or unchecked pages remain. Empty alt is included in review work because context is necessary, not because the tool has decided it is an error.

Use a fresh output directory for every run. Keep the report with its input manifest and HTML, then review page context and intended image purpose before changing alternative text.

## FAQ

**Q: Is an empty alt attribute always wrong?**

No. Decorative images can appropriately use an empty alt value. The report preserves that state for contextual review.

**Q: Does text_present mean the alternative text is good?**

No. It means a nonempty string exists. Accuracy, usefulness and redundancy require separate judgment.

**Q: Does the tool download images or identify their contents?**

No. It inventories img markup and recorded attributes. It does not classify image pixels.

**Q: Can the demo run without a service account?**

Yes. The offline parser uses the standard library. Only capture and the SDK transport checks require the dependency.

**Q: Why is a page with no accepted HTML not_checked?**

Its image markup could not be inspected under the project's acceptance rules. The result preserves that gap.

**Q: Can this report certify accessibility conformance?**

No. It covers a narrow set of img attribute observations, not a complete accessibility evaluation or conformance determination.
