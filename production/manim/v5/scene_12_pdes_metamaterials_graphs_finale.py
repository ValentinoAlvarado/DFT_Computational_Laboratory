"""Scene 12 — five-shot PDE, metamaterial, graph and orbital finale."""
from __future__ import annotations
import numpy as np
from manim import (
    DOWN, ORIGIN, RIGHT, UP, Arrow, Axes, Circle, Create, DashedLine, Dot,
    FadeIn, FadeOut, GrowFromCenter, Line, MathTex, Rectangle, Rotate, Text,
    Transform, ThreeDScene, VGroup, VMobject, config,
)
from dft_studio.experiments.scene_12_pdes_metamaterials_graphs import (
    SCENE_DURATION_SECONDS, SCENE_FRAME_COUNT, SCENE_FRAME_RATE, SHOT_DURATIONS,
    drude_response, evanescent_wave_numbers, fractional_lattice_diffusion,
    gabor_uncertainty_product, nlse_bright_soliton, orbital_representations,
    real_surface_wave_number, transparency_inventory, variable_mass_hamiltonian,
    von_neumann_spectral_radius, von_neumann_threshold,
)

config.pixel_width, config.pixel_height, config.frame_rate = 1920, 1080, SCENE_FRAME_RATE
BG, PANEL, WHITE, MUTED = "#0B101B", "#111B2B", "#F8FAFC", "#94A3B8"
CYAN, GREEN, RED, AMBER, PURPLE, GRID = "#38BDF8", "#10B981", "#F43F5E", "#F59E0B", "#A78BFA", "#26384B"


def title(s, size=28, color=WHITE):
    return Text(s, font_size=size, color=color, weight="BOLD")


def label(s, size=18, color=MUTED):
    return Text(s, font_size=size, color=color)


def formula(s, scale=.55, color=WHITE):
    return MathTex(s, color=color).scale(scale)


def curve(axes, x, y, color, width=2.6):
    m = VMobject().set_points_as_corners([axes.c2p(float(a), float(b)) for a, b in zip(x, y, strict=True)])
    return m.set_stroke(color=color, width=width)


def panel(name, w, h, center):
    box = Rectangle(width=w, height=h, fill_color=PANEL, fill_opacity=.8, stroke_color=GRID)
    box.move_to(center)
    return VGroup(box, label(name, 17).move_to(center + UP*(h/2-.24)))


class Scene12PDEsMetamaterialsGraphsFinale(ThreeDScene):
    def construct(self):
        assert sum(SHOT_DURATIONS) == SCENE_DURATION_SECONDS == 225.0
        assert SCENE_FRAME_COUNT == 13_500 == int(225*60)
        self.camera.background_color = BG
        self.set_camera_orientation(phi=0, theta=-np.pi/2)
        self.shot1()
        self.shot2()
        self.shot3()
        self.shot4()
        self.shot5()

    def shot1(self):
        # Four-second hand-off from Scene 11 is included in the 44-second budget.
        entry = VGroup(title("FRONTERA TEÓRICA FINAL", 26),
                       label("NLSE     DRUDE     VON NEUMANN     GFT / GHT", 23, CYAN),
                       formula(r"i\partial_t u+\partial_{xx}u=\lambda |u|^2u", .62))
        self.play(FadeIn(entry), run_time=2)
        self.play(FadeOut(entry), run_time=2)
        head = title("E12.1  |  EDPs DISPERSIVAS Y SISTEMAS CUÁNTICOS").to_edge(UP)
        axes = Axes(x_range=[-7,7,2], y_range=[0,1.15,.5], x_length=6, y_length=2.8,
                    axis_config={"color":MUTED, "include_numbers":False}, tips=False).move_to([-3.5,0,0])
        x = np.linspace(-7,7,700)
        u = np.abs(nlse_bright_soliton(x,0))
        graph = curve(axes,x,u,CYAN,3)
        shifted = curve(axes,x,np.abs(nlse_bright_soliton(x,0,x0=1.35)),GREEN)
        nls = formula(r"iu_t+\frac12u_{xx}+|u|^2u=0",.55).move_to([-3.3,-2.05,0])
        methods = VGroup(
            panel("NEUMANN · BAJA REGULARIDAD",5.7,1.2,[3.35,1,0]),
            formula(r"H^1+\mathrm{Littlewood\!-\!Paley}",.48).move_to([3.35,1.05,0]),
            formula(r"O(\tau\log^2(1/\tau)+N^{-1})",.45).move_to([3.35,.55,0]),
            panel("TDSE · MASA EFECTIVA VARIABLE",5.7,1.35,[3.35,-.65,0]),
            formula(r"i\hbar\partial_t\psi=\hat H(m(x),V)\psi",.46).move_to([3.35,-.55,0]),
            label("Krylov / WKBJ · rendimiento del artículo",15,AMBER).move_to([3.35,-1.05,0]))
        lattice = label("Retícula fraccionaria  ℓᵖ(ℤ)  ·  difusión amortiguada",17,PURPLE).to_edge(DOWN)
        latf = formula(r"\widehat u_t=e^{-Dt[4\sin^2(\theta/2)]^{\alpha/2}}\widehat u_0",.43).next_to(lattice,UP)
        mass = 1+.18*np.exp(-np.linspace(-4,4,64)**2)
        _ = variable_mass_hamiltonian(mass,np.zeros(64),8/63)
        _ = fractional_lattice_diffusion(np.eye(1,64,32).ravel(),[0,.5,1],1.4)
        self.play(FadeIn(head),FadeIn(axes),FadeIn(nls),run_time=3)
        self.play(Create(graph),run_time=7)
        self.play(Transform(graph,shifted),run_time=4)
        self.play(FadeIn(methods),run_time=7)
        self.play(FadeIn(lattice),FadeIn(latf),run_time=4)
        self.wait(13)
        self.play(FadeOut(VGroup(head,axes,graph,nls,methods,lattice,latf)),run_time=2)

    def shot2(self):
        head = title("E12.2  |  INTERFACES DE DRUDE Y ESTABILIDAD ESPACIAL").to_edge(UP)
        w = np.linspace(.38,2.6,280)
        eps = drude_response(w,np.sqrt(2),0).real
        ax = Axes(x_range=[.4,2.6,.5],y_range=[-5,2,1],x_length=5.4,y_length=2.8,
                  axis_config={"color":MUTED,"include_numbers":False},tips=False).move_to([-3.3,-.1,0])
        drude = VGroup(ax,curve(ax,w,eps,AMBER),curve(ax,w,eps,CYAN),
                       DashedLine(ax.c2p(.4,-1),ax.c2p(2.6,-1),color=RED),
                       Dot(ax.c2p(1,-1),color=RED),
                       label("εr = μr = −1  ·  interfaz Drude",15,AMBER).move_to([-3.2,-2.1,0]),
                       label("autovalor embebido · respuesta ∝ t",14,RED).move_to([-3.2,-2.5,0]))
        gamma, xi = 25., np.linspace(-np.pi,np.pi,401)
        stable = von_neumann_spectral_radius(xi,gamma,.24)
        unstable = von_neumann_spectral_radius(xi,gamma,.239)
        ax2 = Axes(x_range=[-np.pi,np.pi,np.pi],y_range=[.95,1.16,.05],x_length=5.4,y_length=2.8,
                   axis_config={"color":MUTED,"include_numbers":False},tips=False).move_to([3.3,-.1,0])
        spectral = VGroup(ax2,curve(ax2,xi,stable,GREEN),curve(ax2,xi,unstable,RED),
                          DashedLine(ax2.c2p(-np.pi,1),ax2.c2p(np.pi,1),color=WHITE),
                          label("ρ(G(ξ)) · γ = 25 · σ* = 0.24",16,GREEN).move_to([3.3,-2.1,0]))
        crit = formula(r"\sigma\geq\frac14-\frac{1}{4\gamma},\qquad \gamma=(\tau/h)^2",.5).move_to([0,2.35,0])
        key = VGroup(label("σ = 0.240  estable",16,GREEN),label("σ = 0.239  inestable",16,RED)).arrange(DOWN).move_to([0,-2.5,0])
        _ = von_neumann_threshold(gamma)
        self.play(FadeIn(head),FadeIn(crit),run_time=3)
        self.play(FadeIn(drude),run_time=7)
        self.play(FadeIn(spectral),run_time=7)
        self.play(FadeIn(key),run_time=3)
        self.wait(20)
        self.play(FadeOut(VGroup(head,crit,drude,spectral,key)),run_time=2)

    def shot3(self):
        head = title("E12.3  |  RESIDUOS, ONDAS Y GRAFOS DIRIGIDOS").to_edge(UP)
        k = real_surface_wave_number(2,18)
        kap = evanescent_wave_numbers(2,18,4)
        disp = formula(r"\omega^2=gk\tanh(kh)",.6).move_to([-3.3,1.8,0])
        roots = VGroup(label(f"raíz propagante k={k:.4f} m⁻¹",17,CYAN),
                       label("raíces evanescentes ±iκₙ",17,AMBER),
                       label("κₙ="+", ".join(f"{a:.3f}" for a in kap),14)).arrange(DOWN).move_to([-3.2,.7,0])
        struct = VGroup(panel("RESIDUOS Y ESTRUCTURAS",5.8,1.25,[-3.2,-1.2,0]),
                        formula(r"\mathrm{Fl\ddot{u}gge}\ (8^o)\quad|\quad\mathrm{Pasternak}\quad|\quad\mathrm{SLIM}",.38).move_to([-3.2,-1,0]))
        grid = VGroup()
        xs, ys = np.linspace(1,5.8,9), np.linspace(-1.6,1.5,7)
        for x in xs:
            for y0,y1 in zip(ys[:-1],ys[1:],strict=True): grid.add(Line([x,y0,0],[x,y1,0],color=GRID))
        for y in ys:
            for x0,x1 in zip(xs[:-1],xs[1:],strict=True): grid.add(Line([x0,y,0],[x1,y,0],color=GRID))
        arrows = VGroup(*[Arrow([1+(j%7)*.8,-1.4+(j%5)*.6,0],
                                [1.45+(j%7)*.8,-1.1+(j%5)*.6,0],buff=0,color=GREEN) for j in range(21)])
        labels = VGroup(label("MIDTOWN MANHATTAN · GFT / GHT",16,WHITE).move_to([3.4,2,0]),
                        label("1,970 aristas originales",15).move_to([2.5,-2,0]),
                        label("+252 aristas restauradoras · conteo de fuente",14,GREEN).move_to([4.5,-2,0]),
                        formula(r"A'=U\Lambda U^{-1}\quad \hat H=-i\,\mathrm{sgn}(\Im\lambda)",.42).move_to([3.4,-2.55,0]))
        graph = VGroup(grid,arrows,labels)
        self.play(FadeIn(head),FadeIn(disp),run_time=3)
        self.play(FadeIn(roots),run_time=4)
        self.play(FadeIn(struct),run_time=4)
        self.play(Create(grid),run_time=8)
        self.play(FadeIn(arrows),FadeIn(labels),run_time=7)
        self.wait(14)
        self.play(FadeOut(VGroup(head,disp,roots,struct,graph)),run_time=2)

    def shot4(self):
        head = title("E12.4  |  LÍMITES INFRANQUEABLES Y TRANSPARENCIA").to_edge(UP)
        x = np.linspace(-4,4,300); g = np.exp(-x*x/2)
        ax1 = Axes(x_range=[-4,4,2],y_range=[0,1.1,.5],x_length=4.4,y_length=2.1,
                   axis_config={"color":MUTED,"include_numbers":False},tips=False).move_to([-3.7,.9,0])
        ax2 = Axes(x_range=[-4,4,2],y_range=[0,1.1,.5],x_length=4.4,y_length=2.1,
                   axis_config={"color":MUTED,"include_numbers":False},tips=False).move_to([3.7,.9,0])
        gauss = VGroup(ax1,curve(ax1,x,g,CYAN),ax2,curve(ax2,g[::-1],g,VIOLET),
                       formula(r"\sigma_t\sigma_\omega\geq\frac12",.7,AMBER).move_to([0,1.55,0]),
                       label("Gaussiana óptima · σt σω = %.2f"%gabor_uncertainty_product(1),16,GREEN).move_to([0,-.55,0]),
                       label("Rayleigh: Δf=1/T · DPSS: concentración espectral",14),
                       label("Concentración 2D no convexa · CDI: mal condicionamiento",14,RED)).arrange(DOWN,buff=.15)
        inventory = transparency_inventory()
        cards = VGroup(panel("FUENTES PRIMARIAS",3.6,2.6,[-4,-2.6,0]),
                       panel("PUENTES CLÁSICOS",3.6,2.6,[0,-2.6,0]),
                       panel("MEDICIONES REALES",3.6,2.6,[4,-2.6,0]),
                       label("57 PDFs + 1 repositorio",14,CYAN).move_to([-4,-2.1,0]),
                       label("Calor 1807 / 1822",14,RED).move_to([0,-2.1,0]),
                       label("4 imágenes Nautilus",14,AMBER).move_to([4,-2.1,0]),
                       label("62 recursos = 61 archivos + 1 repositorio",15,GREEN).move_to([0,-3.2,0]),
                       label("Lagunas: tablas Z · derivación primaria de Gabor–Heisenberg",12,RED).move_to([0,-3.7,0]))
        _ = inventory
        self.play(FadeIn(head),FadeIn(gauss),run_time=5)
        self.play(FadeIn(cards),run_time=8)
        self.wait(33)
        self.play(FadeOut(VGroup(head,gauss,cards)),run_time=2)

    def shot5(self):
        head = title("SÍNTESIS ORBITAL  |  SEIS REPRESENTACIONES, UNA ESTRUCTURA").to_edge(UP)
        orbit, inner = Circle(2.2,color=GRID), Circle(1.25,color=MUTED)
        colors = [CYAN,AMBER,GREEN,PURPLE,RED,WHITE]
        formulae = [r"\sum_k c_ke^{ik\omega_0t}",r"X(\omega)=\int x(t)e^{-i\omega t}dt",
                    r"X=F_Nx",r"z(t)=\sum_k c_ke^{ik\omega_0t}",
                    r"\mathrm{STFT}\{x\}",r"X(z)=\sum_nx[n]z^{-n}"]
        dots, labels, eqs = VGroup(),VGroup(),VGroup()
        for i,caption in enumerate(orbital_representations()):
            a=2*np.pi*i/6-np.pi/2; p=np.array([2.2*np.cos(a),2.2*np.sin(a),0])
            dots.add(Dot(p,color=colors[i],radius=.11))
            labels.add(label(caption,13,colors[i]).move_to(p*1.35))
            eqs.add(formula(formulae[i],.24,colors[i]).move_to(p*1.02))
        center=VGroup(title("FOURIER",35),label("cambio de base · estructura invariante",14)).arrange(DOWN)
        heat=formula(r"\partial_tu=\alpha\,\partial_{xx}u",.55,AMBER).move_to([0,-3,0])
        book=label("DEL CALOR AL PLANO COMPLEJO · Y DE REGRESO",14).move_to([0,-3.5,0])
        end=title("EL ESPECTRO Y EL PLANO COMPLEJO",34)
        fin=label("fin",16).next_to(end,DOWN)
        self.play(FadeIn(head),Create(orbit),Create(inner),FadeIn(center),run_time=5)
        self.play(*[GrowFromCenter(d) for d in dots],run_time=7)
        self.play(*[FadeIn(t) for t in labels],*[FadeIn(t) for t in eqs],FadeIn(heat),FadeIn(book),run_time=9)
        self.play(Rotate(VGroup(orbit,inner,dots,labels,eqs),angle=2*np.pi),run_time=16)
        self.play(FadeOut(VGroup(head,orbit,inner,dots,labels,eqs,center,heat,book)),run_time=4)
        self.play(FadeIn(end),FadeIn(fin),run_time=4)
        self.wait(2)
        self.play(FadeOut(VGroup(end,fin)),run_time=2)
