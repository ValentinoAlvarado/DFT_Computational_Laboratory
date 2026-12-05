# DFT-STUDIO visual engineering standard

This internal design standard governs three related but distinct products: engineering sheets, scientific figures and cinematic frames. It does not claim full ISO conformity.

| Profile | Reference canvas | Mandatory metadata |
|---|---:|---|
| Engineering sheet | A-series preset; 4200 × 2970 px reference | Drawing ID, sheet, scale, units, projection, views, dimensions, revision and source |
| Scientific figure | 1920 × 1200 px reference | Object, variables, domain, units, assumptions, method, result, limitations and source |
| Cinematic frame | 1920 × 1080 px, 16:9 | Shot objective, attention point, camera, movement, safe area, transition and duration |

## ISO applicability register

Catalogue state checked 4 December 2026. Full licensed texts are required for clause-level conformity checks.

| Standard | Edition/state | Applicable elements | Verification | Limitation |
|---|---|---|---|---|
| ISO 128-1 | 2020, published/confirmed | Fundamental representation principles | Drawing review | Not film direction |
| ISO 128-2 | 2022, published; supersedes withdrawn 2020 edition | Line types and conventions | Semantic line-role register | Pixel widths are project tokens |
| ISO 128-3 | 2022, published; supersedes withdrawn 2020 edition | Views, sections and cuts | View consistency review | Does not define camera editing |
| ISO 5456-1 | 1996, confirmed | Projection methods overview | Projection metadata | Apply relevant part |
| ISO 5456-2 | 1996, confirmed | Orthographic projection | Projection consistency | Declare projection system |
| ISO 5456-3 | 1996, confirmed | Axonometric projection | View review | Not perspective |
| ISO 5456-4 | 1996, confirmed | Central projection | Perspective parameters | Lens grammar remains project-specific |
| ISO 5457 | 1999, confirmed; Amd 1:2010 | Drawing sheet formats/layout | Sheet export validation | Not universal thesis layout |
| ISO 7200 | 2004, confirmed | Title-block fields | Metadata schema | Not figure-caption rules |
| ISO 3098-1 | 2015, confirmed | Technical lettering | Glyph/lettering review | Font alone does not prove conformity |
| ISO 129-1 | 2018 + Amd 1:2020; status 90.92, to be revised | Dimensioning principles | Dimension audit | Track successor |
| ISO 80000-1 | 2022, published | Quantities, units and symbols | Unit/symbol review | Apply relevant series parts |

Official ISO records:
- https://www.iso.org/standard/65296.html
- https://www.iso.org/standard/83355.html
- https://www.iso.org/standard/83356.html
- https://www.iso.org/standard/11502.html
- https://www.iso.org/standard/11503.html
- https://www.iso.org/standard/11504.html
- https://www.iso.org/standard/29017.html
- https://www.iso.org/standard/35446.html
- https://www.iso.org/standard/65679.html
- https://www.iso.org/standard/64007.html
- https://www.iso.org/standard/76921.html

There is no universal thesis-layout standard for every university. Register the institution's current thesis/graduate-school guide and journal requirements per output.

## Shared visual semantics

- Original/source: #D9E2EA
- Model: #46B9D2
- Reconstruction: #39B99A
- Error/residual: #D9687E
- Positive harmonic: #4F9BCB
- Negative harmonic: #D98B50
- Axis: #718397
- Reference datum: #C8A96A
- Active vector: #F3F6F8
- Auxiliary geometry: #8493A4

At 1080p the baseline line hierarchy is 3.2 px primary, 1.9 px secondary, 0.85 px construction, 1.15 px axes, 1.0 px dimensions and 4.2 px active. These are rendering tokens, not ISO line-width declarations. Nominal text sizes are title 38 px, section 26 px, body 19 px, annotation 15 px and footnote 12 px. Validate actual rendered glyph bounds.

## Screen-space composition gate

Bounds are measured in output pixels after the final camera/projection. Never clip coordinates before testing overflow. Default safe margins: 3.5% drawing sheet, 4% scientific figure, 4.5% cinema. Intentional overlays require explicit grouping; only that declared pair is exempt. Text/text or equation/text collisions are critical, text outside canvas is critical, text over primary geometry is high, and insufficient spacing is medium. Validate again after camera moves and after compositing.

Use Pillow/Pango/Manim rendered glyph metrics, Shapely/STRtree for spatial intersections, and kiwisolver for label placement. A 3D camera must supply renderer-projected screen coordinates, not unprojected world coordinates.

## Cinematic and multicamera contract

Every shot has an ID, scientific objective, scale, perspective, framing, camera movement, duration, focus point and entry/exit transitions. Movement must reveal relevant geometry. Independent cameras require independent render files synchronized by frame index and frame rate; four viewports under one camera are multiview, not independent multicamera. The montage may use multiview for one shot but not as a permanent layout.

## QA contract

Deliver resolution, FPS, frame count, duration, contact sheet, cut frames, high-density frames, equation frames, collision report, geometry continuity, camera synchronization and human review. Green unit tests do not constitute cinematic approval. Any critical clipping, collision, mathematical defect, wrong resolution or sync defect blocks release.
