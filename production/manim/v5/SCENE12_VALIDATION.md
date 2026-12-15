# Scene 12 — validation record

**37:51–41:36 · 225 s · 13,500 frames · 1920×1080 / 60 FPS**

Five shots: E12.1 NLSE/Neumann, variable-mass TDSE and fractional lattice (44 s); E12.2 Drude interface and von Neumann stability (42 s); E12.3 water-wave propagating/evanescent roots, structures and directed GFT/GHT (42 s); E12.4 Gabor–Heisenberg, Rayleigh/DPSS, non-convex concentration, CDI and resource inventory (48 s); E12.5 six-representation orbit returning to the heat equation (49 s).

## Mathematical validation

- For Atanasova et al. scheme (13), the modal matrix is G(ξ)=[[A,-1],[1,0]], where A=[2−4γ(1−2σ)sin²(ξ/2)]/[1+4σγsin²(ξ/2)]. The threshold is σ≥1/4−1/(4γ); at γ=25, σ*=0.24. Tests cover the full Fourier interval and check σ=.240 stable against σ=.239 unstable.
- The directed-graph S1 example is a 20-fan Jordan-chain construction. Adding one return edge per fan closes a cycle cover; the corrected shift operator is invertible and the computed graph-Hilbert operator is real-valued. This is not a numerical reproduction of the Manhattan graph.
- Water-wave roots solve ω²=gk tanh(kh) for real k and ω²=−gκtan(κh) for k=iκ, with one κ in each interval ((n+1/2)π/h,(n+1)π/h).
- The finite-volume variable-mass Hamiltonian is Hermitian; its eigensolver reference propagation conserves discrete norm. The periodic fractional-lattice calculation is an explanatory finite-window model.
- The bright soliton is the exact normalised focusing-cubic NLSE solution; it illustrates the profile and does not reproduce the cited low-regularity scheme.

## Source/resource accounting

The 62-resource count is 57 PDFs + 1 GitHub repository + 4 Nautilus images. The V4.4 ledger's 61 counts only 57 PDFs + 4 images; it excludes the code repository. Corpus gaps shown: classical heat derivation (1807/1822), elementary Z-transform tables, primary Gabor–Heisenberg derivation.

The Manhattan values 1,970 original + 252 added are source-reported. The authors' reproducibility project is https://github.com/MIPLabCH/Graph-Hilbert-Transform and includes manhattan_graph.pkl and midmanhattan_graph_nopref.pkl. Those binary datasets are not vendored or loaded by this scene, so the rendered directed grid is a schematic rather than a reconstructed street network.

## Render

uv run manim -qh production/manim/v5/scene_12_pdes_metamaterials_graphs_finale.py Scene12PDEsMetamaterialsGraphsFinale

No MP4 is represented as rendered or visually approved until that command has been run and the output reviewed. The scene script is independent of shared manifests/workflows.

## References

Bai, Li & Wu (2023), IMA J. Numer. Anal., 43(6), 3243–3272. https://doi.org/10.1093/imanum/drac071
Cassier, Hazard & Joly (2022), Commun. PDE, 47(6), 1217–1295. https://arxiv.org/abs/2110.06579
Atanasova, Cheresharov & Georgiev (2025), Mathematics, 13(17), 2840. https://doi.org/10.3390/math13172840
Gao, Mayfield & Luo (2023). https://doi.org/10.1002/num.23006
Chan, Cionca & Van De Ville (2025), IEEE Signal Process. Lett., 32, 1725–1729. https://doi.org/10.1109/LSP.2025.3560170
