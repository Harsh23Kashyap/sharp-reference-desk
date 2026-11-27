# Reference Desk UI review

Audited 28 November 2026 against UI-SPEC.md. Native Chrome interaction checks and independent clean-IAB screenshot/axe checks were used; no local headless browser automation. This is a local application audit. Hosted performance is reported separately after deployment.

| Pillar      | Score | Evidence and remaining finding                                                                                                                                                                                                    |
| ----------- | ----: | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Copywriting |   3/4 | Main result says inconclusive, reference choices are bounded and actions name their result. Technical captions still need close reading; methods are available on demand.                                                         |
| Visuals     |   3/4 | Distinct brass/ivory calibration desk, real cohort bars, measured error plot, primary interval, numerical waterfall and readable HTML values. The opening comparison emphasizes relative lengths; exact numbers are in the audit. |
| Color       |   4/4 | One brass accent and restrained neutral ramp; negative values also carry a minus sign and direction. Every checked primary/secondary text pair exceeds 4.5:1, with a minimum 5.376:1.                                             |
| Typography  |   3/4 | Self-hosted IBM Plex, tabular mono readouts, two weights; the responsive 18/24/48px exceptions and inherited utility text expand the stated type scale. Large text replaces dense graphics with accessible tables.                |
| Spacing     |   4/4 | Declared 4px spacing rhythm, consistent 44px controls,48/64px structural gaps, measured 390/768/1440 document widths. A phone header grid keeps the two utility actions together.                                                 |
| Experience  |   3/4 | Native controls, explicit disabled scope, actual export, search reset, keyboard focus, loading/error retry and source-edit restoration were observed. Spoken VoiceOver, print and every formatting submenu remain unverified.     |

Overall: 20/24. The scores are conservative judgments, not a claim of accessibility certification.

## Executed browser checks

- Chrome: all 20 measured seed buttons, all three budgets, exact/native/shared methods, all three reference populations, selected first/middle/last cases, search with no results and Reset returning focus to search.
- Changing to a subgroup selects exact and disables sampled methods with a visible explanation. The focal rank remains fixed. Minnesota changed Systems→Theory under the upper-half question while retaining rank 49.
- An actual audit JSON download was read from the named local download file and matched its saved institution/method/budget/seed attribution vector exactly.
- Native keyboard entry: Shift+Tab reached the skip link, Enter focused the audit section. Selecting a case restores focus to that case's reconstructed button; seed selection restores its button focus.
- Source→Styles loaded the 20,315-character owned stylesheet. A temporary 3px body outline appeared in computed app styling; Cancel restored the original. The stable #ui-page-styles selector avoids extension-injected styles. The downloaded HTML preserves that ID.
- Actual unavailable-data fixture displayed an error with Reload. After restoring the measured-data response, clicking Reload loaded all 48 cases and removed the loading status. Private fixture only; no experiment outcomes were changed.
- Replay/Pause/Resume operated on the finite SVG sequence. A paused snapshot retained partially completed opacity values. Offscreen/visibility pausing and reduced-motion handling are implemented in one WAAPI path. OS-level reduced-motion emulation was not separately exercised.
- Chrome and independent IAB checked 390px phone at 100/200% text, 768px tablet and 1440px desktop. Document widths matched the tested viewport widths. The source-editor header wrapped at 200%, with Back inside 390px; native dialog sizing, Content/Styles/Back/Cancel and restored text size were observed. Chrome rechecked the final SVG/ruler correction at an actual 390px viewport.

Screenshots were captured and read for desktop, tablet, phone and phone200% source editor under ignored website/qa/screenshots/. Some independent screenshots precede the final small header/focus/chart refinements; those refinements were rechecked in real Chrome. Screenshot binaries and private harnesses are excluded from the public repository.

## Automated accessibility and manual follow-up

Axe-core 4.10.3, WCAG 2A/AA, 2.1AA, 2.2AA and best-practice tags, ran over the complete document, without exclusions.

| Clean IAB state | Violations | Passing rules | Incomplete findings                                              |
| --------------- | ---------: | ------------: | ---------------------------------------------------------------- |
| Light           |          0 |            51 | 44 color-contrast nodes,1 link-in-text-block node                |
| Dark            |          0 |            51 | 44 color-contrast nodes,1 link-in-text-block node                |
| Source modal    |          0 |            21 | 1 link-in-text-block node on the inert underlying primary action |

The 44 contrast incompletes include 22 SVG text labels and 22 scroll-clipped case-list text nodes; they are not silently reported as automated passes. Actual CSS-token contrast was calculated for both themes, recorded in analysis/contrast.json, and the clipped list was navigated to its last case. The primary action has an independent filled box and text contrast 12.781:1 in light and 13.55:1 in dark; the overlap finding was reviewed visually. The modal's remaining overlap concern refers to its inert background.

Chrome's full-document run additionally saw two unnamed buttons and a nested html without lang, all inside the user's injected Merlin extension shadow DOM. Those findings were retained separately; no user extension was disabled, modified or excluded to obtain a pass. The clean-IAB run isolates the shipped application without that extension.

AX structure, labels, keyboard focus and native dialog behavior were inspected. No spoken screen-reader session, clipboard-content check, print-output pass or exhaustive formatting-menu pass is claimed.

## Skills and cleanup

Applied the current local UI direction/spec/audit guidance, standalone Unslop, Clean Slop and Humanizer's formal documentation/code guidance. The voice-profile calibration was read privately and is not published. The requested UI Skills CLI ran via npx ui-skills@0.2.4; routing plus ibelick/fixing-accessibility and ibelick/fixing-motion-performance were read and applied.

The design direction is a calibration desk: warm paper, graphite ink, brass data marks and an exact rank ruler. Spacing, color, icons, concise copy, type, proportions, chart states and finite motion were reviewed in that order. All charts use actual measured outputs. No decorative bitmap, placeholder result, continuous animation, artificial typo or randomized code spacing was added.

Clean Slop pass: own scripts, tests, app.js, build.py, template.html, style.css, README, FINDINGS, PROTOCOL, SOURCES and this report were checked. Short module docstrings and comments explaining estimand, sampling, parity or setup-cost boundaries were retained; original upstream source was not rewritten. Writing removes filler and preserves the uncertainty and provenance. Indicative cleanup score: 41/50 (directness 9, rhythm 8, trust 8, authenticity 8, density 8); the remaining density is mainly technical protocol detail.

Standalone Unslop credit: Damir Sokolovsky (@heydamir), https://github.com/heydamir/unslop, CC BY 4.0, pinned source 620163eedb3529d9cd23a3994ed8d287d06f760d.

## Remaining priorities

1. Keep the exact same explicit reference and rank semantics if this study is extended; a prettier label must not change the measured question.
2. Consolidate responsive and inherited utility type sizes in a later visual revision.
3. Add directly observed assistive speech and print checks if those become delivery requirements; preserve their current unverified state.

## Hosted performance

Official Google PageSpeed Insights measured deployed commit 95f2dd817921a3154ac6730dddcff9f83dd125a4 on 28 November 2026, 04:19:35 IST, with Lighthouse 13.6.0.

| Profile         | Performance | Accessibility | Best practices | SEO | FCP/LCP | TBT | CLS | Speed Index |
| --------------- | ----------: | ------------: | -------------: | --: | ------: | --: | --: | ----------: |
| Mobile, slow 4G |          98 |           100 |            100 | 100 |    0.9s | 0ms |   0 |        3.8s |
| Desktop         |         100 |           100 |            100 | 100 |    0.3s | 0ms |   0 |        0.4s |

[Public PageSpeed report](https://pagespeed.web.dev/analysis/https-harsh23kashyap-github-io-sharp-reference-desk/3csef841ejvvoz6ysjwsfi?form_factor=mobile). No field data were available. The remaining cache-lifetime insight estimates 60 KiB under GitHub Pages' response-header policy. Finite explanatory motion remains; the 98 mobile score was not chased by deleting it. These lab scores do not replace manual assistive-technology testing. The service runs remote Lighthouse; local UI QA used real browser surfaces.

The fresh hosted application loaded all 48 cases, and changing the upper-half reference changed Minnesota's leading feature to Theory while its focal rank remained 49. Static downloads and source links resolve within the deployed repository path.

A final mathematical layout pass covered all 5,760 sampled case/method/budget/seed states. It found whiskers extending beyond a domain that initially included only the selected additive path (up to 8.47 rank units). The domain now includes every displayed empirical whisker endpoint before scaling; no scores or research results changed. A real phone check covers the worst identified case. The dated PageSpeed run above precedes this small plotting-domain refinement.
