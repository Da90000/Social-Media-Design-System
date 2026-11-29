# BD Fraud Checker — revised concepts and art direction

**Status:** proposed revision after the user rejected the [first prompt](bd-fraud-checker.md) for low design quality. No image has been rendered or visually approved for this revision. Creative review of the concept and instructions is not a passed review of a finished design.

**Working premise:** the app lets merchants retrieve courier delivery history through a customer's phone number. Current capability, coverage and behavior remain unverified. Capability-dependent copy must be checked before campaign publication. The illustration represents context for a merchant's decision; it does not predict a delivery or establish that a returned parcel proves fraud.

## What changes

The original treated information as an unfolding paper strip. The revision makes the actual lookup identifier do the conceptual work, and specifies a visible material contradiction: a number that appears flat has a substantial physical history behind it. Material construction, camera position and light all serve that one relationship.

The creative hypothesis is that a merchant sees a new order as a fresh opportunity, while relevant earlier delivery context may be associated with its phone number. This is a proposed audience tension, not a research finding.

## Three directions

| Direction | Exact visual mechanism | Copy direction | Judgment and limitation |
|---|---|---|---|
| **The number has depth — recommended** | Clean numeral faces appear ordinary from the front; the oblique view reveals thick sides built from compressed courier paper, label fragments and corrugated parcel board. A small new parcel establishes the next dispatch. | নম্বরটা দেখেছেন। / ইতিহাসটা? | Most directly connected to the proposed lookup input. Paper layers must read as a coherent archive, with enough contrast to survive feed size. |
| **The boomerang parcel** | One carefully made, sealed courier package has the recognizable swept shape of a boomerang; its ordinary tape, corrugation and label make it feel manufactured. No flight trail or second metaphor. | সব যাত্রা / বিক্রিতে শেষ হয় না। | Strong return/consequence silhouette, but less specific to a lookup app and potentially mistaken for a returns service. Supporting copy must establish checking history. |
| **A new parcel with an old shadow** | A pristine outgoing parcel casts a return-arrow-shaped shadow across the dispatch surface. Masked phone label and short copy connect the fresh appearance to earlier delivery context. | অর্ডার নতুন। / ইতিহাসও কি? | A quick second reading, but shadow transformations are familiar advertising territory and can imply a predicted return. Avoid accusatory presentation. |

These are alternatives, not elements to combine. Use one visual mechanism per execution. The recommended direction receives the complete production brief below.

## Recommended construction

**First read:** a striking masked phone number, treated as a large physical object.

**Second read:** its deep sides contain the material traces of earlier parcel journeys. The number appears shallow until the camera angle exposes its depth.

**Product connection:** the identifier is the route into previous delivery context. The new parcel provides the merchant's current decision, while the number carries the past.

**Intended response:** curiosity followed by understanding of why a history check could be useful. No measured viewer response is claimed.

### Hero image prompt

Generate the image foundation separately from the Bengali headline and official logo so their scale, glyphs and placement can be controlled in layout.

```text
Create a constructed-object advertising photograph for a Bangladesh merchant app, portrait 4:5, 2160 × 2700 px.

The hero is one large physical masked phone number, “01XXX XXXXXX”. Its clean, warm-white front faces look like ordinary solid typography. The three-quarter view reveals an unexpected construction: each character has deep sides made from compressed layers of courier paperwork, shipping-label fragments and corrugated parcel board. The number itself contains its history.

Keep the silhouette precise and the paper layers densely aligned within the character contours. Make several broad strata readable at small size, with finer paper edges visible on closer inspection. Use occasional restrained cyan printing and amber return-arrow fragments inside the layers; leave incidental lettering unreadable.

Run the number diagonally through the lower two-thirds, from large foreground “01” at the left toward smaller masked characters receding to the right. Keep the entire number inside the frame. Show enough side depth for the material reveal to be obvious. Place one newly sealed rectangular courier parcel in the lower foreground, about 15 percent of the frame width. Its silhouette must remain recognizable at feed size; keep it secondary through placement and softer lighting.

Use a seamless dark petrol-teal background and a matte dispatch surface. A broad warm key from the upper left skims the paper edges; a narrow cool edge light separates the object from the background. Retain detailed shadow texture and believable contact shadows. Give the front faces a matte paper finish, with restrained differences between kraft, white stock and worn adhesive.

Keep the upper quarter quiet and dark for a headline. Create a composed, substantial object with tactile detail and clear negative space.

Exclude scrap heaps, loose paper clouds, miniature workers, floating interface cards, shields, locks, warning badges and extra parcels. Do not make plastic or metallic characters. No customer records, actual courier logos, readable transaction details, statistics or fraud verdicts. No headline, button, logo or decorative text in this image foundation.
```

### Exact copy and layout

At final output size **1080 × 1350 px**, use a **72 px outer margin**. The suggested sizes below are starting values; adjust for the actual Bengali typeface and rendered image.

- Official Soppiya logo: small, supplied asset, top left. Preserve its actual colors and proportions. If the available mark has unsuitable contrast, use an approved alternate or a quiet contrasting holding area.
- Headline: upper left, below the logo, two lines. Use a Bengali sans serif with substantial weight and open counters; approximately 64–72 px with deliberate line spacing. Keep it independent of the hero's silhouette.
- Supporting copy: approximately 26–30 px, one compact block below the headline or above the footer as the actual image permits.
- Bottom row: **BD Fraud Checker** on the left, a restrained **ইতিহাস দেখুন** action on the right. Keep the app name and action on one baseline where possible; no large generic button competing with the image.
- Background and text contrast must be checked on the actual composition. Petrol teal is a proposed scene color, not a newly asserted official Soppiya brand color.

```text
Headline:
নম্বরটা দেখেছেন।
ইতিহাসটা?

Supporting line:
পাঠানোর আগে কুরিয়ার ডেলিভারির ইতিহাস দেখুন।

App name:
BD Fraud Checker

CTA:
ইতিহাস দেখুন
```

## Pre-mortem and acceptance

- **Paper-waste reading:** the numeral structure must remain crisp and coherent; avoid random scraps and a visibly recycled-product sales tone. Keep only a few courier-specific fragments and the new parcel as context.
- **Courier context disappears:** the new parcel must remain recognizable at 270 px wide. Reduce its contrast and supporting prominence before making it too small to identify.
- **Thin, unreadable number:** the leading characters should dominate, but the complete masked identifier must fit. If the perspective destroys legibility, reduce foreshortening instead of adding type or cards around it.
- **Layers disappear at feed size:** test at 270 px wide. Broad strata and the bright-face/darker-side difference should carry the second reading before tiny printing does.
- **Mask string becomes visual noise:** keep one consistent type construction and the two familiar number groups. Count the characters in the actual output: “01XXX XXXXXX” has eleven characters excluding the space.
- **Wrong temporal implication:** depict paper traces as past context. Do not add a future path, guaranteed success/return arrow, risk score or automatic accept/reject action.
- **Brand or copy drift:** preserve the approved logo and typeset the exact Bengali separately. Inspect actual glyphs, contrast, safe margins and final export size.

The image must pass both an overall composition review and an enlarged material/copy review before being described as finished. Prompt lint and concept discussion cannot establish that a generated result looks good.

## Iteration record

- **v1:** unfolding shipping-label ribbon. Rejected by the user for low design quality.
- **v2:** three revised directions, with “the number has depth” developed. Proposed; awaiting an actual render and user feedback.

Use the [review checklist](../../docs/review-checklist.md) against the resulting artwork. Keep further revisions as dated iterations so rejected approaches do not silently become the default again.
