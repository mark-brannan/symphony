"""Simulated start attempt, for trying out ways of summarising one.

Every number in P is a guess, not a measurement. Replace the simulation with a
recorded start as soon as there is one.

Run: uv run --with numpy --with matplotlib start_attempt_model.py [out.png]
"""
import sys

import numpy as np

P = {
    "rest_v": 12.75,       # V, battery rested
    "ohm": 0.006,          # internal resistance at the battery posts
    "peak_a": 550,         # A, before the motor turns
    "crank_a": 220,        # A, mean while turning
    "ripple": 0.30,        # share of crank_a, from the compression strokes
    "compressions_hz": 6.25,  # 3 cylinders, 4-stroke, 250 rpm
    "inrush_s": 0.045,     # s, how fast the inrush dies away
    "sag_v_per_s": 0.08,   # V/s, slow sag under load
    "fires_s": 1.9,
    "release_s": 2.1,
}


def simulate(p=P, hz=1000, seed=1, surface_v=0.0):
    """Time (s, 0 = starter engages), volts, amps (discharge positive)."""
    rng = np.random.default_rng(seed)
    t = np.arange(-1, 5, 1 / hz)
    on = (t >= 0) & (t < p["release_s"])
    rise = 1 - np.exp(-np.clip(t, 0, None) / 0.003)
    inrush = (p["peak_a"] * 1.12 - p["crank_a"]) * np.exp(-np.clip(t, 0, None) / p["inrush_s"])
    turning = 1 - np.exp(-np.clip(t, 0, None) / 0.12)
    ripple = p["ripple"] * p["crank_a"] * turning * np.sin(2 * np.pi * p["compressions_hz"] * t)
    amps = np.where(on, rise * (p["crank_a"] + inrush + ripple), 2.0)
    fired = on & (t >= p["fires_s"])
    amps = np.where(fired, 80.0, amps)  # engine outruns the starter
    amps = amps + rng.normal(0, 2, t.size)
    sag = p["sag_v_per_s"] * np.clip(t, 0, p["release_s"])
    after = np.clip(t - p["release_s"], 0, None)
    volts = p["rest_v"] + surface_v * np.exp(-np.clip(t, 0, None) / 0.05) - p["ohm"] * amps - sag
    volts += np.where(after > 0, 1.3 * (1 - np.exp(-np.clip(after - 0.4, 0, None) / 0.8)), 0)
    return t, volts + rng.normal(0, 0.01, t.size), amps


def windows(t, x, size=0.1):
    """Mean of each 100 ms window, and the window's middle."""
    n = int(round(size / (t[1] - t[0])))
    m = len(t) // n
    return t[: m * n].reshape(m, n).mean(1), x[: m * n].reshape(m, n).mean(1)


def trimmed(x, cut=0.1):
    x = np.sort(x)
    k = int(len(x) * cut)
    return x[k : len(x) - k].mean()


def summarise(t, v, a, fires=P["fires_s"]):
    rest_v, rest_a = v[t < -0.05].mean(), a[t < -0.05].mean()
    s = (t >= 0.3) & (t < fires)  # after the inrush, before the engine fires
    whole = (t >= 0) & (t < P["release_s"])
    out = {}
    for name, f in (("mean", np.mean), ("trimmed mean, 10% each end", trimmed), ("median", np.median)):
        out[name] = (f(v[s]), f(a[s]), (rest_v - f(v[s])) / (f(a[s]) - rest_a) * 1000)
    out["mean of the whole attempt"] = (v[whole].mean(), a[whole].mean(),
                                        (rest_v - v[whole].mean()) / (a[whole].mean() - rest_a) * 1000)
    slope = -np.polyfit(a[s], v[s], 1)[0] * 1000
    out["slope of volts against amps"] = (np.nan, np.nan, slope)
    out["5th to 95th percentile"] = (np.percentile(v[s], [5, 95]), np.percentile(a[s], [5, 95]), np.nan)
    i = np.argmin(v)
    return out, (t[i], v[i], a[i])


def plot(path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    bg, ink, muted, grid = "#191919", "#efefef", "#9c9c9c", "#303030"
    blue, orange = "#338ced", "#e76624"
    plt.rcParams.update({"font.size": 11, "text.color": ink, "axes.labelcolor": muted,
                         "xtick.color": muted, "ytick.color": muted, "axes.edgecolor": grid})
    t, v, a = simulate()
    _, (tm, vm, am) = summarise(t, v, a)
    fig, ax = plt.subplots(2, 2, figsize=(13, 7.6), width_ratios=[2.3, 1], sharey="row", facecolor=bg)
    for col, (lo, hi) in enumerate(((-1, 4.6), (-0.05, 0.3))):
        for row, (y, c, unit) in enumerate(((v, blue, "Battery volts"), (a, orange, "Amps out of the battery"))):
            x = ax[row, col]
            x.set_facecolor(bg)
            x.grid(color=grid, lw=0.6)
            x.spines[["top", "right"]].set_visible(False)
            x.plot(t, y, color=c, lw=1.4)
            wt, wy = windows(t, y)
            x.step(wt, wy, where="mid", color=ink, lw=1.6, ls=(0, (4, 2)))
            x.set_xlim(lo, hi)
            if col == 0:
                x.set_ylabel(unit)
                x.axvspan(-1, 4.1, color=ink, alpha=0.05, lw=0)
                x.axvspan(0.3, P["fires_s"], color=ink, alpha=0.13, lw=0)
            x.plot(tm, vm if row == 0 else am, "o", ms=8, color=c, mec=ink, mew=1.5, zorder=5)
        ax[1, col].set_xlabel("Seconds after the starter engages")
    ax[0, 0].set_ylim(9, 14.6)
    ax[1, 0].set_ylim(-20, 640)
    top = ax[0, 0]
    top.text(-0.95, 14.3, "Light shading: everything we store", color=muted, va="center")
    top.text(1.1, 10.15, "Darker: what we average\n(0.3 s until it fires)", ha="center", color=ink)
    top.annotate("fires", (P["fires_s"], 12.1), (2.35, 11.4), color=ink, arrowprops={"arrowstyle": "-", "color": muted})
    top.text(3.0, 12.2, "alternator\ncharging", color=muted)
    top.text(-0.95, 12.95, "rested", color=muted)
    ax[1, 0].text(1.1, 330, "humps: compression strokes", ha="center", color=muted)
    ax[0, 1].annotate(f"true lowest {vm:.1f} V", (tm, vm), (0.06, 9.35), color=ink, va="center")
    ax[1, 1].annotate(f"{am:.0f} A at that moment", (tm, am), (0.05, 590), color=ink, va="center")
    wt, wv = windows(t, v)
    ax[0, 1].annotate(f"lowest 100 ms average {wv.min():.1f} V", (0.1, wv.min()), (0.05, 12.3), color=ink,
                      arrowprops={"arrowstyle": "-", "color": muted})
    ax[0, 1].set_title("First 0.3 s", loc="left", color=muted, fontsize=11)
    ax[0, 0].set_title("Whole attempt.  Solid: every millisecond.  Dashed: 100 ms averages",
                       loc="left", color=muted, fontsize=11)
    fig.suptitle("One start attempt, SIMULATED from guesses (not measured)", x=0.06, ha="left", fontsize=15, color=ink)
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    fig.savefig(path, dpi=120, facecolor=bg)


if __name__ == "__main__":
    for label, sv in (("rested battery", 0.0), ("same battery, 0.3 V of surface charge", 0.3)):
        t, v, a = simulate(surface_v=sv)
        out, (tm, vm, am) = summarise(t, v, a)
        print(f"\n{label}; true resistance {P['ohm'] * 1000:.1f} mohm")
        print(f"  lowest {vm:.2f} V at {tm * 1000:.0f} ms, {am:.0f} A; lowest 100 ms mean {windows(t, v)[1].min():.2f} V")
        for k, (vv, aa, r) in out.items():
            print(f"  {k:30s} V {np.round(vv, 2)}  A {np.round(aa, 0)}  mohm {r:.2f}")
    wt, wv = windows(*simulate()[:2])
    wa = windows(simulate()[0], simulate()[2])[1]
    s = (wt >= 0.3) & (wt < P["fires_s"])
    print(f"\nslope from the 100 ms averages: {-np.polyfit(wa[s], wv[s], 1)[0] * 1000:.2f} mohm")
    if len(sys.argv) > 1:
        plot(sys.argv[1])
