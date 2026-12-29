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
C {devices/ipin.sym} -200 160 0 0 {name=p4 lab=pbias}
C {devices/ipin.sym} -200 200 0 0 {name=p5 lab=nbias}
C {devices/iopin.sym} -200 240 0 0 {name=p6 lab=vc}
C {devices/opin.sym} -200 280 0 0 {name=p7 lab=clk}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=MPDIV
l=0.13u
w=20u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 30 0 0 {name=l1 lab=vtop}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 lab=enb}
C {devices/lab_pin.sym} 20 -30 0 0 {name=l3 lab=vdd}
C {devices/lab_pin.sym} 20 0 0 0 {name=l4 lab=vdd}
C {sg13g2_pr/rppd.sym} 200 0 0 0 {name=RD1
w=0.5u
l=60u
body=vss
b=0
m=1
model=rppd
spiceprefix=X
}
C {devices/lab_pin.sym} 200 -30 0 0 {name=l5 lab=vtop}
C {devices/lab_pin.sym} 200 30 0 0 {name=l6 lab=vh}
C {sg13g2_pr/rppd.sym} 400 0 0 0 {name=RD2
w=0.5u
l=60u
body=vss
b=0
m=1
model=rppd
spiceprefix=X
}
C {devices/lab_pin.sym} 400 -30 0 0 {name=l7 lab=vh}
C {devices/lab_pin.sym} 400 30 0 0 {name=l8 lab=vl}
C {sg13g2_pr/rppd.sym} 600 0 0 0 {name=RD3
w=0.5u
l=60u
body=vss
b=0
m=1
model=rppd
spiceprefix=X
}
C {devices/lab_pin.sym} 600 -30 0 0 {name=l9 lab=vl}
C {devices/lab_pin.sym} 600 30 0 0 {name=l10 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 800 0 0 0 {name=MNTH
l=0.5u
w=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 -30 0 0 {name=l11 lab=tail_h}
C {devices/lab_pin.sym} 780 0 0 0 {name=l12 lab=nbias}
C {devices/lab_pin.sym} 820 30 0 0 {name=l13 lab=vss}
C {devices/lab_pin.sym} 820 0 0 0 {name=l14 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 0 0 0 {name=MN1H
l=0.2u
w=6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 -30 0 0 {name=l15 lab=a_h}
C {devices/lab_pin.sym} 980 0 0 0 {name=l16 lab=vc}
C {devices/lab_pin.sym} 1020 30 0 0 {name=l17 lab=tail_h}
C {devices/lab_pin.sym} 1020 0 0 0 {name=l18 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 0 0 0 {name=MN2H
l=0.2u
w=6u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 -30 0 0 {name=l19 lab=o_h}
C {devices/lab_pin.sym} 1180 0 0 0 {name=l20 lab=vh}
C {devices/lab_pin.sym} 1220 30 0 0 {name=l21 lab=tail_h}
C {devices/lab_pin.sym} 1220 0 0 0 {name=l22 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1400 0 0 0 {name=MP1H
l=0.2u
w=4u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 30 0 0 {name=l23 lab=a_h}
C {devices/lab_pin.sym} 1380 0 0 0 {name=l24 lab=a_h}
C {devices/lab_pin.sym} 1420 -30 0 0 {name=l25 lab=vdd}
C {devices/lab_pin.sym} 1420 0 0 0 {name=l26 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 160 0 0 {name=MP2H
l=0.2u
w=4u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 190 0 0 {name=l27 lab=o_h}
C {devices/lab_pin.sym} -20 160 0 0 {name=l28 lab=a_h}
C {devices/lab_pin.sym} 20 130 0 0 {name=l29 lab=vdd}
C {devices/lab_pin.sym} 20 160 0 0 {name=l30 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 200 160 0 0 {name=MP3H
l=0.13u
w=4u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 190 0 0 {name=l31 lab=x_h}
C {devices/lab_pin.sym} 180 160 0 0 {name=l32 lab=o_h}
C {devices/lab_pin.sym} 220 130 0 0 {name=l33 lab=vdd}
C {devices/lab_pin.sym} 220 160 0 0 {name=l34 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 160 0 0 {name=MN3H
l=0.5u
w=4u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 420 130 0 0 {name=l35 lab=x_h}
C {devices/lab_pin.sym} 380 160 0 0 {name=l36 lab=nbias}
C {devices/lab_pin.sym} 420 190 0 0 {name=l37 lab=vss}
C {devices/lab_pin.sym} 420 160 0 0 {name=l38 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 600 160 0 0 {name=MPTL
l=0.5u
w=16u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 190 0 0 {name=l39 lab=tail_l}
C {devices/lab_pin.sym} 580 160 0 0 {name=l40 lab=pbias}
C {devices/lab_pin.sym} 620 130 0 0 {name=l41 lab=vdd}
C {devices/lab_pin.sym} 620 160 0 0 {name=l42 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 160 0 0 {name=MP1L
l=0.2u
w=16u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 190 0 0 {name=l43 lab=a_l}
C {devices/lab_pin.sym} 780 160 0 0 {name=l44 lab=vc}
C {devices/lab_pin.sym} 820 130 0 0 {name=l45 lab=tail_l}
C {devices/lab_pin.sym} 820 160 0 0 {name=l46 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1000 160 0 0 {name=MP2L
l=0.2u
w=16u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 190 0 0 {name=l47 lab=o_l}
C {devices/lab_pin.sym} 980 160 0 0 {name=l48 lab=vl}
C {devices/lab_pin.sym} 1020 130 0 0 {name=l49 lab=tail_l}
C {devices/lab_pin.sym} 1020 160 0 0 {name=l50 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 160 0 0 {name=MN1L
l=0.2u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 130 0 0 {name=l51 lab=a_l}
C {devices/lab_pin.sym} 1180 160 0 0 {name=l52 lab=a_l}
C {devices/lab_pin.sym} 1220 190 0 0 {name=l53 lab=vss}
C {devices/lab_pin.sym} 1220 160 0 0 {name=l54 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 160 0 0 {name=MN2L
l=0.2u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 130 0 0 {name=l55 lab=o_l}
C {devices/lab_pin.sym} 1380 160 0 0 {name=l56 lab=a_l}
C {devices/lab_pin.sym} 1420 190 0 0 {name=l57 lab=vss}
C {devices/lab_pin.sym} 1420 160 0 0 {name=l58 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 320 0 0 {name=MN3L
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 290 0 0 {name=l59 lab=x_l}
C {devices/lab_pin.sym} -20 320 0 0 {name=l60 lab=o_l}
C {devices/lab_pin.sym} 20 350 0 0 {name=l61 lab=vss}
C {devices/lab_pin.sym} 20 320 0 0 {name=l62 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 200 320 0 0 {name=MP3L
l=0.5u
w=8u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 350 0 0 {name=l63 lab=x_l}
C {devices/lab_pin.sym} 180 320 0 0 {name=l64 lab=pbias}
C {devices/lab_pin.sym} 220 290 0 0 {name=l65 lab=vdd}
C {devices/lab_pin.sym} 220 320 0 0 {name=l66 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 320 0 0 {name=MPKAH
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 420 350 0 0 {name=l67 lab=a_h}
C {devices/lab_pin.sym} 380 320 0 0 {name=l68 lab=eni}
C {devices/lab_pin.sym} 420 290 0 0 {name=l69 lab=vdd}
C {devices/lab_pin.sym} 420 320 0 0 {name=l70 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 600 320 0 0 {name=MPKOH
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 350 0 0 {name=l71 lab=o_h}
C {devices/lab_pin.sym} 580 320 0 0 {name=l72 lab=eni}
C {devices/lab_pin.sym} 620 290 0 0 {name=l73 lab=vdd}
C {devices/lab_pin.sym} 620 320 0 0 {name=l74 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 800 320 0 0 {name=MNKTH
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 290 0 0 {name=l75 lab=tail_h}
C {devices/lab_pin.sym} 780 320 0 0 {name=l76 lab=enb}
C {devices/lab_pin.sym} 820 350 0 0 {name=l77 lab=vss}
C {devices/lab_pin.sym} 820 320 0 0 {name=l78 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1000 320 0 0 {name=MPKXH
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 350 0 0 {name=l79 lab=x_h}
C {devices/lab_pin.sym} 980 320 0 0 {name=l80 lab=eni}
C {devices/lab_pin.sym} 1020 290 0 0 {name=l81 lab=vdd}
C {devices/lab_pin.sym} 1020 320 0 0 {name=l82 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 320 0 0 {name=MNKAL
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 290 0 0 {name=l83 lab=a_l}
C {devices/lab_pin.sym} 1180 320 0 0 {name=l84 lab=enb}
C {devices/lab_pin.sym} 1220 350 0 0 {name=l85 lab=vss}
C {devices/lab_pin.sym} 1220 320 0 0 {name=l86 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 320 0 0 {name=MNKOL
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 290 0 0 {name=l87 lab=o_l}
C {devices/lab_pin.sym} 1380 320 0 0 {name=l88 lab=enb}
C {devices/lab_pin.sym} 1420 350 0 0 {name=l89 lab=vss}
C {devices/lab_pin.sym} 1420 320 0 0 {name=l90 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 480 0 0 {name=MNKTL
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 450 0 0 {name=l91 lab=tail_l}
C {devices/lab_pin.sym} -20 480 0 0 {name=l92 lab=enb}
C {devices/lab_pin.sym} 20 510 0 0 {name=l93 lab=vss}
C {devices/lab_pin.sym} 20 480 0 0 {name=l94 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 200 480 0 0 {name=MPKXL
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 510 0 0 {name=l95 lab=x_l}
C {devices/lab_pin.sym} 180 480 0 0 {name=l96 lab=eni}
C {devices/lab_pin.sym} 220 450 0 0 {name=l97 lab=vdd}
C {devices/lab_pin.sym} 220 480 0 0 {name=l98 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 480 0 0 {name=MPXL
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 420 510 0 0 {name=l99 lab=lob}
C {devices/lab_pin.sym} 380 480 0 0 {name=l100 lab=x_l}
C {devices/lab_pin.sym} 420 450 0 0 {name=l101 lab=vdd}
C {devices/lab_pin.sym} 420 480 0 0 {name=l102 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 480 0 0 {name=MNXL
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 450 0 0 {name=l103 lab=lob}
C {devices/lab_pin.sym} 580 480 0 0 {name=l104 lab=x_l}
C {devices/lab_pin.sym} 620 510 0 0 {name=l105 lab=vss}
C {devices/lab_pin.sym} 620 480 0 0 {name=l106 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 480 0 0 {name=MPLO
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 510 0 0 {name=l107 lab=lo}
C {devices/lab_pin.sym} 780 480 0 0 {name=l108 lab=lob}
C {devices/lab_pin.sym} 820 450 0 0 {name=l109 lab=vdd}
C {devices/lab_pin.sym} 820 480 0 0 {name=l110 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 480 0 0 {name=MNLO
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 450 0 0 {name=l111 lab=lo}
C {devices/lab_pin.sym} 980 480 0 0 {name=l112 lab=lob}
C {devices/lab_pin.sym} 1020 510 0 0 {name=l113 lab=vss}
C {devices/lab_pin.sym} 1020 480 0 0 {name=l114 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1200 480 0 0 {name=MPR_0
l=0.13u
w=3u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 510 0 0 {name=l115 lab=r_s0}
C {devices/lab_pin.sym} 1180 480 0 0 {name=l116 lab=x_h}
C {devices/lab_pin.sym} 1220 450 0 0 {name=l117 lab=vdd}
C {devices/lab_pin.sym} 1220 480 0 0 {name=l118 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 480 0 0 {name=MNR_0
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 450 0 0 {name=l119 lab=rst}
C {devices/lab_pin.sym} 1380 480 0 0 {name=l120 lab=x_h}
C {devices/lab_pin.sym} 1420 510 0 0 {name=l121 lab=vss}
C {devices/lab_pin.sym} 1420 480 0 0 {name=l122 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 640 0 0 {name=MPR_1
l=0.13u
w=3u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 670 0 0 {name=l123 lab=rst}
C {devices/lab_pin.sym} -20 640 0 0 {name=l124 lab=enb}
C {devices/lab_pin.sym} 20 610 0 0 {name=l125 lab=r_s0}
C {devices/lab_pin.sym} 20 640 0 0 {name=l126 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 640 0 0 {name=MNR_1
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 610 0 0 {name=l127 lab=rst}
C {devices/lab_pin.sym} 180 640 0 0 {name=l128 lab=enb}
C {devices/lab_pin.sym} 220 670 0 0 {name=l129 lab=vss}
C {devices/lab_pin.sym} 220 640 0 0 {name=l130 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 640 0 0 {name=MPQ_0
l=0.13u
w=3u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 420 670 0 0 {name=l131 lab=q_s0}
C {devices/lab_pin.sym} 380 640 0 0 {name=l132 lab=rst}
C {devices/lab_pin.sym} 420 610 0 0 {name=l133 lab=vdd}
C {devices/lab_pin.sym} 420 640 0 0 {name=l134 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 640 0 0 {name=MNQ_0
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 610 0 0 {name=l135 lab=q}
C {devices/lab_pin.sym} 580 640 0 0 {name=l136 lab=rst}
C {devices/lab_pin.sym} 620 670 0 0 {name=l137 lab=vss}
C {devices/lab_pin.sym} 620 640 0 0 {name=l138 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 640 0 0 {name=MPQ_1
l=0.13u
w=3u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 670 0 0 {name=l139 lab=q}
C {devices/lab_pin.sym} 780 640 0 0 {name=l140 lab=qb}
C {devices/lab_pin.sym} 820 610 0 0 {name=l141 lab=q_s0}
C {devices/lab_pin.sym} 820 640 0 0 {name=l142 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 640 0 0 {name=MNQ_1
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 610 0 0 {name=l143 lab=q}
C {devices/lab_pin.sym} 980 640 0 0 {name=l144 lab=qb}
C {devices/lab_pin.sym} 1020 670 0 0 {name=l145 lab=vss}
C {devices/lab_pin.sym} 1020 640 0 0 {name=l146 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1200 640 0 0 {name=MPQB_0
l=0.13u
w=4u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 670 0 0 {name=l147 lab=qb_s0}
C {devices/lab_pin.sym} 1180 640 0 0 {name=l148 lab=lo}
C {devices/lab_pin.sym} 1220 610 0 0 {name=l149 lab=vdd}
C {devices/lab_pin.sym} 1220 640 0 0 {name=l150 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 640 0 0 {name=MNQB_0
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 610 0 0 {name=l151 lab=qb}
C {devices/lab_pin.sym} 1380 640 0 0 {name=l152 lab=lo}
C {devices/lab_pin.sym} 1420 670 0 0 {name=l153 lab=vss}
C {devices/lab_pin.sym} 1420 640 0 0 {name=l154 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 800 0 0 {name=MPQB_1
l=0.13u
w=4u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 830 0 0 {name=l155 lab=qb_s1}
C {devices/lab_pin.sym} -20 800 0 0 {name=l156 lab=enb}
C {devices/lab_pin.sym} 20 770 0 0 {name=l157 lab=qb_s0}
C {devices/lab_pin.sym} 20 800 0 0 {name=l158 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 800 0 0 {name=MNQB_1
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 770 0 0 {name=l159 lab=qb}
C {devices/lab_pin.sym} 180 800 0 0 {name=l160 lab=enb}
C {devices/lab_pin.sym} 220 830 0 0 {name=l161 lab=vss}
C {devices/lab_pin.sym} 220 800 0 0 {name=l162 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 800 0 0 {name=MPQB_2
l=0.13u
w=4u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 420 830 0 0 {name=l163 lab=qb}
C {devices/lab_pin.sym} 380 800 0 0 {name=l164 lab=q}
C {devices/lab_pin.sym} 420 770 0 0 {name=l165 lab=qb_s1}
C {devices/lab_pin.sym} 420 800 0 0 {name=l166 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 800 0 0 {name=MNQB_2
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 770 0 0 {name=l167 lab=qb}
C {devices/lab_pin.sym} 580 800 0 0 {name=l168 lab=q}
C {devices/lab_pin.sym} 620 830 0 0 {name=l169 lab=vss}
C {devices/lab_pin.sym} 620 800 0 0 {name=l170 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 800 0 0 {name=MPD_0
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 830 0 0 {name=l171 lab=db}
C {devices/lab_pin.sym} 780 800 0 0 {name=l172 lab=eni}
C {devices/lab_pin.sym} 820 770 0 0 {name=l173 lab=vdd}
C {devices/lab_pin.sym} 820 800 0 0 {name=l174 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 800 0 0 {name=MND_0
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 770 0 0 {name=l175 lab=d_s0}
C {devices/lab_pin.sym} 980 800 0 0 {name=l176 lab=eni}
C {devices/lab_pin.sym} 1020 830 0 0 {name=l177 lab=vss}
C {devices/lab_pin.sym} 1020 800 0 0 {name=l178 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1200 800 0 0 {name=MPD_1
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 830 0 0 {name=l179 lab=db}
C {devices/lab_pin.sym} 1180 800 0 0 {name=l180 lab=q}
C {devices/lab_pin.sym} 1220 770 0 0 {name=l181 lab=vdd}
C {devices/lab_pin.sym} 1220 800 0 0 {name=l182 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 800 0 0 {name=MND_1
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 770 0 0 {name=l183 lab=db}
C {devices/lab_pin.sym} 1380 800 0 0 {name=l184 lab=q}
C {devices/lab_pin.sym} 1420 830 0 0 {name=l185 lab=d_s0}
C {devices/lab_pin.sym} 1420 800 0 0 {name=l186 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 960 0 0 {name=MPDRV
l=0.13u
w=16u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 990 0 0 {name=l187 lab=d}
C {devices/lab_pin.sym} -20 960 0 0 {name=l188 lab=db}
C {devices/lab_pin.sym} 20 930 0 0 {name=l189 lab=vdd}
C {devices/lab_pin.sym} 20 960 0 0 {name=l190 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 960 0 0 {name=MNDRV
l=0.13u
w=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 930 0 0 {name=l191 lab=d}
C {devices/lab_pin.sym} 180 960 0 0 {name=l192 lab=db}
C {devices/lab_pin.sym} 220 990 0 0 {name=l193 lab=vss}
C {devices/lab_pin.sym} 220 960 0 0 {name=l194 lab=vss}
C {sg13g2_pr/rppd.sym} 400 960 0 0 {name=RT
w=0.5u
l=62u
body=vss
b=0
m=1
model=rppd
spiceprefix=X
}
C {devices/lab_pin.sym} 400 930 0 0 {name=l195 lab=d}
C {devices/lab_pin.sym} 400 990 0 0 {name=l196 lab=vc}
C {sg13g2_pr/cap_cmim.sym} 600 960 0 0 {name=CT
w=18u
l=18u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 600 930 0 0 {name=l197 lab=vc}
C {devices/lab_pin.sym} 600 990 0 0 {name=l198 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 800 960 0 0 {name=MNDIS
l=0.13u
w=4u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 930 0 0 {name=l199 lab=vc}
C {devices/lab_pin.sym} 780 960 0 0 {name=l200 lab=enb}
C {devices/lab_pin.sym} 820 990 0 0 {name=l201 lab=vss}
C {devices/lab_pin.sym} 820 960 0 0 {name=l202 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1000 960 0 0 {name=MPCK
l=0.13u
w=4u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 990 0 0 {name=l203 lab=clk}
C {devices/lab_pin.sym} 980 960 0 0 {name=l204 lab=db}
C {devices/lab_pin.sym} 1020 930 0 0 {name=l205 lab=vdd}
C {devices/lab_pin.sym} 1020 960 0 0 {name=l206 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 960 0 0 {name=MNCK
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 930 0 0 {name=l207 lab=clk}
C {devices/lab_pin.sym} 1180 960 0 0 {name=l208 lab=db}
C {devices/lab_pin.sym} 1220 990 0 0 {name=l209 lab=vss}
C {devices/lab_pin.sym} 1220 960 0 0 {name=l210 lab=vss}
