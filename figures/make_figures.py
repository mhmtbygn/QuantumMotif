"""Figure 1 (sign map and zeros of the 36-level pencil realising n1^2 - 2 n2^2 - 1, exact arithmetic),
Figure 2 (decidability map) and Figure 3 (smallest eigenvalue of the normalised symmetriser, Theorem 5.11)."""
import os, json
from fractions import Fraction as Fr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Rectangle
from exact_arithmetic.core import staircase, staircase_vectors, multi_coeffs, evalQ
from exact_arithmetic.realize import realize_dilated

OUT = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.family": "DejaVu Serif", "mathtext.fontset": "dejavuserif", "font.size": 9})


def figure1():
    Q = {(2, 0): 1, (0, 2): -2, (0, 0): -1}
    Ms, _, _, _ = staircase([2, 2])
    x, y = staircase_vectors(Q, [2, 2])
    H0, Vs, z, a, b = realize_dilated(Ms, x, y, Fr(0))
    N1, N2 = 60, 45
    F = multi_coeffs(H0, Vs, z, a, b, (N1, N2))
    assert all(F[n] == evalQ(Q, n) for n in F)
    sign = [[(F[(i, j)] > 0) - (F[(i, j)] < 0) for i in range(N1)] for j in range(N2)]
    zs = sorted(n for n in F if F[n] == 0)
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.9), gridspec_kw=dict(width_ratios=[1.25, 1]))
    cmap = ListedColormap(["#4a6fa5", "#ffffff", "#d9822b"])
    ax[0].imshow(sign, origin="lower", cmap=cmap, vmin=-1, vmax=1, aspect="auto", interpolation="nearest")
    ax[0].set_xlabel(r"$n_1$"); ax[0].set_ylabel(r"$n_2$")
    ax[0].set_title(r"(a) sign of $F(n_1,n_2)$", fontsize=9, loc="left")
    ax[0].add_patch(Rectangle((0, 0), 0, 0, color="#d9822b", label=r"$F>0$"))
    ax[0].add_patch(Rectangle((0, 0), 0, 0, color="#4a6fa5", label=r"$F<0$"))
    ax[0].legend(loc="upper left", fontsize=8, frameon=True)
    for (i, j) in zs:
        ax[0].plot(i, j, marker="s", ms=4, mfc="black", mec="black")
    ax[1].plot([i for i, j in zs], [j for i, j in zs], "ks", ms=5)
    for i, j in zs:
        ax[1].annotate(f"({i}, {j})", (i, j), textcoords="offset points", xytext=(6, 4), fontsize=8)
    ax[1].set_xlim(-1, N1); ax[1].set_ylim(-1, N2)
    ax[1].set_xlabel(r"$n_1$"); ax[1].set_ylabel(r"$n_2$")
    ax[1].set_title(r"(b) zeros: $n_1^2-2n_2^2=1$", fontsize=9, loc="left")
    ax[1].grid(color="#dddddd", lw=0.5)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"Figure1_Pell_pencil.{ext}"), dpi=600, facecolor="white")
    plt.close(fig)
    return zs


def figure2():
    GREEN, LGREEN, AMBER, RED, GREY = "#2e8b57", "#9fd8b4", "#e3a73b", "#c0392b", "#bdbdbd"
    rows = [r"real $z$, outside $[E_{\min},E_{\max}]$", r"real $z$, inside $[E_{\min},E_{\max}]$", r"complex $z$"]
    cols = ["one coupling", "one semidefinite\ncoupling", "several couplings", "sign-balanced\npencils"]
    cells = {
        (0, 0): (GREEN, None, "decidable\nwith certificate\n(Theorem 3.1)"),
        (0, 1): (GREEN, None, "decidable\n(Theorem 3.1)"),
        (0, 2): (GREY, None, "open; at least as hard\nas purely exponential\nequations (Prop. 3.4)"),
        (0, 3): (LGREEN, None, "decidable, semilinear\nzero sets\n(Proposition 6.1)"),
        (1, 0): (AMBER, "////", "equivalent to the\nSkolem problem;\nNP-hard (Cor. 4.3)"),
        (1, 1): (GREEN, None, "decidable\nwith certificate\n(Theorem 4.8)"),
        (1, 2): (RED, None, "undecidable for nine or\nmore couplings; 2–8 open,\n4–8 claimed in preprints\n(Prop. 7.4)"),
        (1, 3): (LGREEN, None, "decidable\n(direct sum of definite\nparts, Prop. 6.1)"),
        (2, 0): (AMBER, "////", "equivalent to the\nSkolem problem\n(Theorem 5.2, Cor. 5.3)"),
        (2, 1): (AMBER, "////", "equivalent to Skolem\nfor half-plane roots\n(Cor. 5.3(b))"),
        (2, 2): (RED, None, "undecidable for nine or\nmore PSD couplings, also\nrational data (Thm 5.10);\n4–8 claimed in preprints"),
        (2, 3): ("#ffffff", None, "not defined\n(real data only)"),
    }
    fig, ax = plt.subplots(figsize=(7.6, 3.7))
    ax.set_xlim(0, 12.6); ax.set_ylim(-1.05, 4.35); ax.axis("off")
    x0, w, h = 2.55, 2.5, 1.0
    for j, c in enumerate(cols):
        ax.text(x0 + j * w + w / 2, 3.95, c, ha="center", va="center", fontsize=8, weight="bold")
    for i, r in enumerate(rows):
        y = 2.6 - i * (h + 0.1)
        ax.text(x0 - 0.1, y + h / 2, r, ha="right", va="center", fontsize=8.5)
        for j in range(4):
            col, hatch, txt = cells[(i, j)]
            ax.add_patch(Rectangle((x0 + j * w + 0.05, y), w - 0.1, h, facecolor=col, alpha=0.35 if col != "#ffffff" else 1,
                                   edgecolor="#555555", lw=0.8, hatch=hatch))
            ax.text(x0 + j * w + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=6.6)
    leg = [(GREEN, None, "decidable"), (LGREEN, None, "decidable for a restricted class"),
           (AMBER, "////", "equivalent to an open problem"), (RED, None, "undecidable"), (GREY, None, "open")]
    pos = [(0.3, -0.35), (3.0, -0.35), (7.4, -0.35), (0.3, -0.8), (3.0, -0.8)]
    for k, (col, hatch, lab) in enumerate(leg):
        xx, yy = pos[k]
        ax.add_patch(Rectangle((xx, yy - 0.15), 0.35, 0.3, facecolor=col, alpha=0.35, edgecolor="#555555", lw=0.8, hatch=hatch))
        ax.text(xx + 0.45, yy, lab, va="center", fontsize=7.5)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"Figure2_decidability_map.{ext}"), dpi=600, facecolor="white")
    plt.close(fig)


def figure3():
    """lambda_min of T(sqrt q) for six staircase families; T is built exactly and its spectrum computed in
    double precision (illustration only; the thresholds q* are certified exactly in Theorem 5.11)."""
    import numpy as np
    from accretive_symmetrizer.construct import staircase_Us, symmetriser
    from accretive_symmetrizer.threshold_exact import blocks_from_staircase, T_of_r, exact_threshold
    fams = [[1, 1], [2, 2], [3, 3], [1, 1, 1], [1, 2, 1], [1, 1, 1, 1]]
    colours = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
    styles = ["-", "--", "-.", ":", (0, (5, 1, 1, 1)), (0, (3, 1, 1, 1, 1, 1))]
    markers = ["o", "s", "^", "D", "v", "P"]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for degs, col, ls, mk in zip(fams, colours, styles, markers):
        Us, Cs = staircase_Us(degs)
        H = blocks_from_staircase(symmetriser(Us, Cs=Cs)["Gs"])
        d = len(degs)
        th = exact_threshold(H, d)
        qs = float(th["lo"])
        grid = np.linspace(0, 1.25 * qs, 60)
        lam = []
        for q in grid:
            T = T_of_r(H, d, Fr(np.sqrt(q)).limit_denominator(10 ** 12))
            lam.append(np.linalg.eigvalsh(np.array([[float(x) for x in r] for r in T]))[0])
        lam = np.array(lam) / lam[0]
        lab = "(" + ",".join(str(g) for g in degs) + r"), $q^{*}\approx$" + f"{qs:.4f}"
        ax.plot(grid, lam, color=col, lw=1.6, ls=ls, label=lab)
        ax.plot([qs], [0], marker=mk, color=col, ms=5, mec="white", mew=0.6, zorder=5)
    ax.axhline(0, color="#777777", lw=0.7)
    ax.set_xlabel(r"scaling parameter $q$")
    ax.set_ylabel(r"$\lambda_{\min}(T(\sqrt{q}))\,/\,\lambda_{\min}(T(0))$")
    ax.grid(True, color="#e5e5e5", lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(title="degrees", fontsize=7, title_fontsize=7.5, frameon=False, ncol=2, loc="upper right")
    ax.set_xlim(0, 0.6)
    ax.set_ylim(-0.35, 1.05)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"Figure3_symmetriser_threshold.{ext}"), dpi=600, facecolor="white")
    plt.close(fig)


def run():
    zs = figure1()
    figure2()
    figure3()
    return zs
