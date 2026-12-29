v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 0 0 0 {name=p0 lab=vdd}
C {devices/iopin.sym} -200 40 0 0 {name=p1 lab=vss}
C {devices/ipin.sym} -200 80 0 0 {name=p2 lab=eni}
C {devices/ipin.sym} -200 120 0 0 {name=p3 lab=enb}
C {devices/ipin.sym} -200 160 0 0 {name=p4 lab=clk}
C {devices/opin.sym} -200 200 0 0 {name=p5 lab=out}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=MPCKB
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 30 0 0 {name=l1 lab=clkb}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 lab=clk}
C {devices/lab_pin.sym} 20 -30 0 0 {name=l3 lab=vdd}
C {devices/lab_pin.sym} 20 0 0 0 {name=l4 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 0 0 0 {name=MNCKB
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 -30 0 0 {name=l5 lab=clkb}
C {devices/lab_pin.sym} 180 0 0 0 {name=l6 lab=clk}
C {devices/lab_pin.sym} 220 30 0 0 {name=l7 lab=vss}
C {devices/lab_pin.sym} 220 0 0 0 {name=l8 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 0 0 0 {name=MPCKP
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 420 30 0 0 {name=l9 lab=clkp}
C {devices/lab_pin.sym} 380 0 0 0 {name=l10 lab=clkb}
C {devices/lab_pin.sym} 420 -30 0 0 {name=l11 lab=vdd}
C {devices/lab_pin.sym} 420 0 0 0 {name=l12 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 0 0 0 {name=MNCKP
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 -30 0 0 {name=l13 lab=clkp}
C {devices/lab_pin.sym} 580 0 0 0 {name=l14 lab=clkb}
C {devices/lab_pin.sym} 620 30 0 0 {name=l15 lab=vss}
C {devices/lab_pin.sym} 620 0 0 0 {name=l16 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 800 0 0 0 {name=MNT1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 -30 0 0 {name=l17 lab=qb}
C {devices/lab_pin.sym} 780 0 0 0 {name=l18 lab=clkb}
C {devices/lab_pin.sym} 820 30 0 0 {name=l19 lab=m1}
C {devices/lab_pin.sym} 820 0 0 0 {name=l20 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1000 0 0 0 {name=MPT1
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 30 0 0 {name=l21 lab=qb}
C {devices/lab_pin.sym} 980 0 0 0 {name=l22 lab=clkp}
C {devices/lab_pin.sym} 1020 -30 0 0 {name=l23 lab=m1}
C {devices/lab_pin.sym} 1020 0 0 0 {name=l24 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1200 0 0 0 {name=MPM_0
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 30 0 0 {name=l25 lab=m_s0}
C {devices/lab_pin.sym} 1180 0 0 0 {name=l26 lab=m1}
C {devices/lab_pin.sym} 1220 -30 0 0 {name=l27 lab=vdd}
C {devices/lab_pin.sym} 1220 0 0 0 {name=l28 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 0 0 0 {name=MNM_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 -30 0 0 {name=l29 lab=m2}
C {devices/lab_pin.sym} 1380 0 0 0 {name=l30 lab=m1}
C {devices/lab_pin.sym} 1420 30 0 0 {name=l31 lab=vss}
C {devices/lab_pin.sym} 1420 0 0 0 {name=l32 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 160 0 0 {name=MPM_1
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 190 0 0 {name=l33 lab=m2}
C {devices/lab_pin.sym} -20 160 0 0 {name=l34 lab=enb}
C {devices/lab_pin.sym} 20 130 0 0 {name=l35 lab=m_s0}
C {devices/lab_pin.sym} 20 160 0 0 {name=l36 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 160 0 0 {name=MNM_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 130 0 0 {name=l37 lab=m2}
C {devices/lab_pin.sym} 180 160 0 0 {name=l38 lab=enb}
C {devices/lab_pin.sym} 220 190 0 0 {name=l39 lab=vss}
C {devices/lab_pin.sym} 220 160 0 0 {name=l40 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 160 0 0 {name=MPMFB
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 420 190 0 0 {name=l41 lab=mfb}
C {devices/lab_pin.sym} 380 160 0 0 {name=l42 lab=m2}
C {devices/lab_pin.sym} 420 130 0 0 {name=l43 lab=vdd}
C {devices/lab_pin.sym} 420 160 0 0 {name=l44 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 160 0 0 {name=MNMFB
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 130 0 0 {name=l45 lab=mfb}
C {devices/lab_pin.sym} 580 160 0 0 {name=l46 lab=m2}
C {devices/lab_pin.sym} 620 190 0 0 {name=l47 lab=vss}
C {devices/lab_pin.sym} 620 160 0 0 {name=l48 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 800 160 0 0 {name=MNT2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 130 0 0 {name=l49 lab=mfb}
C {devices/lab_pin.sym} 780 160 0 0 {name=l50 lab=clkp}
C {devices/lab_pin.sym} 820 190 0 0 {name=l51 lab=m1}
C {devices/lab_pin.sym} 820 160 0 0 {name=l52 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1000 160 0 0 {name=MPT2
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 190 0 0 {name=l53 lab=mfb}
C {devices/lab_pin.sym} 980 160 0 0 {name=l54 lab=clkb}
C {devices/lab_pin.sym} 1020 130 0 0 {name=l55 lab=m1}
C {devices/lab_pin.sym} 1020 160 0 0 {name=l56 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 160 0 0 {name=MNT3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 130 0 0 {name=l57 lab=m2}
C {devices/lab_pin.sym} 1180 160 0 0 {name=l58 lab=clkp}
C {devices/lab_pin.sym} 1220 190 0 0 {name=l59 lab=s1}
C {devices/lab_pin.sym} 1220 160 0 0 {name=l60 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1400 160 0 0 {name=MPT3
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 190 0 0 {name=l61 lab=m2}
C {devices/lab_pin.sym} 1380 160 0 0 {name=l62 lab=clkb}
C {devices/lab_pin.sym} 1420 130 0 0 {name=l63 lab=s1}
C {devices/lab_pin.sym} 1420 160 0 0 {name=l64 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 320 0 0 {name=MPS_0
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 350 0 0 {name=l65 lab=s_s0}
C {devices/lab_pin.sym} -20 320 0 0 {name=l66 lab=s1}
C {devices/lab_pin.sym} 20 290 0 0 {name=l67 lab=vdd}
C {devices/lab_pin.sym} 20 320 0 0 {name=l68 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 320 0 0 {name=MNS_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 290 0 0 {name=l69 lab=q}
C {devices/lab_pin.sym} 180 320 0 0 {name=l70 lab=s1}
C {devices/lab_pin.sym} 220 350 0 0 {name=l71 lab=vss}
C {devices/lab_pin.sym} 220 320 0 0 {name=l72 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 320 0 0 {name=MPS_1
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 420 350 0 0 {name=l73 lab=q}
C {devices/lab_pin.sym} 380 320 0 0 {name=l74 lab=enb}
C {devices/lab_pin.sym} 420 290 0 0 {name=l75 lab=s_s0}
C {devices/lab_pin.sym} 420 320 0 0 {name=l76 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 320 0 0 {name=MNS_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 290 0 0 {name=l77 lab=q}
C {devices/lab_pin.sym} 580 320 0 0 {name=l78 lab=enb}
C {devices/lab_pin.sym} 620 350 0 0 {name=l79 lab=vss}
C {devices/lab_pin.sym} 620 320 0 0 {name=l80 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 320 0 0 {name=MPQB
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 350 0 0 {name=l81 lab=qb}
C {devices/lab_pin.sym} 780 320 0 0 {name=l82 lab=q}
C {devices/lab_pin.sym} 820 290 0 0 {name=l83 lab=vdd}
C {devices/lab_pin.sym} 820 320 0 0 {name=l84 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 320 0 0 {name=MNQB
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 290 0 0 {name=l85 lab=qb}
C {devices/lab_pin.sym} 980 320 0 0 {name=l86 lab=q}
C {devices/lab_pin.sym} 1020 350 0 0 {name=l87 lab=vss}
C {devices/lab_pin.sym} 1020 320 0 0 {name=l88 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 320 0 0 {name=MNT4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 290 0 0 {name=l89 lab=qb_fb}
C {devices/lab_pin.sym} 1180 320 0 0 {name=l90 lab=clkb}
C {devices/lab_pin.sym} 1220 350 0 0 {name=l91 lab=s1}
C {devices/lab_pin.sym} 1220 320 0 0 {name=l92 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1400 320 0 0 {name=MPT4
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 350 0 0 {name=l93 lab=qb_fb}
C {devices/lab_pin.sym} 1380 320 0 0 {name=l94 lab=clkp}
C {devices/lab_pin.sym} 1420 290 0 0 {name=l95 lab=s1}
C {devices/lab_pin.sym} 1420 320 0 0 {name=l96 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 480 0 0 {name=MPSFB
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 510 0 0 {name=l97 lab=qb_fb}
C {devices/lab_pin.sym} -20 480 0 0 {name=l98 lab=q}
C {devices/lab_pin.sym} 20 450 0 0 {name=l99 lab=vdd}
C {devices/lab_pin.sym} 20 480 0 0 {name=l100 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 480 0 0 {name=MNSFB
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 450 0 0 {name=l101 lab=qb_fb}
C {devices/lab_pin.sym} 180 480 0 0 {name=l102 lab=q}
C {devices/lab_pin.sym} 220 510 0 0 {name=l103 lab=vss}
C {devices/lab_pin.sym} 220 480 0 0 {name=l104 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 480 0 0 {name=MPO_0
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 420 510 0 0 {name=l105 lab=y}
C {devices/lab_pin.sym} 380 480 0 0 {name=l106 lab=eni}
C {devices/lab_pin.sym} 420 450 0 0 {name=l107 lab=vdd}
C {devices/lab_pin.sym} 420 480 0 0 {name=l108 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 480 0 0 {name=MNO_0
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 450 0 0 {name=l109 lab=o_s0}
C {devices/lab_pin.sym} 580 480 0 0 {name=l110 lab=eni}
C {devices/lab_pin.sym} 620 510 0 0 {name=l111 lab=vss}
C {devices/lab_pin.sym} 620 480 0 0 {name=l112 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 480 0 0 {name=MPO_1
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 510 0 0 {name=l113 lab=y}
C {devices/lab_pin.sym} 780 480 0 0 {name=l114 lab=q}
C {devices/lab_pin.sym} 820 450 0 0 {name=l115 lab=vdd}
C {devices/lab_pin.sym} 820 480 0 0 {name=l116 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 480 0 0 {name=MNO_1
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 450 0 0 {name=l117 lab=y}
C {devices/lab_pin.sym} 980 480 0 0 {name=l118 lab=q}
C {devices/lab_pin.sym} 1020 510 0 0 {name=l119 lab=o_s0}
C {devices/lab_pin.sym} 1020 480 0 0 {name=l120 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1200 480 0 0 {name=MPOUT
l=0.13u
w=4u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 510 0 0 {name=l121 lab=out}
C {devices/lab_pin.sym} 1180 480 0 0 {name=l122 lab=y}
C {devices/lab_pin.sym} 1220 450 0 0 {name=l123 lab=vdd}
C {devices/lab_pin.sym} 1220 480 0 0 {name=l124 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 480 0 0 {name=MNOUT
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 450 0 0 {name=l125 lab=out}
C {devices/lab_pin.sym} 1380 480 0 0 {name=l126 lab=y}
C {devices/lab_pin.sym} 1420 510 0 0 {name=l127 lab=vss}
C {devices/lab_pin.sym} 1420 480 0 0 {name=l128 lab=vss}
