# Known failures observed during manual inspection

These are qualitative observations from user-supplied prediction screenshots, not a complete quantitative benchmark.

| Example | Observed behavior |
| --- | --- |
| Metronidazole 400 mg | Ingredient box clipped the name; an administration instruction was also detected as an ingredient. |
| TUSSOLID box | Strength regions were found but multiple ingredient names were missed; ordinary text was mistaken for strength. |
| ATUSSIN | Brand detected as ingredient; only part of the composition was localized. |
| Flucona-Denk | Brand detected while the smaller fluconazole text was missed. |
| LEXIPAC | 250 mg detected; Cefalexin ingredient missed. |
| HYDROPAC | Both brand and hydrocortisone text detected; strength missed. |
| Betadine | Main povidone-iodine text missed; other label text detected. |
| TUSSOLID blister | Brand/instruction text produced ingredient detections, including a high-confidence false positive. |

Raising confidence alone cannot fix this: it can remove correct low-confidence strengths while retaining high-confidence errors. OCR filtering helps reject some nonchemical text but can also miss unfamiliar chemicals. Agreement between crop and full-image OCR is evidence, not independent verification.

No new training on these failure screenshots is claimed. If a failure image is used for further training, it must no longer be counted as an untouched test image.
