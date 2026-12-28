"""Writes whites.cube: takes the blue or yellow tint out of white panels only. Skin, wood, prints and dark walls stay as they are."""
import numpy as np, sys
n = 33; g = np.linspace(0, 1, n); b, gr, r = np.meshgrid(g, g, g, indexing="ij"); c = np.stack([r, gr, b], -1).reshape(-1, 3)
s = lambda x, a, z: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (z - a), 0, 1))
hi = c.max(1); lo = c.min(1); w = .8 * s(hi, .5, .72) * (1 - s(hi - lo, .11, .2)); y = c @ [.2126, .7152, .0722]
o = c + w[:, None] * (y[:, None] - c)
open(sys.argv[1], "w").write(f"LUT_3D_SIZE {n}\n" + "\n".join("%.5f %.5f %.5f" % tuple(x) for x in o) + "\n")
