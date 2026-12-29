v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 0 0 0 {name=p0 lab=vdd}
C {devices/iopin.sym} -200 40 0 0 {name=p1 lab=vss}
C {devices/ipin.sym} -200 80 0 0 {name=p2 lab=en}
C {devices/opin.sym} -200 120 0 0 {name=p3 lab=eni}
C {devices/opin.sym} -200 160 0 0 {name=p4 lab=enb}
C {devices/opin.sym} -200 200 0 0 {name=p5 lab=pbias}
C {devices/opin.sym} -200 240 0 0 {name=p6 lab=nbias}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=MPEN1
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 20 30 0 0 {name=l1 lab=enb}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 lab=en}
C {devices/lab_pin.sym} 20 -30 0 0 {name=l3 lab=vdd}
C {devices/lab_pin.sym} 20 0 0 0 {name=l4 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 0 0 0 {name=MNEN1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 -30 0 0 {name=l5 lab=enb}
C {devices/lab_pin.sym} 180 0 0 0 {name=l6 lab=en}
C {devices/lab_pin.sym} 220 30 0 0 {name=l7 lab=vss}
C {devices/lab_pin.sym} 220 0 0 0 {name=l8 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 0 0 0 {name=MPEN2
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 420 30 0 0 {name=l9 lab=eni}
C {devices/lab_pin.sym} 380 0 0 0 {name=l10 lab=enb}
C {devices/lab_pin.sym} 420 -30 0 0 {name=l11 lab=vdd}
C {devices/lab_pin.sym} 420 0 0 0 {name=l12 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 0 0 0 {name=MNEN2
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 -30 0 0 {name=l13 lab=eni}
C {devices/lab_pin.sym} 580 0 0 0 {name=l14 lab=enb}
C {devices/lab_pin.sym} 620 30 0 0 {name=l15 lab=vss}
C {devices/lab_pin.sym} 620 0 0 0 {name=l16 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 0 0 0 {name=MP1
l=0.5u
w=4u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 30 0 0 {name=l17 lab=pbias}
C {devices/lab_pin.sym} 780 0 0 0 {name=l18 lab=pbias}
C {devices/lab_pin.sym} 820 -30 0 0 {name=l19 lab=vdd}
C {devices/lab_pin.sym} 820 0 0 0 {name=l20 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1000 0 0 0 {name=MP2
l=0.5u
w=4u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 30 0 0 {name=l21 lab=nbias}
C {devices/lab_pin.sym} 980 0 0 0 {name=l22 lab=pbias}
C {devices/lab_pin.sym} 1020 -30 0 0 {name=l23 lab=vdd}
C {devices/lab_pin.sym} 1020 0 0 0 {name=l24 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 0 0 0 {name=MN1
l=0.5u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 -30 0 0 {name=l25 lab=nbias}
C {devices/lab_pin.sym} 1180 0 0 0 {name=l26 lab=nbias}
C {devices/lab_pin.sym} 1220 30 0 0 {name=l27 lab=vss}
C {devices/lab_pin.sym} 1220 0 0 0 {name=l28 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 0 0 0 {name=MN2
l=0.5u
w=8u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 -30 0 0 {name=l29 lab=pbias}
C {devices/lab_pin.sym} 1380 0 0 0 {name=l30 lab=nbias}
C {devices/lab_pin.sym} 1420 30 0 0 {name=l31 lab=rs}
C {devices/lab_pin.sym} 1420 0 0 0 {name=l32 lab=vss}
C {sg13g2_pr/rppd.sym} 0 160 0 0 {name=RS
w=1u
l=36u
body=vss
b=0
m=1
model=rppd
spiceprefix=X
}
C {devices/lab_pin.sym} 0 130 0 0 {name=l33 lab=rs}
C {devices/lab_pin.sym} 0 190 0 0 {name=l34 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 200 160 0 0 {name=MPOFF
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 190 0 0 {name=l35 lab=pbias}
C {devices/lab_pin.sym} 180 160 0 0 {name=l36 lab=eni}
C {devices/lab_pin.sym} 220 130 0 0 {name=l37 lab=vdd}
C {devices/lab_pin.sym} 220 160 0 0 {name=l38 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 160 0 0 {name=MNOFF
l=0.13u
w=2u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 420 130 0 0 {name=l39 lab=nbias}
C {devices/lab_pin.sym} 380 160 0 0 {name=l40 lab=enb}
C {devices/lab_pin.sym} 420 190 0 0 {name=l41 lab=vss}
C {devices/lab_pin.sym} 420 160 0 0 {name=l42 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 600 160 0 0 {name=MPST2
l=10u
w=0.3u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 190 0 0 {name=l43 lab=st_p}
C {devices/lab_pin.sym} 580 160 0 0 {name=l44 lab=vss}
C {devices/lab_pin.sym} 620 130 0 0 {name=l45 lab=vdd}
C {devices/lab_pin.sym} 620 160 0 0 {name=l46 lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 160 0 0 {name=MPST1
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_pmos
spiceprefix=X
}
C {devices/lab_pin.sym} 820 190 0 0 {name=l47 lab=st}
C {devices/lab_pin.sym} 780 160 0 0 {name=l48 lab=enb}
C {devices/lab_pin.sym} 820 130 0 0 {name=l49 lab=st_p}
C {devices/lab_pin.sym} 820 160 0 0 {name=l50 lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 160 0 0 {name=MNDET
l=0.5u
w=5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 130 0 0 {name=l51 lab=st}
C {devices/lab_pin.sym} 980 160 0 0 {name=l52 lab=nbias}
C {devices/lab_pin.sym} 1020 190 0 0 {name=l53 lab=vss}
C {devices/lab_pin.sym} 1020 160 0 0 {name=l54 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 160 0 0 {name=MNSTOFF
l=0.13u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1220 130 0 0 {name=l55 lab=st}
C {devices/lab_pin.sym} 1180 160 0 0 {name=l56 lab=enb}
C {devices/lab_pin.sym} 1220 190 0 0 {name=l57 lab=vss}
C {devices/lab_pin.sym} 1220 160 0 0 {name=l58 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 160 0 0 {name=MNINJ
l=0.5u
w=1u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 130 0 0 {name=l59 lab=pbias}
C {devices/lab_pin.sym} 1380 160 0 0 {name=l60 lab=st}
C {devices/lab_pin.sym} 1420 190 0 0 {name=l61 lab=vss}
C {devices/lab_pin.sym} 1420 160 0 0 {name=l62 lab=vss}
