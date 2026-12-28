"""Write the DRC smoke input: one Metal1 rectangle (not a design).

    python3 layout/make_smoke_gds.py <out.gds>     # needs the `klayout` package
"""

import sys

import klayout.db as db

layout = db.Layout()
layout.dbu = 0.001
top = layout.create_cell("drc_smoke")
top.shapes(layout.layer(8, 0)).insert(db.Box(0, 0, 2000, 1000))  # Metal1 2 x 1 um
options = db.SaveLayoutOptions()
options.gds2_write_timestamps = False  # byte-reproducible
layout.write(sys.argv[1], options)
