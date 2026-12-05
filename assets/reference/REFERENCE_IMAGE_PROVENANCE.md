# Reference image provenance — Fourier still-life pilot

**Asset ID:** DFT-REF-STILL-LIFE-001  
**Origin:** image supplied by the user in this DFT-STUDIO conversation  
**Working file:** `still_life_reference_original.webp`  
**Format / dimensions:** WebP, RGB, 2048 × 1110 px  
**SHA-256:** `49c89a755a913ba00e5adfbba6ed45e25fb9340bf36c572cfdfb170c85cdb87c`

The image is a still-life painting containing several vessels and plates. The first Fourier pilot reconstructs the central two-handled amphora; it does not claim to reconstruct the entire painting.

The original raster is preserved separately from the binary segmentation mask, SVG contour paths, Fourier coefficient JSON, diagnostic crops and rendered frames. The raster is visible during the establishing shot and in the final comparison. It is not used as a background during progressive Fourier drawing.

Segmentation is based on an operator-corrected binary seed mask covering source-image ROI `[520, 240, 1035, 850]`. The mask is a segmentation input only; no Bézier path is authored to fabricate the object. OpenCV extracts the external silhouette and two handle holes independently. Five internal relief traces are selected from Canny edges within named image regions; their interpretation is weaker than the outer silhouette and is reported separately.

**Rights limitation:** this record proves user-supplied provenance only. It does not independently establish the underlying painting's copyright status or grant permission for public display, redistribution, or commercial use. Any external release must use an image for which the required rights have been independently confirmed.
