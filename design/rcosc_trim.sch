v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
E {}
C {devices/iopin.sym} -200 0 0 0 {name=p0 lab=vc}
C {devices/iopin.sym} -200 40 0 0 {name=p1 lab=vss}
C {devices/ipin.sym} -200 80 0 0 {name=p2 lab=tc0}
C {devices/ipin.sym} -200 120 0 0 {name=p3 lab=tc1}
C {devices/ipin.sym} -200 160 0 0 {name=p4 lab=tc2}
C {devices/ipin.sym} -200 200 0 0 {name=p5 lab=tc3}
C {devices/ipin.sym} -200 240 0 0 {name=p6 lab=tc4}
C {devices/ipin.sym} -200 280 0 0 {name=p7 lab=tc5}
C {devices/ipin.sym} -200 320 0 0 {name=p8 lab=tc6}
C {devices/ipin.sym} -200 360 0 0 {name=p9 lab=tc7}
C {devices/ipin.sym} -200 400 0 0 {name=p10 lab=tc8}
C {devices/ipin.sym} -200 440 0 0 {name=p11 lab=tc9}
C {devices/ipin.sym} -200 480 0 0 {name=p12 lab=tc10}
C {devices/ipin.sym} -200 520 0 0 {name=p13 lab=tc11}
C {devices/ipin.sym} -200 560 0 0 {name=p14 lab=tc12}
C {devices/ipin.sym} -200 600 0 0 {name=p15 lab=tc13}
C {devices/ipin.sym} -200 640 0 0 {name=p16 lab=tc14}
C {devices/ipin.sym} -200 680 0 0 {name=p17 lab=tc15}
C {devices/ipin.sym} -200 720 0 0 {name=p18 lab=tc16}
C {devices/ipin.sym} -200 760 0 0 {name=p19 lab=tc17}
C {devices/ipin.sym} -200 800 0 0 {name=p20 lab=tc18}
C {devices/ipin.sym} -200 840 0 0 {name=p21 lab=tc19}
C {devices/ipin.sym} -200 880 0 0 {name=p22 lab=tc20}
C {devices/ipin.sym} -200 920 0 0 {name=p23 lab=tc21}
C {devices/ipin.sym} -200 960 0 0 {name=p24 lab=tc22}
C {devices/ipin.sym} -200 1000 0 0 {name=p25 lab=tc23}
C {devices/ipin.sym} -200 1040 0 0 {name=p26 lab=tc24}
C {devices/ipin.sym} -200 1080 0 0 {name=p27 lab=tc25}
C {devices/ipin.sym} -200 1120 0 0 {name=p28 lab=tc26}
C {devices/ipin.sym} -200 1160 0 0 {name=p29 lab=tc27}
C {devices/ipin.sym} -200 1200 0 0 {name=p30 lab=tc28}
C {devices/ipin.sym} -200 1240 0 0 {name=p31 lab=tc29}
C {devices/ipin.sym} -200 1280 0 0 {name=p32 lab=tc30}
C {devices/ipin.sym} -200 1320 0 0 {name=p33 lab=tf0}
C {devices/ipin.sym} -200 1360 0 0 {name=p34 lab=tf1}
C {devices/ipin.sym} -200 1400 0 0 {name=p35 lab=tf2}
C {devices/ipin.sym} -200 1440 0 0 {name=p36 lab=tf3}
C {devices/ipin.sym} -200 1480 0 0 {name=p37 lab=tf4}
C {devices/ipin.sym} -200 1520 0 0 {name=p38 lab=tf5}
C {devices/ipin.sym} -200 1560 0 0 {name=p39 lab=tf6}
C {devices/ipin.sym} -200 1600 0 0 {name=p40 lab=tf7}
C {devices/ipin.sym} -200 1640 0 0 {name=p41 lab=tf8}
C {devices/ipin.sym} -200 1680 0 0 {name=p42 lab=tf9}
C {devices/ipin.sym} -200 1720 0 0 {name=p43 lab=tf10}
C {devices/ipin.sym} -200 1760 0 0 {name=p44 lab=tf11}
C {devices/ipin.sym} -200 1800 0 0 {name=p45 lab=tf12}
C {devices/ipin.sym} -200 1840 0 0 {name=p46 lab=tf13}
C {devices/ipin.sym} -200 1880 0 0 {name=p47 lab=tf14}
C {sg13g2_pr/cap_cmim.sym} 0 0 0 0 {name=CC0_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 -30 0 0 {name=l1 lab=vc}
C {devices/lab_pin.sym} 0 30 0 0 {name=l2 lab=nc0_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 0 0 0 {name=MNC0_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 -30 0 0 {name=l3 lab=nc0_0}
C {devices/lab_pin.sym} 180 0 0 0 {name=l4 lab=tc0}
C {devices/lab_pin.sym} 220 30 0 0 {name=l5 lab=vss}
C {devices/lab_pin.sym} 220 0 0 0 {name=l6 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 0 0 0 {name=CC0_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 -30 0 0 {name=l7 lab=vc}
C {devices/lab_pin.sym} 400 30 0 0 {name=l8 lab=nc0_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 0 0 0 {name=MNC0_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 -30 0 0 {name=l9 lab=nc0_1}
C {devices/lab_pin.sym} 580 0 0 0 {name=l10 lab=tc0}
C {devices/lab_pin.sym} 620 30 0 0 {name=l11 lab=vss}
C {devices/lab_pin.sym} 620 0 0 0 {name=l12 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 0 0 0 {name=CC0_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 -30 0 0 {name=l13 lab=vc}
C {devices/lab_pin.sym} 800 30 0 0 {name=l14 lab=nc0_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 0 0 0 {name=MNC0_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 -30 0 0 {name=l15 lab=nc0_2}
C {devices/lab_pin.sym} 980 0 0 0 {name=l16 lab=tc0}
C {devices/lab_pin.sym} 1020 30 0 0 {name=l17 lab=vss}
C {devices/lab_pin.sym} 1020 0 0 0 {name=l18 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 0 0 0 {name=CC0_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 -30 0 0 {name=l19 lab=vc}
C {devices/lab_pin.sym} 1200 30 0 0 {name=l20 lab=nc0_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 0 0 0 {name=MNC0_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 -30 0 0 {name=l21 lab=nc0_3}
C {devices/lab_pin.sym} 1380 0 0 0 {name=l22 lab=tc0}
C {devices/lab_pin.sym} 1420 30 0 0 {name=l23 lab=vss}
C {devices/lab_pin.sym} 1420 0 0 0 {name=l24 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 160 0 0 {name=CC0_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 130 0 0 {name=l25 lab=vc}
C {devices/lab_pin.sym} 0 190 0 0 {name=l26 lab=nc0_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 160 0 0 {name=MNC0_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 130 0 0 {name=l27 lab=nc0_4}
C {devices/lab_pin.sym} 180 160 0 0 {name=l28 lab=tc0}
C {devices/lab_pin.sym} 220 190 0 0 {name=l29 lab=vss}
C {devices/lab_pin.sym} 220 160 0 0 {name=l30 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 160 0 0 {name=CC0_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 130 0 0 {name=l31 lab=vc}
C {devices/lab_pin.sym} 400 190 0 0 {name=l32 lab=nc0_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 160 0 0 {name=MNC0_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 130 0 0 {name=l33 lab=nc0_5}
C {devices/lab_pin.sym} 580 160 0 0 {name=l34 lab=tc0}
C {devices/lab_pin.sym} 620 190 0 0 {name=l35 lab=vss}
C {devices/lab_pin.sym} 620 160 0 0 {name=l36 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 160 0 0 {name=CC0_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 130 0 0 {name=l37 lab=vc}
C {devices/lab_pin.sym} 800 190 0 0 {name=l38 lab=nc0_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 160 0 0 {name=MNC0_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 130 0 0 {name=l39 lab=nc0_6}
C {devices/lab_pin.sym} 980 160 0 0 {name=l40 lab=tc0}
C {devices/lab_pin.sym} 1020 190 0 0 {name=l41 lab=vss}
C {devices/lab_pin.sym} 1020 160 0 0 {name=l42 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 160 0 0 {name=CC0_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 130 0 0 {name=l43 lab=vc}
C {devices/lab_pin.sym} 1200 190 0 0 {name=l44 lab=nc0_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 160 0 0 {name=MNC0_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 130 0 0 {name=l45 lab=nc0_7}
C {devices/lab_pin.sym} 1380 160 0 0 {name=l46 lab=tc0}
C {devices/lab_pin.sym} 1420 190 0 0 {name=l47 lab=vss}
C {devices/lab_pin.sym} 1420 160 0 0 {name=l48 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 320 0 0 {name=CC0_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 290 0 0 {name=l49 lab=vc}
C {devices/lab_pin.sym} 0 350 0 0 {name=l50 lab=nc0_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 320 0 0 {name=MNC0_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 290 0 0 {name=l51 lab=nc0_8}
C {devices/lab_pin.sym} 180 320 0 0 {name=l52 lab=tc0}
C {devices/lab_pin.sym} 220 350 0 0 {name=l53 lab=vss}
C {devices/lab_pin.sym} 220 320 0 0 {name=l54 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 320 0 0 {name=CC0_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 290 0 0 {name=l55 lab=vc}
C {devices/lab_pin.sym} 400 350 0 0 {name=l56 lab=nc0_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 320 0 0 {name=MNC0_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 290 0 0 {name=l57 lab=nc0_9}
C {devices/lab_pin.sym} 580 320 0 0 {name=l58 lab=tc0}
C {devices/lab_pin.sym} 620 350 0 0 {name=l59 lab=vss}
C {devices/lab_pin.sym} 620 320 0 0 {name=l60 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 320 0 0 {name=CC0_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 290 0 0 {name=l61 lab=vc}
C {devices/lab_pin.sym} 800 350 0 0 {name=l62 lab=nc0_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 320 0 0 {name=MNC0_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 290 0 0 {name=l63 lab=nc0_10}
C {devices/lab_pin.sym} 980 320 0 0 {name=l64 lab=tc0}
C {devices/lab_pin.sym} 1020 350 0 0 {name=l65 lab=vss}
C {devices/lab_pin.sym} 1020 320 0 0 {name=l66 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 320 0 0 {name=CC0_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 290 0 0 {name=l67 lab=vc}
C {devices/lab_pin.sym} 1200 350 0 0 {name=l68 lab=nc0_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 320 0 0 {name=MNC0_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 290 0 0 {name=l69 lab=nc0_11}
C {devices/lab_pin.sym} 1380 320 0 0 {name=l70 lab=tc0}
C {devices/lab_pin.sym} 1420 350 0 0 {name=l71 lab=vss}
C {devices/lab_pin.sym} 1420 320 0 0 {name=l72 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 480 0 0 {name=CC0_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 450 0 0 {name=l73 lab=vc}
C {devices/lab_pin.sym} 0 510 0 0 {name=l74 lab=nc0_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 480 0 0 {name=MNC0_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 450 0 0 {name=l75 lab=nc0_12}
C {devices/lab_pin.sym} 180 480 0 0 {name=l76 lab=tc0}
C {devices/lab_pin.sym} 220 510 0 0 {name=l77 lab=vss}
C {devices/lab_pin.sym} 220 480 0 0 {name=l78 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 480 0 0 {name=CC0_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 450 0 0 {name=l79 lab=vc}
C {devices/lab_pin.sym} 400 510 0 0 {name=l80 lab=nc0_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 480 0 0 {name=MNC0_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 450 0 0 {name=l81 lab=nc0_13}
C {devices/lab_pin.sym} 580 480 0 0 {name=l82 lab=tc0}
C {devices/lab_pin.sym} 620 510 0 0 {name=l83 lab=vss}
C {devices/lab_pin.sym} 620 480 0 0 {name=l84 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 480 0 0 {name=CC0_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 450 0 0 {name=l85 lab=vc}
C {devices/lab_pin.sym} 800 510 0 0 {name=l86 lab=nc0_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 480 0 0 {name=MNC0_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 450 0 0 {name=l87 lab=nc0_14}
C {devices/lab_pin.sym} 980 480 0 0 {name=l88 lab=tc0}
C {devices/lab_pin.sym} 1020 510 0 0 {name=l89 lab=vss}
C {devices/lab_pin.sym} 1020 480 0 0 {name=l90 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 480 0 0 {name=CC0_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 450 0 0 {name=l91 lab=vc}
C {devices/lab_pin.sym} 1200 510 0 0 {name=l92 lab=nc0_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 480 0 0 {name=MNC0_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 450 0 0 {name=l93 lab=nc0_15}
C {devices/lab_pin.sym} 1380 480 0 0 {name=l94 lab=tc0}
C {devices/lab_pin.sym} 1420 510 0 0 {name=l95 lab=vss}
C {devices/lab_pin.sym} 1420 480 0 0 {name=l96 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 640 0 0 {name=CC1_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 610 0 0 {name=l97 lab=vc}
C {devices/lab_pin.sym} 0 670 0 0 {name=l98 lab=nc1_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 640 0 0 {name=MNC1_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 610 0 0 {name=l99 lab=nc1_0}
C {devices/lab_pin.sym} 180 640 0 0 {name=l100 lab=tc1}
C {devices/lab_pin.sym} 220 670 0 0 {name=l101 lab=vss}
C {devices/lab_pin.sym} 220 640 0 0 {name=l102 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 640 0 0 {name=CC1_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 610 0 0 {name=l103 lab=vc}
C {devices/lab_pin.sym} 400 670 0 0 {name=l104 lab=nc1_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 640 0 0 {name=MNC1_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 610 0 0 {name=l105 lab=nc1_1}
C {devices/lab_pin.sym} 580 640 0 0 {name=l106 lab=tc1}
C {devices/lab_pin.sym} 620 670 0 0 {name=l107 lab=vss}
C {devices/lab_pin.sym} 620 640 0 0 {name=l108 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 640 0 0 {name=CC1_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 610 0 0 {name=l109 lab=vc}
C {devices/lab_pin.sym} 800 670 0 0 {name=l110 lab=nc1_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 640 0 0 {name=MNC1_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 610 0 0 {name=l111 lab=nc1_2}
C {devices/lab_pin.sym} 980 640 0 0 {name=l112 lab=tc1}
C {devices/lab_pin.sym} 1020 670 0 0 {name=l113 lab=vss}
C {devices/lab_pin.sym} 1020 640 0 0 {name=l114 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 640 0 0 {name=CC1_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 610 0 0 {name=l115 lab=vc}
C {devices/lab_pin.sym} 1200 670 0 0 {name=l116 lab=nc1_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 640 0 0 {name=MNC1_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 610 0 0 {name=l117 lab=nc1_3}
C {devices/lab_pin.sym} 1380 640 0 0 {name=l118 lab=tc1}
C {devices/lab_pin.sym} 1420 670 0 0 {name=l119 lab=vss}
C {devices/lab_pin.sym} 1420 640 0 0 {name=l120 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 800 0 0 {name=CC1_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 770 0 0 {name=l121 lab=vc}
C {devices/lab_pin.sym} 0 830 0 0 {name=l122 lab=nc1_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 800 0 0 {name=MNC1_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 770 0 0 {name=l123 lab=nc1_4}
C {devices/lab_pin.sym} 180 800 0 0 {name=l124 lab=tc1}
C {devices/lab_pin.sym} 220 830 0 0 {name=l125 lab=vss}
C {devices/lab_pin.sym} 220 800 0 0 {name=l126 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 800 0 0 {name=CC1_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 770 0 0 {name=l127 lab=vc}
C {devices/lab_pin.sym} 400 830 0 0 {name=l128 lab=nc1_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 800 0 0 {name=MNC1_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 770 0 0 {name=l129 lab=nc1_5}
C {devices/lab_pin.sym} 580 800 0 0 {name=l130 lab=tc1}
C {devices/lab_pin.sym} 620 830 0 0 {name=l131 lab=vss}
C {devices/lab_pin.sym} 620 800 0 0 {name=l132 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 800 0 0 {name=CC1_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 770 0 0 {name=l133 lab=vc}
C {devices/lab_pin.sym} 800 830 0 0 {name=l134 lab=nc1_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 800 0 0 {name=MNC1_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 770 0 0 {name=l135 lab=nc1_6}
C {devices/lab_pin.sym} 980 800 0 0 {name=l136 lab=tc1}
C {devices/lab_pin.sym} 1020 830 0 0 {name=l137 lab=vss}
C {devices/lab_pin.sym} 1020 800 0 0 {name=l138 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 800 0 0 {name=CC1_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 770 0 0 {name=l139 lab=vc}
C {devices/lab_pin.sym} 1200 830 0 0 {name=l140 lab=nc1_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 800 0 0 {name=MNC1_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 770 0 0 {name=l141 lab=nc1_7}
C {devices/lab_pin.sym} 1380 800 0 0 {name=l142 lab=tc1}
C {devices/lab_pin.sym} 1420 830 0 0 {name=l143 lab=vss}
C {devices/lab_pin.sym} 1420 800 0 0 {name=l144 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 960 0 0 {name=CC1_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 930 0 0 {name=l145 lab=vc}
C {devices/lab_pin.sym} 0 990 0 0 {name=l146 lab=nc1_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 960 0 0 {name=MNC1_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 930 0 0 {name=l147 lab=nc1_8}
C {devices/lab_pin.sym} 180 960 0 0 {name=l148 lab=tc1}
C {devices/lab_pin.sym} 220 990 0 0 {name=l149 lab=vss}
C {devices/lab_pin.sym} 220 960 0 0 {name=l150 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 960 0 0 {name=CC1_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 930 0 0 {name=l151 lab=vc}
C {devices/lab_pin.sym} 400 990 0 0 {name=l152 lab=nc1_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 960 0 0 {name=MNC1_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 930 0 0 {name=l153 lab=nc1_9}
C {devices/lab_pin.sym} 580 960 0 0 {name=l154 lab=tc1}
C {devices/lab_pin.sym} 620 990 0 0 {name=l155 lab=vss}
C {devices/lab_pin.sym} 620 960 0 0 {name=l156 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 960 0 0 {name=CC1_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 930 0 0 {name=l157 lab=vc}
C {devices/lab_pin.sym} 800 990 0 0 {name=l158 lab=nc1_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 960 0 0 {name=MNC1_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 930 0 0 {name=l159 lab=nc1_10}
C {devices/lab_pin.sym} 980 960 0 0 {name=l160 lab=tc1}
C {devices/lab_pin.sym} 1020 990 0 0 {name=l161 lab=vss}
C {devices/lab_pin.sym} 1020 960 0 0 {name=l162 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 960 0 0 {name=CC1_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 930 0 0 {name=l163 lab=vc}
C {devices/lab_pin.sym} 1200 990 0 0 {name=l164 lab=nc1_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 960 0 0 {name=MNC1_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 930 0 0 {name=l165 lab=nc1_11}
C {devices/lab_pin.sym} 1380 960 0 0 {name=l166 lab=tc1}
C {devices/lab_pin.sym} 1420 990 0 0 {name=l167 lab=vss}
C {devices/lab_pin.sym} 1420 960 0 0 {name=l168 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 1120 0 0 {name=CC1_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 1090 0 0 {name=l169 lab=vc}
C {devices/lab_pin.sym} 0 1150 0 0 {name=l170 lab=nc1_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 1120 0 0 {name=MNC1_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 1090 0 0 {name=l171 lab=nc1_12}
C {devices/lab_pin.sym} 180 1120 0 0 {name=l172 lab=tc1}
C {devices/lab_pin.sym} 220 1150 0 0 {name=l173 lab=vss}
C {devices/lab_pin.sym} 220 1120 0 0 {name=l174 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 1120 0 0 {name=CC1_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 1090 0 0 {name=l175 lab=vc}
C {devices/lab_pin.sym} 400 1150 0 0 {name=l176 lab=nc1_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 1120 0 0 {name=MNC1_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 1090 0 0 {name=l177 lab=nc1_13}
C {devices/lab_pin.sym} 580 1120 0 0 {name=l178 lab=tc1}
C {devices/lab_pin.sym} 620 1150 0 0 {name=l179 lab=vss}
C {devices/lab_pin.sym} 620 1120 0 0 {name=l180 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 1120 0 0 {name=CC1_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 1090 0 0 {name=l181 lab=vc}
C {devices/lab_pin.sym} 800 1150 0 0 {name=l182 lab=nc1_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 1120 0 0 {name=MNC1_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 1090 0 0 {name=l183 lab=nc1_14}
C {devices/lab_pin.sym} 980 1120 0 0 {name=l184 lab=tc1}
C {devices/lab_pin.sym} 1020 1150 0 0 {name=l185 lab=vss}
C {devices/lab_pin.sym} 1020 1120 0 0 {name=l186 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 1120 0 0 {name=CC1_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 1090 0 0 {name=l187 lab=vc}
C {devices/lab_pin.sym} 1200 1150 0 0 {name=l188 lab=nc1_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 1120 0 0 {name=MNC1_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 1090 0 0 {name=l189 lab=nc1_15}
C {devices/lab_pin.sym} 1380 1120 0 0 {name=l190 lab=tc1}
C {devices/lab_pin.sym} 1420 1150 0 0 {name=l191 lab=vss}
C {devices/lab_pin.sym} 1420 1120 0 0 {name=l192 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 1280 0 0 {name=CC2_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 1250 0 0 {name=l193 lab=vc}
C {devices/lab_pin.sym} 0 1310 0 0 {name=l194 lab=nc2_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 1280 0 0 {name=MNC2_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 1250 0 0 {name=l195 lab=nc2_0}
C {devices/lab_pin.sym} 180 1280 0 0 {name=l196 lab=tc2}
C {devices/lab_pin.sym} 220 1310 0 0 {name=l197 lab=vss}
C {devices/lab_pin.sym} 220 1280 0 0 {name=l198 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 1280 0 0 {name=CC2_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 1250 0 0 {name=l199 lab=vc}
C {devices/lab_pin.sym} 400 1310 0 0 {name=l200 lab=nc2_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 1280 0 0 {name=MNC2_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 1250 0 0 {name=l201 lab=nc2_1}
C {devices/lab_pin.sym} 580 1280 0 0 {name=l202 lab=tc2}
C {devices/lab_pin.sym} 620 1310 0 0 {name=l203 lab=vss}
C {devices/lab_pin.sym} 620 1280 0 0 {name=l204 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 1280 0 0 {name=CC2_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 1250 0 0 {name=l205 lab=vc}
C {devices/lab_pin.sym} 800 1310 0 0 {name=l206 lab=nc2_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 1280 0 0 {name=MNC2_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 1250 0 0 {name=l207 lab=nc2_2}
C {devices/lab_pin.sym} 980 1280 0 0 {name=l208 lab=tc2}
C {devices/lab_pin.sym} 1020 1310 0 0 {name=l209 lab=vss}
C {devices/lab_pin.sym} 1020 1280 0 0 {name=l210 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 1280 0 0 {name=CC2_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 1250 0 0 {name=l211 lab=vc}
C {devices/lab_pin.sym} 1200 1310 0 0 {name=l212 lab=nc2_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 1280 0 0 {name=MNC2_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 1250 0 0 {name=l213 lab=nc2_3}
C {devices/lab_pin.sym} 1380 1280 0 0 {name=l214 lab=tc2}
C {devices/lab_pin.sym} 1420 1310 0 0 {name=l215 lab=vss}
C {devices/lab_pin.sym} 1420 1280 0 0 {name=l216 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 1440 0 0 {name=CC2_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 1410 0 0 {name=l217 lab=vc}
C {devices/lab_pin.sym} 0 1470 0 0 {name=l218 lab=nc2_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 1440 0 0 {name=MNC2_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 1410 0 0 {name=l219 lab=nc2_4}
C {devices/lab_pin.sym} 180 1440 0 0 {name=l220 lab=tc2}
C {devices/lab_pin.sym} 220 1470 0 0 {name=l221 lab=vss}
C {devices/lab_pin.sym} 220 1440 0 0 {name=l222 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 1440 0 0 {name=CC2_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 1410 0 0 {name=l223 lab=vc}
C {devices/lab_pin.sym} 400 1470 0 0 {name=l224 lab=nc2_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 1440 0 0 {name=MNC2_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 1410 0 0 {name=l225 lab=nc2_5}
C {devices/lab_pin.sym} 580 1440 0 0 {name=l226 lab=tc2}
C {devices/lab_pin.sym} 620 1470 0 0 {name=l227 lab=vss}
C {devices/lab_pin.sym} 620 1440 0 0 {name=l228 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 1440 0 0 {name=CC2_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 1410 0 0 {name=l229 lab=vc}
C {devices/lab_pin.sym} 800 1470 0 0 {name=l230 lab=nc2_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 1440 0 0 {name=MNC2_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 1410 0 0 {name=l231 lab=nc2_6}
C {devices/lab_pin.sym} 980 1440 0 0 {name=l232 lab=tc2}
C {devices/lab_pin.sym} 1020 1470 0 0 {name=l233 lab=vss}
C {devices/lab_pin.sym} 1020 1440 0 0 {name=l234 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 1440 0 0 {name=CC2_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 1410 0 0 {name=l235 lab=vc}
C {devices/lab_pin.sym} 1200 1470 0 0 {name=l236 lab=nc2_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 1440 0 0 {name=MNC2_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 1410 0 0 {name=l237 lab=nc2_7}
C {devices/lab_pin.sym} 1380 1440 0 0 {name=l238 lab=tc2}
C {devices/lab_pin.sym} 1420 1470 0 0 {name=l239 lab=vss}
C {devices/lab_pin.sym} 1420 1440 0 0 {name=l240 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 1600 0 0 {name=CC2_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 1570 0 0 {name=l241 lab=vc}
C {devices/lab_pin.sym} 0 1630 0 0 {name=l242 lab=nc2_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 1600 0 0 {name=MNC2_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 1570 0 0 {name=l243 lab=nc2_8}
C {devices/lab_pin.sym} 180 1600 0 0 {name=l244 lab=tc2}
C {devices/lab_pin.sym} 220 1630 0 0 {name=l245 lab=vss}
C {devices/lab_pin.sym} 220 1600 0 0 {name=l246 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 1600 0 0 {name=CC2_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 1570 0 0 {name=l247 lab=vc}
C {devices/lab_pin.sym} 400 1630 0 0 {name=l248 lab=nc2_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 1600 0 0 {name=MNC2_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 1570 0 0 {name=l249 lab=nc2_9}
C {devices/lab_pin.sym} 580 1600 0 0 {name=l250 lab=tc2}
C {devices/lab_pin.sym} 620 1630 0 0 {name=l251 lab=vss}
C {devices/lab_pin.sym} 620 1600 0 0 {name=l252 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 1600 0 0 {name=CC2_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 1570 0 0 {name=l253 lab=vc}
C {devices/lab_pin.sym} 800 1630 0 0 {name=l254 lab=nc2_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 1600 0 0 {name=MNC2_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 1570 0 0 {name=l255 lab=nc2_10}
C {devices/lab_pin.sym} 980 1600 0 0 {name=l256 lab=tc2}
C {devices/lab_pin.sym} 1020 1630 0 0 {name=l257 lab=vss}
C {devices/lab_pin.sym} 1020 1600 0 0 {name=l258 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 1600 0 0 {name=CC2_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 1570 0 0 {name=l259 lab=vc}
C {devices/lab_pin.sym} 1200 1630 0 0 {name=l260 lab=nc2_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 1600 0 0 {name=MNC2_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 1570 0 0 {name=l261 lab=nc2_11}
C {devices/lab_pin.sym} 1380 1600 0 0 {name=l262 lab=tc2}
C {devices/lab_pin.sym} 1420 1630 0 0 {name=l263 lab=vss}
C {devices/lab_pin.sym} 1420 1600 0 0 {name=l264 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 1760 0 0 {name=CC2_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 1730 0 0 {name=l265 lab=vc}
C {devices/lab_pin.sym} 0 1790 0 0 {name=l266 lab=nc2_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 1760 0 0 {name=MNC2_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 1730 0 0 {name=l267 lab=nc2_12}
C {devices/lab_pin.sym} 180 1760 0 0 {name=l268 lab=tc2}
C {devices/lab_pin.sym} 220 1790 0 0 {name=l269 lab=vss}
C {devices/lab_pin.sym} 220 1760 0 0 {name=l270 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 1760 0 0 {name=CC2_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 1730 0 0 {name=l271 lab=vc}
C {devices/lab_pin.sym} 400 1790 0 0 {name=l272 lab=nc2_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 1760 0 0 {name=MNC2_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 1730 0 0 {name=l273 lab=nc2_13}
C {devices/lab_pin.sym} 580 1760 0 0 {name=l274 lab=tc2}
C {devices/lab_pin.sym} 620 1790 0 0 {name=l275 lab=vss}
C {devices/lab_pin.sym} 620 1760 0 0 {name=l276 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 1760 0 0 {name=CC2_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 1730 0 0 {name=l277 lab=vc}
C {devices/lab_pin.sym} 800 1790 0 0 {name=l278 lab=nc2_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 1760 0 0 {name=MNC2_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 1730 0 0 {name=l279 lab=nc2_14}
C {devices/lab_pin.sym} 980 1760 0 0 {name=l280 lab=tc2}
C {devices/lab_pin.sym} 1020 1790 0 0 {name=l281 lab=vss}
C {devices/lab_pin.sym} 1020 1760 0 0 {name=l282 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 1760 0 0 {name=CC2_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 1730 0 0 {name=l283 lab=vc}
C {devices/lab_pin.sym} 1200 1790 0 0 {name=l284 lab=nc2_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 1760 0 0 {name=MNC2_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 1730 0 0 {name=l285 lab=nc2_15}
C {devices/lab_pin.sym} 1380 1760 0 0 {name=l286 lab=tc2}
C {devices/lab_pin.sym} 1420 1790 0 0 {name=l287 lab=vss}
C {devices/lab_pin.sym} 1420 1760 0 0 {name=l288 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 1920 0 0 {name=CC3_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 1890 0 0 {name=l289 lab=vc}
C {devices/lab_pin.sym} 0 1950 0 0 {name=l290 lab=nc3_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 1920 0 0 {name=MNC3_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 1890 0 0 {name=l291 lab=nc3_0}
C {devices/lab_pin.sym} 180 1920 0 0 {name=l292 lab=tc3}
C {devices/lab_pin.sym} 220 1950 0 0 {name=l293 lab=vss}
C {devices/lab_pin.sym} 220 1920 0 0 {name=l294 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 1920 0 0 {name=CC3_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 1890 0 0 {name=l295 lab=vc}
C {devices/lab_pin.sym} 400 1950 0 0 {name=l296 lab=nc3_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 1920 0 0 {name=MNC3_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 1890 0 0 {name=l297 lab=nc3_1}
C {devices/lab_pin.sym} 580 1920 0 0 {name=l298 lab=tc3}
C {devices/lab_pin.sym} 620 1950 0 0 {name=l299 lab=vss}
C {devices/lab_pin.sym} 620 1920 0 0 {name=l300 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 1920 0 0 {name=CC3_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 1890 0 0 {name=l301 lab=vc}
C {devices/lab_pin.sym} 800 1950 0 0 {name=l302 lab=nc3_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 1920 0 0 {name=MNC3_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 1890 0 0 {name=l303 lab=nc3_2}
C {devices/lab_pin.sym} 980 1920 0 0 {name=l304 lab=tc3}
C {devices/lab_pin.sym} 1020 1950 0 0 {name=l305 lab=vss}
C {devices/lab_pin.sym} 1020 1920 0 0 {name=l306 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 1920 0 0 {name=CC3_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 1890 0 0 {name=l307 lab=vc}
C {devices/lab_pin.sym} 1200 1950 0 0 {name=l308 lab=nc3_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 1920 0 0 {name=MNC3_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 1890 0 0 {name=l309 lab=nc3_3}
C {devices/lab_pin.sym} 1380 1920 0 0 {name=l310 lab=tc3}
C {devices/lab_pin.sym} 1420 1950 0 0 {name=l311 lab=vss}
C {devices/lab_pin.sym} 1420 1920 0 0 {name=l312 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 2080 0 0 {name=CC3_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 2050 0 0 {name=l313 lab=vc}
C {devices/lab_pin.sym} 0 2110 0 0 {name=l314 lab=nc3_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 2080 0 0 {name=MNC3_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 2050 0 0 {name=l315 lab=nc3_4}
C {devices/lab_pin.sym} 180 2080 0 0 {name=l316 lab=tc3}
C {devices/lab_pin.sym} 220 2110 0 0 {name=l317 lab=vss}
C {devices/lab_pin.sym} 220 2080 0 0 {name=l318 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 2080 0 0 {name=CC3_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 2050 0 0 {name=l319 lab=vc}
C {devices/lab_pin.sym} 400 2110 0 0 {name=l320 lab=nc3_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 2080 0 0 {name=MNC3_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 2050 0 0 {name=l321 lab=nc3_5}
C {devices/lab_pin.sym} 580 2080 0 0 {name=l322 lab=tc3}
C {devices/lab_pin.sym} 620 2110 0 0 {name=l323 lab=vss}
C {devices/lab_pin.sym} 620 2080 0 0 {name=l324 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 2080 0 0 {name=CC3_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 2050 0 0 {name=l325 lab=vc}
C {devices/lab_pin.sym} 800 2110 0 0 {name=l326 lab=nc3_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 2080 0 0 {name=MNC3_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 2050 0 0 {name=l327 lab=nc3_6}
C {devices/lab_pin.sym} 980 2080 0 0 {name=l328 lab=tc3}
C {devices/lab_pin.sym} 1020 2110 0 0 {name=l329 lab=vss}
C {devices/lab_pin.sym} 1020 2080 0 0 {name=l330 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 2080 0 0 {name=CC3_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 2050 0 0 {name=l331 lab=vc}
C {devices/lab_pin.sym} 1200 2110 0 0 {name=l332 lab=nc3_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 2080 0 0 {name=MNC3_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 2050 0 0 {name=l333 lab=nc3_7}
C {devices/lab_pin.sym} 1380 2080 0 0 {name=l334 lab=tc3}
C {devices/lab_pin.sym} 1420 2110 0 0 {name=l335 lab=vss}
C {devices/lab_pin.sym} 1420 2080 0 0 {name=l336 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 2240 0 0 {name=CC3_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 2210 0 0 {name=l337 lab=vc}
C {devices/lab_pin.sym} 0 2270 0 0 {name=l338 lab=nc3_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 2240 0 0 {name=MNC3_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 2210 0 0 {name=l339 lab=nc3_8}
C {devices/lab_pin.sym} 180 2240 0 0 {name=l340 lab=tc3}
C {devices/lab_pin.sym} 220 2270 0 0 {name=l341 lab=vss}
C {devices/lab_pin.sym} 220 2240 0 0 {name=l342 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 2240 0 0 {name=CC3_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 2210 0 0 {name=l343 lab=vc}
C {devices/lab_pin.sym} 400 2270 0 0 {name=l344 lab=nc3_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 2240 0 0 {name=MNC3_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 2210 0 0 {name=l345 lab=nc3_9}
C {devices/lab_pin.sym} 580 2240 0 0 {name=l346 lab=tc3}
C {devices/lab_pin.sym} 620 2270 0 0 {name=l347 lab=vss}
C {devices/lab_pin.sym} 620 2240 0 0 {name=l348 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 2240 0 0 {name=CC3_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 2210 0 0 {name=l349 lab=vc}
C {devices/lab_pin.sym} 800 2270 0 0 {name=l350 lab=nc3_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 2240 0 0 {name=MNC3_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 2210 0 0 {name=l351 lab=nc3_10}
C {devices/lab_pin.sym} 980 2240 0 0 {name=l352 lab=tc3}
C {devices/lab_pin.sym} 1020 2270 0 0 {name=l353 lab=vss}
C {devices/lab_pin.sym} 1020 2240 0 0 {name=l354 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 2240 0 0 {name=CC3_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 2210 0 0 {name=l355 lab=vc}
C {devices/lab_pin.sym} 1200 2270 0 0 {name=l356 lab=nc3_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 2240 0 0 {name=MNC3_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 2210 0 0 {name=l357 lab=nc3_11}
C {devices/lab_pin.sym} 1380 2240 0 0 {name=l358 lab=tc3}
C {devices/lab_pin.sym} 1420 2270 0 0 {name=l359 lab=vss}
C {devices/lab_pin.sym} 1420 2240 0 0 {name=l360 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 2400 0 0 {name=CC3_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 2370 0 0 {name=l361 lab=vc}
C {devices/lab_pin.sym} 0 2430 0 0 {name=l362 lab=nc3_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 2400 0 0 {name=MNC3_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 2370 0 0 {name=l363 lab=nc3_12}
C {devices/lab_pin.sym} 180 2400 0 0 {name=l364 lab=tc3}
C {devices/lab_pin.sym} 220 2430 0 0 {name=l365 lab=vss}
C {devices/lab_pin.sym} 220 2400 0 0 {name=l366 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 2400 0 0 {name=CC3_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 2370 0 0 {name=l367 lab=vc}
C {devices/lab_pin.sym} 400 2430 0 0 {name=l368 lab=nc3_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 2400 0 0 {name=MNC3_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 2370 0 0 {name=l369 lab=nc3_13}
C {devices/lab_pin.sym} 580 2400 0 0 {name=l370 lab=tc3}
C {devices/lab_pin.sym} 620 2430 0 0 {name=l371 lab=vss}
C {devices/lab_pin.sym} 620 2400 0 0 {name=l372 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 2400 0 0 {name=CC3_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 2370 0 0 {name=l373 lab=vc}
C {devices/lab_pin.sym} 800 2430 0 0 {name=l374 lab=nc3_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 2400 0 0 {name=MNC3_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 2370 0 0 {name=l375 lab=nc3_14}
C {devices/lab_pin.sym} 980 2400 0 0 {name=l376 lab=tc3}
C {devices/lab_pin.sym} 1020 2430 0 0 {name=l377 lab=vss}
C {devices/lab_pin.sym} 1020 2400 0 0 {name=l378 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 2400 0 0 {name=CC3_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 2370 0 0 {name=l379 lab=vc}
C {devices/lab_pin.sym} 1200 2430 0 0 {name=l380 lab=nc3_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 2400 0 0 {name=MNC3_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 2370 0 0 {name=l381 lab=nc3_15}
C {devices/lab_pin.sym} 1380 2400 0 0 {name=l382 lab=tc3}
C {devices/lab_pin.sym} 1420 2430 0 0 {name=l383 lab=vss}
C {devices/lab_pin.sym} 1420 2400 0 0 {name=l384 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 2560 0 0 {name=CC4_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 2530 0 0 {name=l385 lab=vc}
C {devices/lab_pin.sym} 0 2590 0 0 {name=l386 lab=nc4_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 2560 0 0 {name=MNC4_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 2530 0 0 {name=l387 lab=nc4_0}
C {devices/lab_pin.sym} 180 2560 0 0 {name=l388 lab=tc4}
C {devices/lab_pin.sym} 220 2590 0 0 {name=l389 lab=vss}
C {devices/lab_pin.sym} 220 2560 0 0 {name=l390 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 2560 0 0 {name=CC4_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 2530 0 0 {name=l391 lab=vc}
C {devices/lab_pin.sym} 400 2590 0 0 {name=l392 lab=nc4_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 2560 0 0 {name=MNC4_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 2530 0 0 {name=l393 lab=nc4_1}
C {devices/lab_pin.sym} 580 2560 0 0 {name=l394 lab=tc4}
C {devices/lab_pin.sym} 620 2590 0 0 {name=l395 lab=vss}
C {devices/lab_pin.sym} 620 2560 0 0 {name=l396 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 2560 0 0 {name=CC4_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 2530 0 0 {name=l397 lab=vc}
C {devices/lab_pin.sym} 800 2590 0 0 {name=l398 lab=nc4_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 2560 0 0 {name=MNC4_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 2530 0 0 {name=l399 lab=nc4_2}
C {devices/lab_pin.sym} 980 2560 0 0 {name=l400 lab=tc4}
C {devices/lab_pin.sym} 1020 2590 0 0 {name=l401 lab=vss}
C {devices/lab_pin.sym} 1020 2560 0 0 {name=l402 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 2560 0 0 {name=CC4_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 2530 0 0 {name=l403 lab=vc}
C {devices/lab_pin.sym} 1200 2590 0 0 {name=l404 lab=nc4_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 2560 0 0 {name=MNC4_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 2530 0 0 {name=l405 lab=nc4_3}
C {devices/lab_pin.sym} 1380 2560 0 0 {name=l406 lab=tc4}
C {devices/lab_pin.sym} 1420 2590 0 0 {name=l407 lab=vss}
C {devices/lab_pin.sym} 1420 2560 0 0 {name=l408 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 2720 0 0 {name=CC4_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 2690 0 0 {name=l409 lab=vc}
C {devices/lab_pin.sym} 0 2750 0 0 {name=l410 lab=nc4_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 2720 0 0 {name=MNC4_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 2690 0 0 {name=l411 lab=nc4_4}
C {devices/lab_pin.sym} 180 2720 0 0 {name=l412 lab=tc4}
C {devices/lab_pin.sym} 220 2750 0 0 {name=l413 lab=vss}
C {devices/lab_pin.sym} 220 2720 0 0 {name=l414 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 2720 0 0 {name=CC4_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 2690 0 0 {name=l415 lab=vc}
C {devices/lab_pin.sym} 400 2750 0 0 {name=l416 lab=nc4_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 2720 0 0 {name=MNC4_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 2690 0 0 {name=l417 lab=nc4_5}
C {devices/lab_pin.sym} 580 2720 0 0 {name=l418 lab=tc4}
C {devices/lab_pin.sym} 620 2750 0 0 {name=l419 lab=vss}
C {devices/lab_pin.sym} 620 2720 0 0 {name=l420 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 2720 0 0 {name=CC4_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 2690 0 0 {name=l421 lab=vc}
C {devices/lab_pin.sym} 800 2750 0 0 {name=l422 lab=nc4_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 2720 0 0 {name=MNC4_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 2690 0 0 {name=l423 lab=nc4_6}
C {devices/lab_pin.sym} 980 2720 0 0 {name=l424 lab=tc4}
C {devices/lab_pin.sym} 1020 2750 0 0 {name=l425 lab=vss}
C {devices/lab_pin.sym} 1020 2720 0 0 {name=l426 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 2720 0 0 {name=CC4_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 2690 0 0 {name=l427 lab=vc}
C {devices/lab_pin.sym} 1200 2750 0 0 {name=l428 lab=nc4_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 2720 0 0 {name=MNC4_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 2690 0 0 {name=l429 lab=nc4_7}
C {devices/lab_pin.sym} 1380 2720 0 0 {name=l430 lab=tc4}
C {devices/lab_pin.sym} 1420 2750 0 0 {name=l431 lab=vss}
C {devices/lab_pin.sym} 1420 2720 0 0 {name=l432 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 2880 0 0 {name=CC4_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 2850 0 0 {name=l433 lab=vc}
C {devices/lab_pin.sym} 0 2910 0 0 {name=l434 lab=nc4_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 2880 0 0 {name=MNC4_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 2850 0 0 {name=l435 lab=nc4_8}
C {devices/lab_pin.sym} 180 2880 0 0 {name=l436 lab=tc4}
C {devices/lab_pin.sym} 220 2910 0 0 {name=l437 lab=vss}
C {devices/lab_pin.sym} 220 2880 0 0 {name=l438 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 2880 0 0 {name=CC4_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 2850 0 0 {name=l439 lab=vc}
C {devices/lab_pin.sym} 400 2910 0 0 {name=l440 lab=nc4_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 2880 0 0 {name=MNC4_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 2850 0 0 {name=l441 lab=nc4_9}
C {devices/lab_pin.sym} 580 2880 0 0 {name=l442 lab=tc4}
C {devices/lab_pin.sym} 620 2910 0 0 {name=l443 lab=vss}
C {devices/lab_pin.sym} 620 2880 0 0 {name=l444 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 2880 0 0 {name=CC4_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 2850 0 0 {name=l445 lab=vc}
C {devices/lab_pin.sym} 800 2910 0 0 {name=l446 lab=nc4_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 2880 0 0 {name=MNC4_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 2850 0 0 {name=l447 lab=nc4_10}
C {devices/lab_pin.sym} 980 2880 0 0 {name=l448 lab=tc4}
C {devices/lab_pin.sym} 1020 2910 0 0 {name=l449 lab=vss}
C {devices/lab_pin.sym} 1020 2880 0 0 {name=l450 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 2880 0 0 {name=CC4_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 2850 0 0 {name=l451 lab=vc}
C {devices/lab_pin.sym} 1200 2910 0 0 {name=l452 lab=nc4_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 2880 0 0 {name=MNC4_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 2850 0 0 {name=l453 lab=nc4_11}
C {devices/lab_pin.sym} 1380 2880 0 0 {name=l454 lab=tc4}
C {devices/lab_pin.sym} 1420 2910 0 0 {name=l455 lab=vss}
C {devices/lab_pin.sym} 1420 2880 0 0 {name=l456 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 3040 0 0 {name=CC4_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 3010 0 0 {name=l457 lab=vc}
C {devices/lab_pin.sym} 0 3070 0 0 {name=l458 lab=nc4_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 3040 0 0 {name=MNC4_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 3010 0 0 {name=l459 lab=nc4_12}
C {devices/lab_pin.sym} 180 3040 0 0 {name=l460 lab=tc4}
C {devices/lab_pin.sym} 220 3070 0 0 {name=l461 lab=vss}
C {devices/lab_pin.sym} 220 3040 0 0 {name=l462 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 3040 0 0 {name=CC4_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 3010 0 0 {name=l463 lab=vc}
C {devices/lab_pin.sym} 400 3070 0 0 {name=l464 lab=nc4_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 3040 0 0 {name=MNC4_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 3010 0 0 {name=l465 lab=nc4_13}
C {devices/lab_pin.sym} 580 3040 0 0 {name=l466 lab=tc4}
C {devices/lab_pin.sym} 620 3070 0 0 {name=l467 lab=vss}
C {devices/lab_pin.sym} 620 3040 0 0 {name=l468 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 3040 0 0 {name=CC4_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 3010 0 0 {name=l469 lab=vc}
C {devices/lab_pin.sym} 800 3070 0 0 {name=l470 lab=nc4_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 3040 0 0 {name=MNC4_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 3010 0 0 {name=l471 lab=nc4_14}
C {devices/lab_pin.sym} 980 3040 0 0 {name=l472 lab=tc4}
C {devices/lab_pin.sym} 1020 3070 0 0 {name=l473 lab=vss}
C {devices/lab_pin.sym} 1020 3040 0 0 {name=l474 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 3040 0 0 {name=CC4_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 3010 0 0 {name=l475 lab=vc}
C {devices/lab_pin.sym} 1200 3070 0 0 {name=l476 lab=nc4_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 3040 0 0 {name=MNC4_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 3010 0 0 {name=l477 lab=nc4_15}
C {devices/lab_pin.sym} 1380 3040 0 0 {name=l478 lab=tc4}
C {devices/lab_pin.sym} 1420 3070 0 0 {name=l479 lab=vss}
C {devices/lab_pin.sym} 1420 3040 0 0 {name=l480 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 3200 0 0 {name=CC5_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 3170 0 0 {name=l481 lab=vc}
C {devices/lab_pin.sym} 0 3230 0 0 {name=l482 lab=nc5_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 3200 0 0 {name=MNC5_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 3170 0 0 {name=l483 lab=nc5_0}
C {devices/lab_pin.sym} 180 3200 0 0 {name=l484 lab=tc5}
C {devices/lab_pin.sym} 220 3230 0 0 {name=l485 lab=vss}
C {devices/lab_pin.sym} 220 3200 0 0 {name=l486 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 3200 0 0 {name=CC5_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 3170 0 0 {name=l487 lab=vc}
C {devices/lab_pin.sym} 400 3230 0 0 {name=l488 lab=nc5_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 3200 0 0 {name=MNC5_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 3170 0 0 {name=l489 lab=nc5_1}
C {devices/lab_pin.sym} 580 3200 0 0 {name=l490 lab=tc5}
C {devices/lab_pin.sym} 620 3230 0 0 {name=l491 lab=vss}
C {devices/lab_pin.sym} 620 3200 0 0 {name=l492 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 3200 0 0 {name=CC5_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 3170 0 0 {name=l493 lab=vc}
C {devices/lab_pin.sym} 800 3230 0 0 {name=l494 lab=nc5_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 3200 0 0 {name=MNC5_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 3170 0 0 {name=l495 lab=nc5_2}
C {devices/lab_pin.sym} 980 3200 0 0 {name=l496 lab=tc5}
C {devices/lab_pin.sym} 1020 3230 0 0 {name=l497 lab=vss}
C {devices/lab_pin.sym} 1020 3200 0 0 {name=l498 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 3200 0 0 {name=CC5_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 3170 0 0 {name=l499 lab=vc}
C {devices/lab_pin.sym} 1200 3230 0 0 {name=l500 lab=nc5_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 3200 0 0 {name=MNC5_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 3170 0 0 {name=l501 lab=nc5_3}
C {devices/lab_pin.sym} 1380 3200 0 0 {name=l502 lab=tc5}
C {devices/lab_pin.sym} 1420 3230 0 0 {name=l503 lab=vss}
C {devices/lab_pin.sym} 1420 3200 0 0 {name=l504 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 3360 0 0 {name=CC5_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 3330 0 0 {name=l505 lab=vc}
C {devices/lab_pin.sym} 0 3390 0 0 {name=l506 lab=nc5_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 3360 0 0 {name=MNC5_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 3330 0 0 {name=l507 lab=nc5_4}
C {devices/lab_pin.sym} 180 3360 0 0 {name=l508 lab=tc5}
C {devices/lab_pin.sym} 220 3390 0 0 {name=l509 lab=vss}
C {devices/lab_pin.sym} 220 3360 0 0 {name=l510 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 3360 0 0 {name=CC5_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 3330 0 0 {name=l511 lab=vc}
C {devices/lab_pin.sym} 400 3390 0 0 {name=l512 lab=nc5_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 3360 0 0 {name=MNC5_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 3330 0 0 {name=l513 lab=nc5_5}
C {devices/lab_pin.sym} 580 3360 0 0 {name=l514 lab=tc5}
C {devices/lab_pin.sym} 620 3390 0 0 {name=l515 lab=vss}
C {devices/lab_pin.sym} 620 3360 0 0 {name=l516 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 3360 0 0 {name=CC5_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 3330 0 0 {name=l517 lab=vc}
C {devices/lab_pin.sym} 800 3390 0 0 {name=l518 lab=nc5_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 3360 0 0 {name=MNC5_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 3330 0 0 {name=l519 lab=nc5_6}
C {devices/lab_pin.sym} 980 3360 0 0 {name=l520 lab=tc5}
C {devices/lab_pin.sym} 1020 3390 0 0 {name=l521 lab=vss}
C {devices/lab_pin.sym} 1020 3360 0 0 {name=l522 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 3360 0 0 {name=CC5_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 3330 0 0 {name=l523 lab=vc}
C {devices/lab_pin.sym} 1200 3390 0 0 {name=l524 lab=nc5_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 3360 0 0 {name=MNC5_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 3330 0 0 {name=l525 lab=nc5_7}
C {devices/lab_pin.sym} 1380 3360 0 0 {name=l526 lab=tc5}
C {devices/lab_pin.sym} 1420 3390 0 0 {name=l527 lab=vss}
C {devices/lab_pin.sym} 1420 3360 0 0 {name=l528 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 3520 0 0 {name=CC5_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 3490 0 0 {name=l529 lab=vc}
C {devices/lab_pin.sym} 0 3550 0 0 {name=l530 lab=nc5_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 3520 0 0 {name=MNC5_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 3490 0 0 {name=l531 lab=nc5_8}
C {devices/lab_pin.sym} 180 3520 0 0 {name=l532 lab=tc5}
C {devices/lab_pin.sym} 220 3550 0 0 {name=l533 lab=vss}
C {devices/lab_pin.sym} 220 3520 0 0 {name=l534 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 3520 0 0 {name=CC5_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 3490 0 0 {name=l535 lab=vc}
C {devices/lab_pin.sym} 400 3550 0 0 {name=l536 lab=nc5_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 3520 0 0 {name=MNC5_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 3490 0 0 {name=l537 lab=nc5_9}
C {devices/lab_pin.sym} 580 3520 0 0 {name=l538 lab=tc5}
C {devices/lab_pin.sym} 620 3550 0 0 {name=l539 lab=vss}
C {devices/lab_pin.sym} 620 3520 0 0 {name=l540 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 3520 0 0 {name=CC5_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 3490 0 0 {name=l541 lab=vc}
C {devices/lab_pin.sym} 800 3550 0 0 {name=l542 lab=nc5_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 3520 0 0 {name=MNC5_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 3490 0 0 {name=l543 lab=nc5_10}
C {devices/lab_pin.sym} 980 3520 0 0 {name=l544 lab=tc5}
C {devices/lab_pin.sym} 1020 3550 0 0 {name=l545 lab=vss}
C {devices/lab_pin.sym} 1020 3520 0 0 {name=l546 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 3520 0 0 {name=CC5_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 3490 0 0 {name=l547 lab=vc}
C {devices/lab_pin.sym} 1200 3550 0 0 {name=l548 lab=nc5_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 3520 0 0 {name=MNC5_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 3490 0 0 {name=l549 lab=nc5_11}
C {devices/lab_pin.sym} 1380 3520 0 0 {name=l550 lab=tc5}
C {devices/lab_pin.sym} 1420 3550 0 0 {name=l551 lab=vss}
C {devices/lab_pin.sym} 1420 3520 0 0 {name=l552 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 3680 0 0 {name=CC5_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 3650 0 0 {name=l553 lab=vc}
C {devices/lab_pin.sym} 0 3710 0 0 {name=l554 lab=nc5_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 3680 0 0 {name=MNC5_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 3650 0 0 {name=l555 lab=nc5_12}
C {devices/lab_pin.sym} 180 3680 0 0 {name=l556 lab=tc5}
C {devices/lab_pin.sym} 220 3710 0 0 {name=l557 lab=vss}
C {devices/lab_pin.sym} 220 3680 0 0 {name=l558 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 3680 0 0 {name=CC5_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 3650 0 0 {name=l559 lab=vc}
C {devices/lab_pin.sym} 400 3710 0 0 {name=l560 lab=nc5_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 3680 0 0 {name=MNC5_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 3650 0 0 {name=l561 lab=nc5_13}
C {devices/lab_pin.sym} 580 3680 0 0 {name=l562 lab=tc5}
C {devices/lab_pin.sym} 620 3710 0 0 {name=l563 lab=vss}
C {devices/lab_pin.sym} 620 3680 0 0 {name=l564 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 3680 0 0 {name=CC5_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 3650 0 0 {name=l565 lab=vc}
C {devices/lab_pin.sym} 800 3710 0 0 {name=l566 lab=nc5_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 3680 0 0 {name=MNC5_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 3650 0 0 {name=l567 lab=nc5_14}
C {devices/lab_pin.sym} 980 3680 0 0 {name=l568 lab=tc5}
C {devices/lab_pin.sym} 1020 3710 0 0 {name=l569 lab=vss}
C {devices/lab_pin.sym} 1020 3680 0 0 {name=l570 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 3680 0 0 {name=CC5_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 3650 0 0 {name=l571 lab=vc}
C {devices/lab_pin.sym} 1200 3710 0 0 {name=l572 lab=nc5_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 3680 0 0 {name=MNC5_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 3650 0 0 {name=l573 lab=nc5_15}
C {devices/lab_pin.sym} 1380 3680 0 0 {name=l574 lab=tc5}
C {devices/lab_pin.sym} 1420 3710 0 0 {name=l575 lab=vss}
C {devices/lab_pin.sym} 1420 3680 0 0 {name=l576 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 3840 0 0 {name=CC6_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 3810 0 0 {name=l577 lab=vc}
C {devices/lab_pin.sym} 0 3870 0 0 {name=l578 lab=nc6_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 3840 0 0 {name=MNC6_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 3810 0 0 {name=l579 lab=nc6_0}
C {devices/lab_pin.sym} 180 3840 0 0 {name=l580 lab=tc6}
C {devices/lab_pin.sym} 220 3870 0 0 {name=l581 lab=vss}
C {devices/lab_pin.sym} 220 3840 0 0 {name=l582 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 3840 0 0 {name=CC6_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 3810 0 0 {name=l583 lab=vc}
C {devices/lab_pin.sym} 400 3870 0 0 {name=l584 lab=nc6_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 3840 0 0 {name=MNC6_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 3810 0 0 {name=l585 lab=nc6_1}
C {devices/lab_pin.sym} 580 3840 0 0 {name=l586 lab=tc6}
C {devices/lab_pin.sym} 620 3870 0 0 {name=l587 lab=vss}
C {devices/lab_pin.sym} 620 3840 0 0 {name=l588 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 3840 0 0 {name=CC6_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 3810 0 0 {name=l589 lab=vc}
C {devices/lab_pin.sym} 800 3870 0 0 {name=l590 lab=nc6_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 3840 0 0 {name=MNC6_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 3810 0 0 {name=l591 lab=nc6_2}
C {devices/lab_pin.sym} 980 3840 0 0 {name=l592 lab=tc6}
C {devices/lab_pin.sym} 1020 3870 0 0 {name=l593 lab=vss}
C {devices/lab_pin.sym} 1020 3840 0 0 {name=l594 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 3840 0 0 {name=CC6_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 3810 0 0 {name=l595 lab=vc}
C {devices/lab_pin.sym} 1200 3870 0 0 {name=l596 lab=nc6_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 3840 0 0 {name=MNC6_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 3810 0 0 {name=l597 lab=nc6_3}
C {devices/lab_pin.sym} 1380 3840 0 0 {name=l598 lab=tc6}
C {devices/lab_pin.sym} 1420 3870 0 0 {name=l599 lab=vss}
C {devices/lab_pin.sym} 1420 3840 0 0 {name=l600 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 4000 0 0 {name=CC6_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 3970 0 0 {name=l601 lab=vc}
C {devices/lab_pin.sym} 0 4030 0 0 {name=l602 lab=nc6_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 4000 0 0 {name=MNC6_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 3970 0 0 {name=l603 lab=nc6_4}
C {devices/lab_pin.sym} 180 4000 0 0 {name=l604 lab=tc6}
C {devices/lab_pin.sym} 220 4030 0 0 {name=l605 lab=vss}
C {devices/lab_pin.sym} 220 4000 0 0 {name=l606 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 4000 0 0 {name=CC6_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 3970 0 0 {name=l607 lab=vc}
C {devices/lab_pin.sym} 400 4030 0 0 {name=l608 lab=nc6_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 4000 0 0 {name=MNC6_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 3970 0 0 {name=l609 lab=nc6_5}
C {devices/lab_pin.sym} 580 4000 0 0 {name=l610 lab=tc6}
C {devices/lab_pin.sym} 620 4030 0 0 {name=l611 lab=vss}
C {devices/lab_pin.sym} 620 4000 0 0 {name=l612 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 4000 0 0 {name=CC6_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 3970 0 0 {name=l613 lab=vc}
C {devices/lab_pin.sym} 800 4030 0 0 {name=l614 lab=nc6_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 4000 0 0 {name=MNC6_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 3970 0 0 {name=l615 lab=nc6_6}
C {devices/lab_pin.sym} 980 4000 0 0 {name=l616 lab=tc6}
C {devices/lab_pin.sym} 1020 4030 0 0 {name=l617 lab=vss}
C {devices/lab_pin.sym} 1020 4000 0 0 {name=l618 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 4000 0 0 {name=CC6_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 3970 0 0 {name=l619 lab=vc}
C {devices/lab_pin.sym} 1200 4030 0 0 {name=l620 lab=nc6_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 4000 0 0 {name=MNC6_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 3970 0 0 {name=l621 lab=nc6_7}
C {devices/lab_pin.sym} 1380 4000 0 0 {name=l622 lab=tc6}
C {devices/lab_pin.sym} 1420 4030 0 0 {name=l623 lab=vss}
C {devices/lab_pin.sym} 1420 4000 0 0 {name=l624 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 4160 0 0 {name=CC6_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 4130 0 0 {name=l625 lab=vc}
C {devices/lab_pin.sym} 0 4190 0 0 {name=l626 lab=nc6_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 4160 0 0 {name=MNC6_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 4130 0 0 {name=l627 lab=nc6_8}
C {devices/lab_pin.sym} 180 4160 0 0 {name=l628 lab=tc6}
C {devices/lab_pin.sym} 220 4190 0 0 {name=l629 lab=vss}
C {devices/lab_pin.sym} 220 4160 0 0 {name=l630 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 4160 0 0 {name=CC6_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 4130 0 0 {name=l631 lab=vc}
C {devices/lab_pin.sym} 400 4190 0 0 {name=l632 lab=nc6_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 4160 0 0 {name=MNC6_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 4130 0 0 {name=l633 lab=nc6_9}
C {devices/lab_pin.sym} 580 4160 0 0 {name=l634 lab=tc6}
C {devices/lab_pin.sym} 620 4190 0 0 {name=l635 lab=vss}
C {devices/lab_pin.sym} 620 4160 0 0 {name=l636 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 4160 0 0 {name=CC6_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 4130 0 0 {name=l637 lab=vc}
C {devices/lab_pin.sym} 800 4190 0 0 {name=l638 lab=nc6_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 4160 0 0 {name=MNC6_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 4130 0 0 {name=l639 lab=nc6_10}
C {devices/lab_pin.sym} 980 4160 0 0 {name=l640 lab=tc6}
C {devices/lab_pin.sym} 1020 4190 0 0 {name=l641 lab=vss}
C {devices/lab_pin.sym} 1020 4160 0 0 {name=l642 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 4160 0 0 {name=CC6_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 4130 0 0 {name=l643 lab=vc}
C {devices/lab_pin.sym} 1200 4190 0 0 {name=l644 lab=nc6_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 4160 0 0 {name=MNC6_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 4130 0 0 {name=l645 lab=nc6_11}
C {devices/lab_pin.sym} 1380 4160 0 0 {name=l646 lab=tc6}
C {devices/lab_pin.sym} 1420 4190 0 0 {name=l647 lab=vss}
C {devices/lab_pin.sym} 1420 4160 0 0 {name=l648 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 4320 0 0 {name=CC6_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 4290 0 0 {name=l649 lab=vc}
C {devices/lab_pin.sym} 0 4350 0 0 {name=l650 lab=nc6_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 4320 0 0 {name=MNC6_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 4290 0 0 {name=l651 lab=nc6_12}
C {devices/lab_pin.sym} 180 4320 0 0 {name=l652 lab=tc6}
C {devices/lab_pin.sym} 220 4350 0 0 {name=l653 lab=vss}
C {devices/lab_pin.sym} 220 4320 0 0 {name=l654 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 4320 0 0 {name=CC6_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 4290 0 0 {name=l655 lab=vc}
C {devices/lab_pin.sym} 400 4350 0 0 {name=l656 lab=nc6_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 4320 0 0 {name=MNC6_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 4290 0 0 {name=l657 lab=nc6_13}
C {devices/lab_pin.sym} 580 4320 0 0 {name=l658 lab=tc6}
C {devices/lab_pin.sym} 620 4350 0 0 {name=l659 lab=vss}
C {devices/lab_pin.sym} 620 4320 0 0 {name=l660 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 4320 0 0 {name=CC6_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 4290 0 0 {name=l661 lab=vc}
C {devices/lab_pin.sym} 800 4350 0 0 {name=l662 lab=nc6_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 4320 0 0 {name=MNC6_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 4290 0 0 {name=l663 lab=nc6_14}
C {devices/lab_pin.sym} 980 4320 0 0 {name=l664 lab=tc6}
C {devices/lab_pin.sym} 1020 4350 0 0 {name=l665 lab=vss}
C {devices/lab_pin.sym} 1020 4320 0 0 {name=l666 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 4320 0 0 {name=CC6_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 4290 0 0 {name=l667 lab=vc}
C {devices/lab_pin.sym} 1200 4350 0 0 {name=l668 lab=nc6_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 4320 0 0 {name=MNC6_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 4290 0 0 {name=l669 lab=nc6_15}
C {devices/lab_pin.sym} 1380 4320 0 0 {name=l670 lab=tc6}
C {devices/lab_pin.sym} 1420 4350 0 0 {name=l671 lab=vss}
C {devices/lab_pin.sym} 1420 4320 0 0 {name=l672 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 4480 0 0 {name=CC7_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 4450 0 0 {name=l673 lab=vc}
C {devices/lab_pin.sym} 0 4510 0 0 {name=l674 lab=nc7_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 4480 0 0 {name=MNC7_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 4450 0 0 {name=l675 lab=nc7_0}
C {devices/lab_pin.sym} 180 4480 0 0 {name=l676 lab=tc7}
C {devices/lab_pin.sym} 220 4510 0 0 {name=l677 lab=vss}
C {devices/lab_pin.sym} 220 4480 0 0 {name=l678 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 4480 0 0 {name=CC7_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 4450 0 0 {name=l679 lab=vc}
C {devices/lab_pin.sym} 400 4510 0 0 {name=l680 lab=nc7_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 4480 0 0 {name=MNC7_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 4450 0 0 {name=l681 lab=nc7_1}
C {devices/lab_pin.sym} 580 4480 0 0 {name=l682 lab=tc7}
C {devices/lab_pin.sym} 620 4510 0 0 {name=l683 lab=vss}
C {devices/lab_pin.sym} 620 4480 0 0 {name=l684 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 4480 0 0 {name=CC7_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 4450 0 0 {name=l685 lab=vc}
C {devices/lab_pin.sym} 800 4510 0 0 {name=l686 lab=nc7_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 4480 0 0 {name=MNC7_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 4450 0 0 {name=l687 lab=nc7_2}
C {devices/lab_pin.sym} 980 4480 0 0 {name=l688 lab=tc7}
C {devices/lab_pin.sym} 1020 4510 0 0 {name=l689 lab=vss}
C {devices/lab_pin.sym} 1020 4480 0 0 {name=l690 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 4480 0 0 {name=CC7_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 4450 0 0 {name=l691 lab=vc}
C {devices/lab_pin.sym} 1200 4510 0 0 {name=l692 lab=nc7_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 4480 0 0 {name=MNC7_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 4450 0 0 {name=l693 lab=nc7_3}
C {devices/lab_pin.sym} 1380 4480 0 0 {name=l694 lab=tc7}
C {devices/lab_pin.sym} 1420 4510 0 0 {name=l695 lab=vss}
C {devices/lab_pin.sym} 1420 4480 0 0 {name=l696 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 4640 0 0 {name=CC7_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 4610 0 0 {name=l697 lab=vc}
C {devices/lab_pin.sym} 0 4670 0 0 {name=l698 lab=nc7_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 4640 0 0 {name=MNC7_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 4610 0 0 {name=l699 lab=nc7_4}
C {devices/lab_pin.sym} 180 4640 0 0 {name=l700 lab=tc7}
C {devices/lab_pin.sym} 220 4670 0 0 {name=l701 lab=vss}
C {devices/lab_pin.sym} 220 4640 0 0 {name=l702 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 4640 0 0 {name=CC7_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 4610 0 0 {name=l703 lab=vc}
C {devices/lab_pin.sym} 400 4670 0 0 {name=l704 lab=nc7_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 4640 0 0 {name=MNC7_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 4610 0 0 {name=l705 lab=nc7_5}
C {devices/lab_pin.sym} 580 4640 0 0 {name=l706 lab=tc7}
C {devices/lab_pin.sym} 620 4670 0 0 {name=l707 lab=vss}
C {devices/lab_pin.sym} 620 4640 0 0 {name=l708 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 4640 0 0 {name=CC7_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 4610 0 0 {name=l709 lab=vc}
C {devices/lab_pin.sym} 800 4670 0 0 {name=l710 lab=nc7_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 4640 0 0 {name=MNC7_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 4610 0 0 {name=l711 lab=nc7_6}
C {devices/lab_pin.sym} 980 4640 0 0 {name=l712 lab=tc7}
C {devices/lab_pin.sym} 1020 4670 0 0 {name=l713 lab=vss}
C {devices/lab_pin.sym} 1020 4640 0 0 {name=l714 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 4640 0 0 {name=CC7_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 4610 0 0 {name=l715 lab=vc}
C {devices/lab_pin.sym} 1200 4670 0 0 {name=l716 lab=nc7_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 4640 0 0 {name=MNC7_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 4610 0 0 {name=l717 lab=nc7_7}
C {devices/lab_pin.sym} 1380 4640 0 0 {name=l718 lab=tc7}
C {devices/lab_pin.sym} 1420 4670 0 0 {name=l719 lab=vss}
C {devices/lab_pin.sym} 1420 4640 0 0 {name=l720 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 4800 0 0 {name=CC7_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 4770 0 0 {name=l721 lab=vc}
C {devices/lab_pin.sym} 0 4830 0 0 {name=l722 lab=nc7_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 4800 0 0 {name=MNC7_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 4770 0 0 {name=l723 lab=nc7_8}
C {devices/lab_pin.sym} 180 4800 0 0 {name=l724 lab=tc7}
C {devices/lab_pin.sym} 220 4830 0 0 {name=l725 lab=vss}
C {devices/lab_pin.sym} 220 4800 0 0 {name=l726 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 4800 0 0 {name=CC7_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 4770 0 0 {name=l727 lab=vc}
C {devices/lab_pin.sym} 400 4830 0 0 {name=l728 lab=nc7_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 4800 0 0 {name=MNC7_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 4770 0 0 {name=l729 lab=nc7_9}
C {devices/lab_pin.sym} 580 4800 0 0 {name=l730 lab=tc7}
C {devices/lab_pin.sym} 620 4830 0 0 {name=l731 lab=vss}
C {devices/lab_pin.sym} 620 4800 0 0 {name=l732 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 4800 0 0 {name=CC7_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 4770 0 0 {name=l733 lab=vc}
C {devices/lab_pin.sym} 800 4830 0 0 {name=l734 lab=nc7_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 4800 0 0 {name=MNC7_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 4770 0 0 {name=l735 lab=nc7_10}
C {devices/lab_pin.sym} 980 4800 0 0 {name=l736 lab=tc7}
C {devices/lab_pin.sym} 1020 4830 0 0 {name=l737 lab=vss}
C {devices/lab_pin.sym} 1020 4800 0 0 {name=l738 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 4800 0 0 {name=CC7_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 4770 0 0 {name=l739 lab=vc}
C {devices/lab_pin.sym} 1200 4830 0 0 {name=l740 lab=nc7_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 4800 0 0 {name=MNC7_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 4770 0 0 {name=l741 lab=nc7_11}
C {devices/lab_pin.sym} 1380 4800 0 0 {name=l742 lab=tc7}
C {devices/lab_pin.sym} 1420 4830 0 0 {name=l743 lab=vss}
C {devices/lab_pin.sym} 1420 4800 0 0 {name=l744 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 4960 0 0 {name=CC7_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 4930 0 0 {name=l745 lab=vc}
C {devices/lab_pin.sym} 0 4990 0 0 {name=l746 lab=nc7_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 4960 0 0 {name=MNC7_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 4930 0 0 {name=l747 lab=nc7_12}
C {devices/lab_pin.sym} 180 4960 0 0 {name=l748 lab=tc7}
C {devices/lab_pin.sym} 220 4990 0 0 {name=l749 lab=vss}
C {devices/lab_pin.sym} 220 4960 0 0 {name=l750 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 4960 0 0 {name=CC7_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 4930 0 0 {name=l751 lab=vc}
C {devices/lab_pin.sym} 400 4990 0 0 {name=l752 lab=nc7_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 4960 0 0 {name=MNC7_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 4930 0 0 {name=l753 lab=nc7_13}
C {devices/lab_pin.sym} 580 4960 0 0 {name=l754 lab=tc7}
C {devices/lab_pin.sym} 620 4990 0 0 {name=l755 lab=vss}
C {devices/lab_pin.sym} 620 4960 0 0 {name=l756 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 4960 0 0 {name=CC7_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 4930 0 0 {name=l757 lab=vc}
C {devices/lab_pin.sym} 800 4990 0 0 {name=l758 lab=nc7_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 4960 0 0 {name=MNC7_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 4930 0 0 {name=l759 lab=nc7_14}
C {devices/lab_pin.sym} 980 4960 0 0 {name=l760 lab=tc7}
C {devices/lab_pin.sym} 1020 4990 0 0 {name=l761 lab=vss}
C {devices/lab_pin.sym} 1020 4960 0 0 {name=l762 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 4960 0 0 {name=CC7_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 4930 0 0 {name=l763 lab=vc}
C {devices/lab_pin.sym} 1200 4990 0 0 {name=l764 lab=nc7_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 4960 0 0 {name=MNC7_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 4930 0 0 {name=l765 lab=nc7_15}
C {devices/lab_pin.sym} 1380 4960 0 0 {name=l766 lab=tc7}
C {devices/lab_pin.sym} 1420 4990 0 0 {name=l767 lab=vss}
C {devices/lab_pin.sym} 1420 4960 0 0 {name=l768 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 5120 0 0 {name=CC8_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 5090 0 0 {name=l769 lab=vc}
C {devices/lab_pin.sym} 0 5150 0 0 {name=l770 lab=nc8_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 5120 0 0 {name=MNC8_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 5090 0 0 {name=l771 lab=nc8_0}
C {devices/lab_pin.sym} 180 5120 0 0 {name=l772 lab=tc8}
C {devices/lab_pin.sym} 220 5150 0 0 {name=l773 lab=vss}
C {devices/lab_pin.sym} 220 5120 0 0 {name=l774 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 5120 0 0 {name=CC8_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 5090 0 0 {name=l775 lab=vc}
C {devices/lab_pin.sym} 400 5150 0 0 {name=l776 lab=nc8_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 5120 0 0 {name=MNC8_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 5090 0 0 {name=l777 lab=nc8_1}
C {devices/lab_pin.sym} 580 5120 0 0 {name=l778 lab=tc8}
C {devices/lab_pin.sym} 620 5150 0 0 {name=l779 lab=vss}
C {devices/lab_pin.sym} 620 5120 0 0 {name=l780 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 5120 0 0 {name=CC8_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 5090 0 0 {name=l781 lab=vc}
C {devices/lab_pin.sym} 800 5150 0 0 {name=l782 lab=nc8_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 5120 0 0 {name=MNC8_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 5090 0 0 {name=l783 lab=nc8_2}
C {devices/lab_pin.sym} 980 5120 0 0 {name=l784 lab=tc8}
C {devices/lab_pin.sym} 1020 5150 0 0 {name=l785 lab=vss}
C {devices/lab_pin.sym} 1020 5120 0 0 {name=l786 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 5120 0 0 {name=CC8_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 5090 0 0 {name=l787 lab=vc}
C {devices/lab_pin.sym} 1200 5150 0 0 {name=l788 lab=nc8_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 5120 0 0 {name=MNC8_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 5090 0 0 {name=l789 lab=nc8_3}
C {devices/lab_pin.sym} 1380 5120 0 0 {name=l790 lab=tc8}
C {devices/lab_pin.sym} 1420 5150 0 0 {name=l791 lab=vss}
C {devices/lab_pin.sym} 1420 5120 0 0 {name=l792 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 5280 0 0 {name=CC8_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 5250 0 0 {name=l793 lab=vc}
C {devices/lab_pin.sym} 0 5310 0 0 {name=l794 lab=nc8_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 5280 0 0 {name=MNC8_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 5250 0 0 {name=l795 lab=nc8_4}
C {devices/lab_pin.sym} 180 5280 0 0 {name=l796 lab=tc8}
C {devices/lab_pin.sym} 220 5310 0 0 {name=l797 lab=vss}
C {devices/lab_pin.sym} 220 5280 0 0 {name=l798 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 5280 0 0 {name=CC8_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 5250 0 0 {name=l799 lab=vc}
C {devices/lab_pin.sym} 400 5310 0 0 {name=l800 lab=nc8_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 5280 0 0 {name=MNC8_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 5250 0 0 {name=l801 lab=nc8_5}
C {devices/lab_pin.sym} 580 5280 0 0 {name=l802 lab=tc8}
C {devices/lab_pin.sym} 620 5310 0 0 {name=l803 lab=vss}
C {devices/lab_pin.sym} 620 5280 0 0 {name=l804 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 5280 0 0 {name=CC8_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 5250 0 0 {name=l805 lab=vc}
C {devices/lab_pin.sym} 800 5310 0 0 {name=l806 lab=nc8_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 5280 0 0 {name=MNC8_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 5250 0 0 {name=l807 lab=nc8_6}
C {devices/lab_pin.sym} 980 5280 0 0 {name=l808 lab=tc8}
C {devices/lab_pin.sym} 1020 5310 0 0 {name=l809 lab=vss}
C {devices/lab_pin.sym} 1020 5280 0 0 {name=l810 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 5280 0 0 {name=CC8_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 5250 0 0 {name=l811 lab=vc}
C {devices/lab_pin.sym} 1200 5310 0 0 {name=l812 lab=nc8_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 5280 0 0 {name=MNC8_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 5250 0 0 {name=l813 lab=nc8_7}
C {devices/lab_pin.sym} 1380 5280 0 0 {name=l814 lab=tc8}
C {devices/lab_pin.sym} 1420 5310 0 0 {name=l815 lab=vss}
C {devices/lab_pin.sym} 1420 5280 0 0 {name=l816 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 5440 0 0 {name=CC8_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 5410 0 0 {name=l817 lab=vc}
C {devices/lab_pin.sym} 0 5470 0 0 {name=l818 lab=nc8_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 5440 0 0 {name=MNC8_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 5410 0 0 {name=l819 lab=nc8_8}
C {devices/lab_pin.sym} 180 5440 0 0 {name=l820 lab=tc8}
C {devices/lab_pin.sym} 220 5470 0 0 {name=l821 lab=vss}
C {devices/lab_pin.sym} 220 5440 0 0 {name=l822 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 5440 0 0 {name=CC8_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 5410 0 0 {name=l823 lab=vc}
C {devices/lab_pin.sym} 400 5470 0 0 {name=l824 lab=nc8_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 5440 0 0 {name=MNC8_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 5410 0 0 {name=l825 lab=nc8_9}
C {devices/lab_pin.sym} 580 5440 0 0 {name=l826 lab=tc8}
C {devices/lab_pin.sym} 620 5470 0 0 {name=l827 lab=vss}
C {devices/lab_pin.sym} 620 5440 0 0 {name=l828 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 5440 0 0 {name=CC8_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 5410 0 0 {name=l829 lab=vc}
C {devices/lab_pin.sym} 800 5470 0 0 {name=l830 lab=nc8_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 5440 0 0 {name=MNC8_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 5410 0 0 {name=l831 lab=nc8_10}
C {devices/lab_pin.sym} 980 5440 0 0 {name=l832 lab=tc8}
C {devices/lab_pin.sym} 1020 5470 0 0 {name=l833 lab=vss}
C {devices/lab_pin.sym} 1020 5440 0 0 {name=l834 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 5440 0 0 {name=CC8_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 5410 0 0 {name=l835 lab=vc}
C {devices/lab_pin.sym} 1200 5470 0 0 {name=l836 lab=nc8_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 5440 0 0 {name=MNC8_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 5410 0 0 {name=l837 lab=nc8_11}
C {devices/lab_pin.sym} 1380 5440 0 0 {name=l838 lab=tc8}
C {devices/lab_pin.sym} 1420 5470 0 0 {name=l839 lab=vss}
C {devices/lab_pin.sym} 1420 5440 0 0 {name=l840 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 5600 0 0 {name=CC8_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 5570 0 0 {name=l841 lab=vc}
C {devices/lab_pin.sym} 0 5630 0 0 {name=l842 lab=nc8_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 5600 0 0 {name=MNC8_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 5570 0 0 {name=l843 lab=nc8_12}
C {devices/lab_pin.sym} 180 5600 0 0 {name=l844 lab=tc8}
C {devices/lab_pin.sym} 220 5630 0 0 {name=l845 lab=vss}
C {devices/lab_pin.sym} 220 5600 0 0 {name=l846 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 5600 0 0 {name=CC8_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 5570 0 0 {name=l847 lab=vc}
C {devices/lab_pin.sym} 400 5630 0 0 {name=l848 lab=nc8_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 5600 0 0 {name=MNC8_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 5570 0 0 {name=l849 lab=nc8_13}
C {devices/lab_pin.sym} 580 5600 0 0 {name=l850 lab=tc8}
C {devices/lab_pin.sym} 620 5630 0 0 {name=l851 lab=vss}
C {devices/lab_pin.sym} 620 5600 0 0 {name=l852 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 5600 0 0 {name=CC8_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 5570 0 0 {name=l853 lab=vc}
C {devices/lab_pin.sym} 800 5630 0 0 {name=l854 lab=nc8_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 5600 0 0 {name=MNC8_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 5570 0 0 {name=l855 lab=nc8_14}
C {devices/lab_pin.sym} 980 5600 0 0 {name=l856 lab=tc8}
C {devices/lab_pin.sym} 1020 5630 0 0 {name=l857 lab=vss}
C {devices/lab_pin.sym} 1020 5600 0 0 {name=l858 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 5600 0 0 {name=CC8_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 5570 0 0 {name=l859 lab=vc}
C {devices/lab_pin.sym} 1200 5630 0 0 {name=l860 lab=nc8_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 5600 0 0 {name=MNC8_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 5570 0 0 {name=l861 lab=nc8_15}
C {devices/lab_pin.sym} 1380 5600 0 0 {name=l862 lab=tc8}
C {devices/lab_pin.sym} 1420 5630 0 0 {name=l863 lab=vss}
C {devices/lab_pin.sym} 1420 5600 0 0 {name=l864 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 5760 0 0 {name=CC9_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 5730 0 0 {name=l865 lab=vc}
C {devices/lab_pin.sym} 0 5790 0 0 {name=l866 lab=nc9_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 5760 0 0 {name=MNC9_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 5730 0 0 {name=l867 lab=nc9_0}
C {devices/lab_pin.sym} 180 5760 0 0 {name=l868 lab=tc9}
C {devices/lab_pin.sym} 220 5790 0 0 {name=l869 lab=vss}
C {devices/lab_pin.sym} 220 5760 0 0 {name=l870 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 5760 0 0 {name=CC9_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 5730 0 0 {name=l871 lab=vc}
C {devices/lab_pin.sym} 400 5790 0 0 {name=l872 lab=nc9_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 5760 0 0 {name=MNC9_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 5730 0 0 {name=l873 lab=nc9_1}
C {devices/lab_pin.sym} 580 5760 0 0 {name=l874 lab=tc9}
C {devices/lab_pin.sym} 620 5790 0 0 {name=l875 lab=vss}
C {devices/lab_pin.sym} 620 5760 0 0 {name=l876 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 5760 0 0 {name=CC9_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 5730 0 0 {name=l877 lab=vc}
C {devices/lab_pin.sym} 800 5790 0 0 {name=l878 lab=nc9_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 5760 0 0 {name=MNC9_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 5730 0 0 {name=l879 lab=nc9_2}
C {devices/lab_pin.sym} 980 5760 0 0 {name=l880 lab=tc9}
C {devices/lab_pin.sym} 1020 5790 0 0 {name=l881 lab=vss}
C {devices/lab_pin.sym} 1020 5760 0 0 {name=l882 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 5760 0 0 {name=CC9_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 5730 0 0 {name=l883 lab=vc}
C {devices/lab_pin.sym} 1200 5790 0 0 {name=l884 lab=nc9_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 5760 0 0 {name=MNC9_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 5730 0 0 {name=l885 lab=nc9_3}
C {devices/lab_pin.sym} 1380 5760 0 0 {name=l886 lab=tc9}
C {devices/lab_pin.sym} 1420 5790 0 0 {name=l887 lab=vss}
C {devices/lab_pin.sym} 1420 5760 0 0 {name=l888 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 5920 0 0 {name=CC9_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 5890 0 0 {name=l889 lab=vc}
C {devices/lab_pin.sym} 0 5950 0 0 {name=l890 lab=nc9_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 5920 0 0 {name=MNC9_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 5890 0 0 {name=l891 lab=nc9_4}
C {devices/lab_pin.sym} 180 5920 0 0 {name=l892 lab=tc9}
C {devices/lab_pin.sym} 220 5950 0 0 {name=l893 lab=vss}
C {devices/lab_pin.sym} 220 5920 0 0 {name=l894 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 5920 0 0 {name=CC9_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 5890 0 0 {name=l895 lab=vc}
C {devices/lab_pin.sym} 400 5950 0 0 {name=l896 lab=nc9_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 5920 0 0 {name=MNC9_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 5890 0 0 {name=l897 lab=nc9_5}
C {devices/lab_pin.sym} 580 5920 0 0 {name=l898 lab=tc9}
C {devices/lab_pin.sym} 620 5950 0 0 {name=l899 lab=vss}
C {devices/lab_pin.sym} 620 5920 0 0 {name=l900 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 5920 0 0 {name=CC9_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 5890 0 0 {name=l901 lab=vc}
C {devices/lab_pin.sym} 800 5950 0 0 {name=l902 lab=nc9_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 5920 0 0 {name=MNC9_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 5890 0 0 {name=l903 lab=nc9_6}
C {devices/lab_pin.sym} 980 5920 0 0 {name=l904 lab=tc9}
C {devices/lab_pin.sym} 1020 5950 0 0 {name=l905 lab=vss}
C {devices/lab_pin.sym} 1020 5920 0 0 {name=l906 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 5920 0 0 {name=CC9_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 5890 0 0 {name=l907 lab=vc}
C {devices/lab_pin.sym} 1200 5950 0 0 {name=l908 lab=nc9_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 5920 0 0 {name=MNC9_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 5890 0 0 {name=l909 lab=nc9_7}
C {devices/lab_pin.sym} 1380 5920 0 0 {name=l910 lab=tc9}
C {devices/lab_pin.sym} 1420 5950 0 0 {name=l911 lab=vss}
C {devices/lab_pin.sym} 1420 5920 0 0 {name=l912 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 6080 0 0 {name=CC9_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 6050 0 0 {name=l913 lab=vc}
C {devices/lab_pin.sym} 0 6110 0 0 {name=l914 lab=nc9_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 6080 0 0 {name=MNC9_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 6050 0 0 {name=l915 lab=nc9_8}
C {devices/lab_pin.sym} 180 6080 0 0 {name=l916 lab=tc9}
C {devices/lab_pin.sym} 220 6110 0 0 {name=l917 lab=vss}
C {devices/lab_pin.sym} 220 6080 0 0 {name=l918 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 6080 0 0 {name=CC9_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 6050 0 0 {name=l919 lab=vc}
C {devices/lab_pin.sym} 400 6110 0 0 {name=l920 lab=nc9_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 6080 0 0 {name=MNC9_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 6050 0 0 {name=l921 lab=nc9_9}
C {devices/lab_pin.sym} 580 6080 0 0 {name=l922 lab=tc9}
C {devices/lab_pin.sym} 620 6110 0 0 {name=l923 lab=vss}
C {devices/lab_pin.sym} 620 6080 0 0 {name=l924 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 6080 0 0 {name=CC9_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 6050 0 0 {name=l925 lab=vc}
C {devices/lab_pin.sym} 800 6110 0 0 {name=l926 lab=nc9_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 6080 0 0 {name=MNC9_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 6050 0 0 {name=l927 lab=nc9_10}
C {devices/lab_pin.sym} 980 6080 0 0 {name=l928 lab=tc9}
C {devices/lab_pin.sym} 1020 6110 0 0 {name=l929 lab=vss}
C {devices/lab_pin.sym} 1020 6080 0 0 {name=l930 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 6080 0 0 {name=CC9_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 6050 0 0 {name=l931 lab=vc}
C {devices/lab_pin.sym} 1200 6110 0 0 {name=l932 lab=nc9_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 6080 0 0 {name=MNC9_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 6050 0 0 {name=l933 lab=nc9_11}
C {devices/lab_pin.sym} 1380 6080 0 0 {name=l934 lab=tc9}
C {devices/lab_pin.sym} 1420 6110 0 0 {name=l935 lab=vss}
C {devices/lab_pin.sym} 1420 6080 0 0 {name=l936 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 6240 0 0 {name=CC9_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 6210 0 0 {name=l937 lab=vc}
C {devices/lab_pin.sym} 0 6270 0 0 {name=l938 lab=nc9_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 6240 0 0 {name=MNC9_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 6210 0 0 {name=l939 lab=nc9_12}
C {devices/lab_pin.sym} 180 6240 0 0 {name=l940 lab=tc9}
C {devices/lab_pin.sym} 220 6270 0 0 {name=l941 lab=vss}
C {devices/lab_pin.sym} 220 6240 0 0 {name=l942 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 6240 0 0 {name=CC9_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 6210 0 0 {name=l943 lab=vc}
C {devices/lab_pin.sym} 400 6270 0 0 {name=l944 lab=nc9_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 6240 0 0 {name=MNC9_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 6210 0 0 {name=l945 lab=nc9_13}
C {devices/lab_pin.sym} 580 6240 0 0 {name=l946 lab=tc9}
C {devices/lab_pin.sym} 620 6270 0 0 {name=l947 lab=vss}
C {devices/lab_pin.sym} 620 6240 0 0 {name=l948 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 6240 0 0 {name=CC9_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 6210 0 0 {name=l949 lab=vc}
C {devices/lab_pin.sym} 800 6270 0 0 {name=l950 lab=nc9_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 6240 0 0 {name=MNC9_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 6210 0 0 {name=l951 lab=nc9_14}
C {devices/lab_pin.sym} 980 6240 0 0 {name=l952 lab=tc9}
C {devices/lab_pin.sym} 1020 6270 0 0 {name=l953 lab=vss}
C {devices/lab_pin.sym} 1020 6240 0 0 {name=l954 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 6240 0 0 {name=CC9_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 6210 0 0 {name=l955 lab=vc}
C {devices/lab_pin.sym} 1200 6270 0 0 {name=l956 lab=nc9_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 6240 0 0 {name=MNC9_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 6210 0 0 {name=l957 lab=nc9_15}
C {devices/lab_pin.sym} 1380 6240 0 0 {name=l958 lab=tc9}
C {devices/lab_pin.sym} 1420 6270 0 0 {name=l959 lab=vss}
C {devices/lab_pin.sym} 1420 6240 0 0 {name=l960 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 6400 0 0 {name=CC10_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 6370 0 0 {name=l961 lab=vc}
C {devices/lab_pin.sym} 0 6430 0 0 {name=l962 lab=nc10_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 6400 0 0 {name=MNC10_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 6370 0 0 {name=l963 lab=nc10_0}
C {devices/lab_pin.sym} 180 6400 0 0 {name=l964 lab=tc10}
C {devices/lab_pin.sym} 220 6430 0 0 {name=l965 lab=vss}
C {devices/lab_pin.sym} 220 6400 0 0 {name=l966 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 6400 0 0 {name=CC10_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 6370 0 0 {name=l967 lab=vc}
C {devices/lab_pin.sym} 400 6430 0 0 {name=l968 lab=nc10_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 6400 0 0 {name=MNC10_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 6370 0 0 {name=l969 lab=nc10_1}
C {devices/lab_pin.sym} 580 6400 0 0 {name=l970 lab=tc10}
C {devices/lab_pin.sym} 620 6430 0 0 {name=l971 lab=vss}
C {devices/lab_pin.sym} 620 6400 0 0 {name=l972 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 6400 0 0 {name=CC10_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 6370 0 0 {name=l973 lab=vc}
C {devices/lab_pin.sym} 800 6430 0 0 {name=l974 lab=nc10_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 6400 0 0 {name=MNC10_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 6370 0 0 {name=l975 lab=nc10_2}
C {devices/lab_pin.sym} 980 6400 0 0 {name=l976 lab=tc10}
C {devices/lab_pin.sym} 1020 6430 0 0 {name=l977 lab=vss}
C {devices/lab_pin.sym} 1020 6400 0 0 {name=l978 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 6400 0 0 {name=CC10_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 6370 0 0 {name=l979 lab=vc}
C {devices/lab_pin.sym} 1200 6430 0 0 {name=l980 lab=nc10_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 6400 0 0 {name=MNC10_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 6370 0 0 {name=l981 lab=nc10_3}
C {devices/lab_pin.sym} 1380 6400 0 0 {name=l982 lab=tc10}
C {devices/lab_pin.sym} 1420 6430 0 0 {name=l983 lab=vss}
C {devices/lab_pin.sym} 1420 6400 0 0 {name=l984 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 6560 0 0 {name=CC10_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 6530 0 0 {name=l985 lab=vc}
C {devices/lab_pin.sym} 0 6590 0 0 {name=l986 lab=nc10_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 6560 0 0 {name=MNC10_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 6530 0 0 {name=l987 lab=nc10_4}
C {devices/lab_pin.sym} 180 6560 0 0 {name=l988 lab=tc10}
C {devices/lab_pin.sym} 220 6590 0 0 {name=l989 lab=vss}
C {devices/lab_pin.sym} 220 6560 0 0 {name=l990 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 6560 0 0 {name=CC10_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 6530 0 0 {name=l991 lab=vc}
C {devices/lab_pin.sym} 400 6590 0 0 {name=l992 lab=nc10_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 6560 0 0 {name=MNC10_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 6530 0 0 {name=l993 lab=nc10_5}
C {devices/lab_pin.sym} 580 6560 0 0 {name=l994 lab=tc10}
C {devices/lab_pin.sym} 620 6590 0 0 {name=l995 lab=vss}
C {devices/lab_pin.sym} 620 6560 0 0 {name=l996 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 6560 0 0 {name=CC10_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 6530 0 0 {name=l997 lab=vc}
C {devices/lab_pin.sym} 800 6590 0 0 {name=l998 lab=nc10_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 6560 0 0 {name=MNC10_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 6530 0 0 {name=l999 lab=nc10_6}
C {devices/lab_pin.sym} 980 6560 0 0 {name=l1000 lab=tc10}
C {devices/lab_pin.sym} 1020 6590 0 0 {name=l1001 lab=vss}
C {devices/lab_pin.sym} 1020 6560 0 0 {name=l1002 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 6560 0 0 {name=CC10_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 6530 0 0 {name=l1003 lab=vc}
C {devices/lab_pin.sym} 1200 6590 0 0 {name=l1004 lab=nc10_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 6560 0 0 {name=MNC10_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 6530 0 0 {name=l1005 lab=nc10_7}
C {devices/lab_pin.sym} 1380 6560 0 0 {name=l1006 lab=tc10}
C {devices/lab_pin.sym} 1420 6590 0 0 {name=l1007 lab=vss}
C {devices/lab_pin.sym} 1420 6560 0 0 {name=l1008 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 6720 0 0 {name=CC10_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 6690 0 0 {name=l1009 lab=vc}
C {devices/lab_pin.sym} 0 6750 0 0 {name=l1010 lab=nc10_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 6720 0 0 {name=MNC10_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 6690 0 0 {name=l1011 lab=nc10_8}
C {devices/lab_pin.sym} 180 6720 0 0 {name=l1012 lab=tc10}
C {devices/lab_pin.sym} 220 6750 0 0 {name=l1013 lab=vss}
C {devices/lab_pin.sym} 220 6720 0 0 {name=l1014 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 6720 0 0 {name=CC10_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 6690 0 0 {name=l1015 lab=vc}
C {devices/lab_pin.sym} 400 6750 0 0 {name=l1016 lab=nc10_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 6720 0 0 {name=MNC10_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 6690 0 0 {name=l1017 lab=nc10_9}
C {devices/lab_pin.sym} 580 6720 0 0 {name=l1018 lab=tc10}
C {devices/lab_pin.sym} 620 6750 0 0 {name=l1019 lab=vss}
C {devices/lab_pin.sym} 620 6720 0 0 {name=l1020 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 6720 0 0 {name=CC10_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 6690 0 0 {name=l1021 lab=vc}
C {devices/lab_pin.sym} 800 6750 0 0 {name=l1022 lab=nc10_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 6720 0 0 {name=MNC10_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 6690 0 0 {name=l1023 lab=nc10_10}
C {devices/lab_pin.sym} 980 6720 0 0 {name=l1024 lab=tc10}
C {devices/lab_pin.sym} 1020 6750 0 0 {name=l1025 lab=vss}
C {devices/lab_pin.sym} 1020 6720 0 0 {name=l1026 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 6720 0 0 {name=CC10_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 6690 0 0 {name=l1027 lab=vc}
C {devices/lab_pin.sym} 1200 6750 0 0 {name=l1028 lab=nc10_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 6720 0 0 {name=MNC10_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 6690 0 0 {name=l1029 lab=nc10_11}
C {devices/lab_pin.sym} 1380 6720 0 0 {name=l1030 lab=tc10}
C {devices/lab_pin.sym} 1420 6750 0 0 {name=l1031 lab=vss}
C {devices/lab_pin.sym} 1420 6720 0 0 {name=l1032 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 6880 0 0 {name=CC10_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 6850 0 0 {name=l1033 lab=vc}
C {devices/lab_pin.sym} 0 6910 0 0 {name=l1034 lab=nc10_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 6880 0 0 {name=MNC10_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 6850 0 0 {name=l1035 lab=nc10_12}
C {devices/lab_pin.sym} 180 6880 0 0 {name=l1036 lab=tc10}
C {devices/lab_pin.sym} 220 6910 0 0 {name=l1037 lab=vss}
C {devices/lab_pin.sym} 220 6880 0 0 {name=l1038 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 6880 0 0 {name=CC10_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 6850 0 0 {name=l1039 lab=vc}
C {devices/lab_pin.sym} 400 6910 0 0 {name=l1040 lab=nc10_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 6880 0 0 {name=MNC10_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 6850 0 0 {name=l1041 lab=nc10_13}
C {devices/lab_pin.sym} 580 6880 0 0 {name=l1042 lab=tc10}
C {devices/lab_pin.sym} 620 6910 0 0 {name=l1043 lab=vss}
C {devices/lab_pin.sym} 620 6880 0 0 {name=l1044 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 6880 0 0 {name=CC10_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 6850 0 0 {name=l1045 lab=vc}
C {devices/lab_pin.sym} 800 6910 0 0 {name=l1046 lab=nc10_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 6880 0 0 {name=MNC10_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 6850 0 0 {name=l1047 lab=nc10_14}
C {devices/lab_pin.sym} 980 6880 0 0 {name=l1048 lab=tc10}
C {devices/lab_pin.sym} 1020 6910 0 0 {name=l1049 lab=vss}
C {devices/lab_pin.sym} 1020 6880 0 0 {name=l1050 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 6880 0 0 {name=CC10_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 6850 0 0 {name=l1051 lab=vc}
C {devices/lab_pin.sym} 1200 6910 0 0 {name=l1052 lab=nc10_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 6880 0 0 {name=MNC10_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 6850 0 0 {name=l1053 lab=nc10_15}
C {devices/lab_pin.sym} 1380 6880 0 0 {name=l1054 lab=tc10}
C {devices/lab_pin.sym} 1420 6910 0 0 {name=l1055 lab=vss}
C {devices/lab_pin.sym} 1420 6880 0 0 {name=l1056 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 7040 0 0 {name=CC11_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 7010 0 0 {name=l1057 lab=vc}
C {devices/lab_pin.sym} 0 7070 0 0 {name=l1058 lab=nc11_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 7040 0 0 {name=MNC11_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 7010 0 0 {name=l1059 lab=nc11_0}
C {devices/lab_pin.sym} 180 7040 0 0 {name=l1060 lab=tc11}
C {devices/lab_pin.sym} 220 7070 0 0 {name=l1061 lab=vss}
C {devices/lab_pin.sym} 220 7040 0 0 {name=l1062 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 7040 0 0 {name=CC11_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 7010 0 0 {name=l1063 lab=vc}
C {devices/lab_pin.sym} 400 7070 0 0 {name=l1064 lab=nc11_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 7040 0 0 {name=MNC11_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 7010 0 0 {name=l1065 lab=nc11_1}
C {devices/lab_pin.sym} 580 7040 0 0 {name=l1066 lab=tc11}
C {devices/lab_pin.sym} 620 7070 0 0 {name=l1067 lab=vss}
C {devices/lab_pin.sym} 620 7040 0 0 {name=l1068 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 7040 0 0 {name=CC11_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 7010 0 0 {name=l1069 lab=vc}
C {devices/lab_pin.sym} 800 7070 0 0 {name=l1070 lab=nc11_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 7040 0 0 {name=MNC11_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 7010 0 0 {name=l1071 lab=nc11_2}
C {devices/lab_pin.sym} 980 7040 0 0 {name=l1072 lab=tc11}
C {devices/lab_pin.sym} 1020 7070 0 0 {name=l1073 lab=vss}
C {devices/lab_pin.sym} 1020 7040 0 0 {name=l1074 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 7040 0 0 {name=CC11_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 7010 0 0 {name=l1075 lab=vc}
C {devices/lab_pin.sym} 1200 7070 0 0 {name=l1076 lab=nc11_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 7040 0 0 {name=MNC11_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 7010 0 0 {name=l1077 lab=nc11_3}
C {devices/lab_pin.sym} 1380 7040 0 0 {name=l1078 lab=tc11}
C {devices/lab_pin.sym} 1420 7070 0 0 {name=l1079 lab=vss}
C {devices/lab_pin.sym} 1420 7040 0 0 {name=l1080 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 7200 0 0 {name=CC11_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 7170 0 0 {name=l1081 lab=vc}
C {devices/lab_pin.sym} 0 7230 0 0 {name=l1082 lab=nc11_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 7200 0 0 {name=MNC11_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 7170 0 0 {name=l1083 lab=nc11_4}
C {devices/lab_pin.sym} 180 7200 0 0 {name=l1084 lab=tc11}
C {devices/lab_pin.sym} 220 7230 0 0 {name=l1085 lab=vss}
C {devices/lab_pin.sym} 220 7200 0 0 {name=l1086 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 7200 0 0 {name=CC11_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 7170 0 0 {name=l1087 lab=vc}
C {devices/lab_pin.sym} 400 7230 0 0 {name=l1088 lab=nc11_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 7200 0 0 {name=MNC11_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 7170 0 0 {name=l1089 lab=nc11_5}
C {devices/lab_pin.sym} 580 7200 0 0 {name=l1090 lab=tc11}
C {devices/lab_pin.sym} 620 7230 0 0 {name=l1091 lab=vss}
C {devices/lab_pin.sym} 620 7200 0 0 {name=l1092 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 7200 0 0 {name=CC11_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 7170 0 0 {name=l1093 lab=vc}
C {devices/lab_pin.sym} 800 7230 0 0 {name=l1094 lab=nc11_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 7200 0 0 {name=MNC11_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 7170 0 0 {name=l1095 lab=nc11_6}
C {devices/lab_pin.sym} 980 7200 0 0 {name=l1096 lab=tc11}
C {devices/lab_pin.sym} 1020 7230 0 0 {name=l1097 lab=vss}
C {devices/lab_pin.sym} 1020 7200 0 0 {name=l1098 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 7200 0 0 {name=CC11_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 7170 0 0 {name=l1099 lab=vc}
C {devices/lab_pin.sym} 1200 7230 0 0 {name=l1100 lab=nc11_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 7200 0 0 {name=MNC11_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 7170 0 0 {name=l1101 lab=nc11_7}
C {devices/lab_pin.sym} 1380 7200 0 0 {name=l1102 lab=tc11}
C {devices/lab_pin.sym} 1420 7230 0 0 {name=l1103 lab=vss}
C {devices/lab_pin.sym} 1420 7200 0 0 {name=l1104 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 7360 0 0 {name=CC11_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 7330 0 0 {name=l1105 lab=vc}
C {devices/lab_pin.sym} 0 7390 0 0 {name=l1106 lab=nc11_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 7360 0 0 {name=MNC11_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 7330 0 0 {name=l1107 lab=nc11_8}
C {devices/lab_pin.sym} 180 7360 0 0 {name=l1108 lab=tc11}
C {devices/lab_pin.sym} 220 7390 0 0 {name=l1109 lab=vss}
C {devices/lab_pin.sym} 220 7360 0 0 {name=l1110 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 7360 0 0 {name=CC11_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 7330 0 0 {name=l1111 lab=vc}
C {devices/lab_pin.sym} 400 7390 0 0 {name=l1112 lab=nc11_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 7360 0 0 {name=MNC11_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 7330 0 0 {name=l1113 lab=nc11_9}
C {devices/lab_pin.sym} 580 7360 0 0 {name=l1114 lab=tc11}
C {devices/lab_pin.sym} 620 7390 0 0 {name=l1115 lab=vss}
C {devices/lab_pin.sym} 620 7360 0 0 {name=l1116 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 7360 0 0 {name=CC11_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 7330 0 0 {name=l1117 lab=vc}
C {devices/lab_pin.sym} 800 7390 0 0 {name=l1118 lab=nc11_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 7360 0 0 {name=MNC11_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 7330 0 0 {name=l1119 lab=nc11_10}
C {devices/lab_pin.sym} 980 7360 0 0 {name=l1120 lab=tc11}
C {devices/lab_pin.sym} 1020 7390 0 0 {name=l1121 lab=vss}
C {devices/lab_pin.sym} 1020 7360 0 0 {name=l1122 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 7360 0 0 {name=CC11_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 7330 0 0 {name=l1123 lab=vc}
C {devices/lab_pin.sym} 1200 7390 0 0 {name=l1124 lab=nc11_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 7360 0 0 {name=MNC11_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 7330 0 0 {name=l1125 lab=nc11_11}
C {devices/lab_pin.sym} 1380 7360 0 0 {name=l1126 lab=tc11}
C {devices/lab_pin.sym} 1420 7390 0 0 {name=l1127 lab=vss}
C {devices/lab_pin.sym} 1420 7360 0 0 {name=l1128 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 7520 0 0 {name=CC11_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 7490 0 0 {name=l1129 lab=vc}
C {devices/lab_pin.sym} 0 7550 0 0 {name=l1130 lab=nc11_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 7520 0 0 {name=MNC11_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 7490 0 0 {name=l1131 lab=nc11_12}
C {devices/lab_pin.sym} 180 7520 0 0 {name=l1132 lab=tc11}
C {devices/lab_pin.sym} 220 7550 0 0 {name=l1133 lab=vss}
C {devices/lab_pin.sym} 220 7520 0 0 {name=l1134 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 7520 0 0 {name=CC11_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 7490 0 0 {name=l1135 lab=vc}
C {devices/lab_pin.sym} 400 7550 0 0 {name=l1136 lab=nc11_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 7520 0 0 {name=MNC11_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 7490 0 0 {name=l1137 lab=nc11_13}
C {devices/lab_pin.sym} 580 7520 0 0 {name=l1138 lab=tc11}
C {devices/lab_pin.sym} 620 7550 0 0 {name=l1139 lab=vss}
C {devices/lab_pin.sym} 620 7520 0 0 {name=l1140 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 7520 0 0 {name=CC11_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 7490 0 0 {name=l1141 lab=vc}
C {devices/lab_pin.sym} 800 7550 0 0 {name=l1142 lab=nc11_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 7520 0 0 {name=MNC11_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 7490 0 0 {name=l1143 lab=nc11_14}
C {devices/lab_pin.sym} 980 7520 0 0 {name=l1144 lab=tc11}
C {devices/lab_pin.sym} 1020 7550 0 0 {name=l1145 lab=vss}
C {devices/lab_pin.sym} 1020 7520 0 0 {name=l1146 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 7520 0 0 {name=CC11_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 7490 0 0 {name=l1147 lab=vc}
C {devices/lab_pin.sym} 1200 7550 0 0 {name=l1148 lab=nc11_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 7520 0 0 {name=MNC11_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 7490 0 0 {name=l1149 lab=nc11_15}
C {devices/lab_pin.sym} 1380 7520 0 0 {name=l1150 lab=tc11}
C {devices/lab_pin.sym} 1420 7550 0 0 {name=l1151 lab=vss}
C {devices/lab_pin.sym} 1420 7520 0 0 {name=l1152 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 7680 0 0 {name=CC12_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 7650 0 0 {name=l1153 lab=vc}
C {devices/lab_pin.sym} 0 7710 0 0 {name=l1154 lab=nc12_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 7680 0 0 {name=MNC12_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 7650 0 0 {name=l1155 lab=nc12_0}
C {devices/lab_pin.sym} 180 7680 0 0 {name=l1156 lab=tc12}
C {devices/lab_pin.sym} 220 7710 0 0 {name=l1157 lab=vss}
C {devices/lab_pin.sym} 220 7680 0 0 {name=l1158 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 7680 0 0 {name=CC12_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 7650 0 0 {name=l1159 lab=vc}
C {devices/lab_pin.sym} 400 7710 0 0 {name=l1160 lab=nc12_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 7680 0 0 {name=MNC12_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 7650 0 0 {name=l1161 lab=nc12_1}
C {devices/lab_pin.sym} 580 7680 0 0 {name=l1162 lab=tc12}
C {devices/lab_pin.sym} 620 7710 0 0 {name=l1163 lab=vss}
C {devices/lab_pin.sym} 620 7680 0 0 {name=l1164 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 7680 0 0 {name=CC12_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 7650 0 0 {name=l1165 lab=vc}
C {devices/lab_pin.sym} 800 7710 0 0 {name=l1166 lab=nc12_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 7680 0 0 {name=MNC12_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 7650 0 0 {name=l1167 lab=nc12_2}
C {devices/lab_pin.sym} 980 7680 0 0 {name=l1168 lab=tc12}
C {devices/lab_pin.sym} 1020 7710 0 0 {name=l1169 lab=vss}
C {devices/lab_pin.sym} 1020 7680 0 0 {name=l1170 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 7680 0 0 {name=CC12_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 7650 0 0 {name=l1171 lab=vc}
C {devices/lab_pin.sym} 1200 7710 0 0 {name=l1172 lab=nc12_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 7680 0 0 {name=MNC12_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 7650 0 0 {name=l1173 lab=nc12_3}
C {devices/lab_pin.sym} 1380 7680 0 0 {name=l1174 lab=tc12}
C {devices/lab_pin.sym} 1420 7710 0 0 {name=l1175 lab=vss}
C {devices/lab_pin.sym} 1420 7680 0 0 {name=l1176 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 7840 0 0 {name=CC12_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 7810 0 0 {name=l1177 lab=vc}
C {devices/lab_pin.sym} 0 7870 0 0 {name=l1178 lab=nc12_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 7840 0 0 {name=MNC12_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 7810 0 0 {name=l1179 lab=nc12_4}
C {devices/lab_pin.sym} 180 7840 0 0 {name=l1180 lab=tc12}
C {devices/lab_pin.sym} 220 7870 0 0 {name=l1181 lab=vss}
C {devices/lab_pin.sym} 220 7840 0 0 {name=l1182 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 7840 0 0 {name=CC12_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 7810 0 0 {name=l1183 lab=vc}
C {devices/lab_pin.sym} 400 7870 0 0 {name=l1184 lab=nc12_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 7840 0 0 {name=MNC12_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 7810 0 0 {name=l1185 lab=nc12_5}
C {devices/lab_pin.sym} 580 7840 0 0 {name=l1186 lab=tc12}
C {devices/lab_pin.sym} 620 7870 0 0 {name=l1187 lab=vss}
C {devices/lab_pin.sym} 620 7840 0 0 {name=l1188 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 7840 0 0 {name=CC12_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 7810 0 0 {name=l1189 lab=vc}
C {devices/lab_pin.sym} 800 7870 0 0 {name=l1190 lab=nc12_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 7840 0 0 {name=MNC12_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 7810 0 0 {name=l1191 lab=nc12_6}
C {devices/lab_pin.sym} 980 7840 0 0 {name=l1192 lab=tc12}
C {devices/lab_pin.sym} 1020 7870 0 0 {name=l1193 lab=vss}
C {devices/lab_pin.sym} 1020 7840 0 0 {name=l1194 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 7840 0 0 {name=CC12_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 7810 0 0 {name=l1195 lab=vc}
C {devices/lab_pin.sym} 1200 7870 0 0 {name=l1196 lab=nc12_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 7840 0 0 {name=MNC12_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 7810 0 0 {name=l1197 lab=nc12_7}
C {devices/lab_pin.sym} 1380 7840 0 0 {name=l1198 lab=tc12}
C {devices/lab_pin.sym} 1420 7870 0 0 {name=l1199 lab=vss}
C {devices/lab_pin.sym} 1420 7840 0 0 {name=l1200 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 8000 0 0 {name=CC12_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 7970 0 0 {name=l1201 lab=vc}
C {devices/lab_pin.sym} 0 8030 0 0 {name=l1202 lab=nc12_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 8000 0 0 {name=MNC12_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 7970 0 0 {name=l1203 lab=nc12_8}
C {devices/lab_pin.sym} 180 8000 0 0 {name=l1204 lab=tc12}
C {devices/lab_pin.sym} 220 8030 0 0 {name=l1205 lab=vss}
C {devices/lab_pin.sym} 220 8000 0 0 {name=l1206 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 8000 0 0 {name=CC12_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 7970 0 0 {name=l1207 lab=vc}
C {devices/lab_pin.sym} 400 8030 0 0 {name=l1208 lab=nc12_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 8000 0 0 {name=MNC12_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 7970 0 0 {name=l1209 lab=nc12_9}
C {devices/lab_pin.sym} 580 8000 0 0 {name=l1210 lab=tc12}
C {devices/lab_pin.sym} 620 8030 0 0 {name=l1211 lab=vss}
C {devices/lab_pin.sym} 620 8000 0 0 {name=l1212 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 8000 0 0 {name=CC12_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 7970 0 0 {name=l1213 lab=vc}
C {devices/lab_pin.sym} 800 8030 0 0 {name=l1214 lab=nc12_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 8000 0 0 {name=MNC12_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 7970 0 0 {name=l1215 lab=nc12_10}
C {devices/lab_pin.sym} 980 8000 0 0 {name=l1216 lab=tc12}
C {devices/lab_pin.sym} 1020 8030 0 0 {name=l1217 lab=vss}
C {devices/lab_pin.sym} 1020 8000 0 0 {name=l1218 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 8000 0 0 {name=CC12_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 7970 0 0 {name=l1219 lab=vc}
C {devices/lab_pin.sym} 1200 8030 0 0 {name=l1220 lab=nc12_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 8000 0 0 {name=MNC12_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 7970 0 0 {name=l1221 lab=nc12_11}
C {devices/lab_pin.sym} 1380 8000 0 0 {name=l1222 lab=tc12}
C {devices/lab_pin.sym} 1420 8030 0 0 {name=l1223 lab=vss}
C {devices/lab_pin.sym} 1420 8000 0 0 {name=l1224 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 8160 0 0 {name=CC12_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 8130 0 0 {name=l1225 lab=vc}
C {devices/lab_pin.sym} 0 8190 0 0 {name=l1226 lab=nc12_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 8160 0 0 {name=MNC12_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 8130 0 0 {name=l1227 lab=nc12_12}
C {devices/lab_pin.sym} 180 8160 0 0 {name=l1228 lab=tc12}
C {devices/lab_pin.sym} 220 8190 0 0 {name=l1229 lab=vss}
C {devices/lab_pin.sym} 220 8160 0 0 {name=l1230 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 8160 0 0 {name=CC12_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 8130 0 0 {name=l1231 lab=vc}
C {devices/lab_pin.sym} 400 8190 0 0 {name=l1232 lab=nc12_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 8160 0 0 {name=MNC12_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 8130 0 0 {name=l1233 lab=nc12_13}
C {devices/lab_pin.sym} 580 8160 0 0 {name=l1234 lab=tc12}
C {devices/lab_pin.sym} 620 8190 0 0 {name=l1235 lab=vss}
C {devices/lab_pin.sym} 620 8160 0 0 {name=l1236 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 8160 0 0 {name=CC12_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 8130 0 0 {name=l1237 lab=vc}
C {devices/lab_pin.sym} 800 8190 0 0 {name=l1238 lab=nc12_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 8160 0 0 {name=MNC12_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 8130 0 0 {name=l1239 lab=nc12_14}
C {devices/lab_pin.sym} 980 8160 0 0 {name=l1240 lab=tc12}
C {devices/lab_pin.sym} 1020 8190 0 0 {name=l1241 lab=vss}
C {devices/lab_pin.sym} 1020 8160 0 0 {name=l1242 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 8160 0 0 {name=CC12_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 8130 0 0 {name=l1243 lab=vc}
C {devices/lab_pin.sym} 1200 8190 0 0 {name=l1244 lab=nc12_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 8160 0 0 {name=MNC12_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 8130 0 0 {name=l1245 lab=nc12_15}
C {devices/lab_pin.sym} 1380 8160 0 0 {name=l1246 lab=tc12}
C {devices/lab_pin.sym} 1420 8190 0 0 {name=l1247 lab=vss}
C {devices/lab_pin.sym} 1420 8160 0 0 {name=l1248 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 8320 0 0 {name=CC13_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 8290 0 0 {name=l1249 lab=vc}
C {devices/lab_pin.sym} 0 8350 0 0 {name=l1250 lab=nc13_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 8320 0 0 {name=MNC13_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 8290 0 0 {name=l1251 lab=nc13_0}
C {devices/lab_pin.sym} 180 8320 0 0 {name=l1252 lab=tc13}
C {devices/lab_pin.sym} 220 8350 0 0 {name=l1253 lab=vss}
C {devices/lab_pin.sym} 220 8320 0 0 {name=l1254 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 8320 0 0 {name=CC13_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 8290 0 0 {name=l1255 lab=vc}
C {devices/lab_pin.sym} 400 8350 0 0 {name=l1256 lab=nc13_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 8320 0 0 {name=MNC13_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 8290 0 0 {name=l1257 lab=nc13_1}
C {devices/lab_pin.sym} 580 8320 0 0 {name=l1258 lab=tc13}
C {devices/lab_pin.sym} 620 8350 0 0 {name=l1259 lab=vss}
C {devices/lab_pin.sym} 620 8320 0 0 {name=l1260 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 8320 0 0 {name=CC13_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 8290 0 0 {name=l1261 lab=vc}
C {devices/lab_pin.sym} 800 8350 0 0 {name=l1262 lab=nc13_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 8320 0 0 {name=MNC13_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 8290 0 0 {name=l1263 lab=nc13_2}
C {devices/lab_pin.sym} 980 8320 0 0 {name=l1264 lab=tc13}
C {devices/lab_pin.sym} 1020 8350 0 0 {name=l1265 lab=vss}
C {devices/lab_pin.sym} 1020 8320 0 0 {name=l1266 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 8320 0 0 {name=CC13_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 8290 0 0 {name=l1267 lab=vc}
C {devices/lab_pin.sym} 1200 8350 0 0 {name=l1268 lab=nc13_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 8320 0 0 {name=MNC13_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 8290 0 0 {name=l1269 lab=nc13_3}
C {devices/lab_pin.sym} 1380 8320 0 0 {name=l1270 lab=tc13}
C {devices/lab_pin.sym} 1420 8350 0 0 {name=l1271 lab=vss}
C {devices/lab_pin.sym} 1420 8320 0 0 {name=l1272 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 8480 0 0 {name=CC13_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 8450 0 0 {name=l1273 lab=vc}
C {devices/lab_pin.sym} 0 8510 0 0 {name=l1274 lab=nc13_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 8480 0 0 {name=MNC13_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 8450 0 0 {name=l1275 lab=nc13_4}
C {devices/lab_pin.sym} 180 8480 0 0 {name=l1276 lab=tc13}
C {devices/lab_pin.sym} 220 8510 0 0 {name=l1277 lab=vss}
C {devices/lab_pin.sym} 220 8480 0 0 {name=l1278 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 8480 0 0 {name=CC13_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 8450 0 0 {name=l1279 lab=vc}
C {devices/lab_pin.sym} 400 8510 0 0 {name=l1280 lab=nc13_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 8480 0 0 {name=MNC13_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 8450 0 0 {name=l1281 lab=nc13_5}
C {devices/lab_pin.sym} 580 8480 0 0 {name=l1282 lab=tc13}
C {devices/lab_pin.sym} 620 8510 0 0 {name=l1283 lab=vss}
C {devices/lab_pin.sym} 620 8480 0 0 {name=l1284 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 8480 0 0 {name=CC13_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 8450 0 0 {name=l1285 lab=vc}
C {devices/lab_pin.sym} 800 8510 0 0 {name=l1286 lab=nc13_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 8480 0 0 {name=MNC13_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 8450 0 0 {name=l1287 lab=nc13_6}
C {devices/lab_pin.sym} 980 8480 0 0 {name=l1288 lab=tc13}
C {devices/lab_pin.sym} 1020 8510 0 0 {name=l1289 lab=vss}
C {devices/lab_pin.sym} 1020 8480 0 0 {name=l1290 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 8480 0 0 {name=CC13_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 8450 0 0 {name=l1291 lab=vc}
C {devices/lab_pin.sym} 1200 8510 0 0 {name=l1292 lab=nc13_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 8480 0 0 {name=MNC13_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 8450 0 0 {name=l1293 lab=nc13_7}
C {devices/lab_pin.sym} 1380 8480 0 0 {name=l1294 lab=tc13}
C {devices/lab_pin.sym} 1420 8510 0 0 {name=l1295 lab=vss}
C {devices/lab_pin.sym} 1420 8480 0 0 {name=l1296 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 8640 0 0 {name=CC13_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 8610 0 0 {name=l1297 lab=vc}
C {devices/lab_pin.sym} 0 8670 0 0 {name=l1298 lab=nc13_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 8640 0 0 {name=MNC13_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 8610 0 0 {name=l1299 lab=nc13_8}
C {devices/lab_pin.sym} 180 8640 0 0 {name=l1300 lab=tc13}
C {devices/lab_pin.sym} 220 8670 0 0 {name=l1301 lab=vss}
C {devices/lab_pin.sym} 220 8640 0 0 {name=l1302 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 8640 0 0 {name=CC13_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 8610 0 0 {name=l1303 lab=vc}
C {devices/lab_pin.sym} 400 8670 0 0 {name=l1304 lab=nc13_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 8640 0 0 {name=MNC13_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 8610 0 0 {name=l1305 lab=nc13_9}
C {devices/lab_pin.sym} 580 8640 0 0 {name=l1306 lab=tc13}
C {devices/lab_pin.sym} 620 8670 0 0 {name=l1307 lab=vss}
C {devices/lab_pin.sym} 620 8640 0 0 {name=l1308 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 8640 0 0 {name=CC13_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 8610 0 0 {name=l1309 lab=vc}
C {devices/lab_pin.sym} 800 8670 0 0 {name=l1310 lab=nc13_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 8640 0 0 {name=MNC13_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 8610 0 0 {name=l1311 lab=nc13_10}
C {devices/lab_pin.sym} 980 8640 0 0 {name=l1312 lab=tc13}
C {devices/lab_pin.sym} 1020 8670 0 0 {name=l1313 lab=vss}
C {devices/lab_pin.sym} 1020 8640 0 0 {name=l1314 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 8640 0 0 {name=CC13_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 8610 0 0 {name=l1315 lab=vc}
C {devices/lab_pin.sym} 1200 8670 0 0 {name=l1316 lab=nc13_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 8640 0 0 {name=MNC13_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 8610 0 0 {name=l1317 lab=nc13_11}
C {devices/lab_pin.sym} 1380 8640 0 0 {name=l1318 lab=tc13}
C {devices/lab_pin.sym} 1420 8670 0 0 {name=l1319 lab=vss}
C {devices/lab_pin.sym} 1420 8640 0 0 {name=l1320 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 8800 0 0 {name=CC13_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 8770 0 0 {name=l1321 lab=vc}
C {devices/lab_pin.sym} 0 8830 0 0 {name=l1322 lab=nc13_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 8800 0 0 {name=MNC13_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 8770 0 0 {name=l1323 lab=nc13_12}
C {devices/lab_pin.sym} 180 8800 0 0 {name=l1324 lab=tc13}
C {devices/lab_pin.sym} 220 8830 0 0 {name=l1325 lab=vss}
C {devices/lab_pin.sym} 220 8800 0 0 {name=l1326 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 8800 0 0 {name=CC13_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 8770 0 0 {name=l1327 lab=vc}
C {devices/lab_pin.sym} 400 8830 0 0 {name=l1328 lab=nc13_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 8800 0 0 {name=MNC13_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 8770 0 0 {name=l1329 lab=nc13_13}
C {devices/lab_pin.sym} 580 8800 0 0 {name=l1330 lab=tc13}
C {devices/lab_pin.sym} 620 8830 0 0 {name=l1331 lab=vss}
C {devices/lab_pin.sym} 620 8800 0 0 {name=l1332 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 8800 0 0 {name=CC13_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 8770 0 0 {name=l1333 lab=vc}
C {devices/lab_pin.sym} 800 8830 0 0 {name=l1334 lab=nc13_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 8800 0 0 {name=MNC13_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 8770 0 0 {name=l1335 lab=nc13_14}
C {devices/lab_pin.sym} 980 8800 0 0 {name=l1336 lab=tc13}
C {devices/lab_pin.sym} 1020 8830 0 0 {name=l1337 lab=vss}
C {devices/lab_pin.sym} 1020 8800 0 0 {name=l1338 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 8800 0 0 {name=CC13_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 8770 0 0 {name=l1339 lab=vc}
C {devices/lab_pin.sym} 1200 8830 0 0 {name=l1340 lab=nc13_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 8800 0 0 {name=MNC13_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 8770 0 0 {name=l1341 lab=nc13_15}
C {devices/lab_pin.sym} 1380 8800 0 0 {name=l1342 lab=tc13}
C {devices/lab_pin.sym} 1420 8830 0 0 {name=l1343 lab=vss}
C {devices/lab_pin.sym} 1420 8800 0 0 {name=l1344 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 8960 0 0 {name=CC14_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 8930 0 0 {name=l1345 lab=vc}
C {devices/lab_pin.sym} 0 8990 0 0 {name=l1346 lab=nc14_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 8960 0 0 {name=MNC14_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 8930 0 0 {name=l1347 lab=nc14_0}
C {devices/lab_pin.sym} 180 8960 0 0 {name=l1348 lab=tc14}
C {devices/lab_pin.sym} 220 8990 0 0 {name=l1349 lab=vss}
C {devices/lab_pin.sym} 220 8960 0 0 {name=l1350 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 8960 0 0 {name=CC14_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 8930 0 0 {name=l1351 lab=vc}
C {devices/lab_pin.sym} 400 8990 0 0 {name=l1352 lab=nc14_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 8960 0 0 {name=MNC14_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 8930 0 0 {name=l1353 lab=nc14_1}
C {devices/lab_pin.sym} 580 8960 0 0 {name=l1354 lab=tc14}
C {devices/lab_pin.sym} 620 8990 0 0 {name=l1355 lab=vss}
C {devices/lab_pin.sym} 620 8960 0 0 {name=l1356 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 8960 0 0 {name=CC14_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 8930 0 0 {name=l1357 lab=vc}
C {devices/lab_pin.sym} 800 8990 0 0 {name=l1358 lab=nc14_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 8960 0 0 {name=MNC14_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 8930 0 0 {name=l1359 lab=nc14_2}
C {devices/lab_pin.sym} 980 8960 0 0 {name=l1360 lab=tc14}
C {devices/lab_pin.sym} 1020 8990 0 0 {name=l1361 lab=vss}
C {devices/lab_pin.sym} 1020 8960 0 0 {name=l1362 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 8960 0 0 {name=CC14_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 8930 0 0 {name=l1363 lab=vc}
C {devices/lab_pin.sym} 1200 8990 0 0 {name=l1364 lab=nc14_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 8960 0 0 {name=MNC14_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 8930 0 0 {name=l1365 lab=nc14_3}
C {devices/lab_pin.sym} 1380 8960 0 0 {name=l1366 lab=tc14}
C {devices/lab_pin.sym} 1420 8990 0 0 {name=l1367 lab=vss}
C {devices/lab_pin.sym} 1420 8960 0 0 {name=l1368 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 9120 0 0 {name=CC14_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 9090 0 0 {name=l1369 lab=vc}
C {devices/lab_pin.sym} 0 9150 0 0 {name=l1370 lab=nc14_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 9120 0 0 {name=MNC14_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 9090 0 0 {name=l1371 lab=nc14_4}
C {devices/lab_pin.sym} 180 9120 0 0 {name=l1372 lab=tc14}
C {devices/lab_pin.sym} 220 9150 0 0 {name=l1373 lab=vss}
C {devices/lab_pin.sym} 220 9120 0 0 {name=l1374 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 9120 0 0 {name=CC14_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 9090 0 0 {name=l1375 lab=vc}
C {devices/lab_pin.sym} 400 9150 0 0 {name=l1376 lab=nc14_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 9120 0 0 {name=MNC14_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 9090 0 0 {name=l1377 lab=nc14_5}
C {devices/lab_pin.sym} 580 9120 0 0 {name=l1378 lab=tc14}
C {devices/lab_pin.sym} 620 9150 0 0 {name=l1379 lab=vss}
C {devices/lab_pin.sym} 620 9120 0 0 {name=l1380 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 9120 0 0 {name=CC14_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 9090 0 0 {name=l1381 lab=vc}
C {devices/lab_pin.sym} 800 9150 0 0 {name=l1382 lab=nc14_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 9120 0 0 {name=MNC14_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 9090 0 0 {name=l1383 lab=nc14_6}
C {devices/lab_pin.sym} 980 9120 0 0 {name=l1384 lab=tc14}
C {devices/lab_pin.sym} 1020 9150 0 0 {name=l1385 lab=vss}
C {devices/lab_pin.sym} 1020 9120 0 0 {name=l1386 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 9120 0 0 {name=CC14_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 9090 0 0 {name=l1387 lab=vc}
C {devices/lab_pin.sym} 1200 9150 0 0 {name=l1388 lab=nc14_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 9120 0 0 {name=MNC14_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 9090 0 0 {name=l1389 lab=nc14_7}
C {devices/lab_pin.sym} 1380 9120 0 0 {name=l1390 lab=tc14}
C {devices/lab_pin.sym} 1420 9150 0 0 {name=l1391 lab=vss}
C {devices/lab_pin.sym} 1420 9120 0 0 {name=l1392 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 9280 0 0 {name=CC14_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 9250 0 0 {name=l1393 lab=vc}
C {devices/lab_pin.sym} 0 9310 0 0 {name=l1394 lab=nc14_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 9280 0 0 {name=MNC14_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 9250 0 0 {name=l1395 lab=nc14_8}
C {devices/lab_pin.sym} 180 9280 0 0 {name=l1396 lab=tc14}
C {devices/lab_pin.sym} 220 9310 0 0 {name=l1397 lab=vss}
C {devices/lab_pin.sym} 220 9280 0 0 {name=l1398 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 9280 0 0 {name=CC14_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 9250 0 0 {name=l1399 lab=vc}
C {devices/lab_pin.sym} 400 9310 0 0 {name=l1400 lab=nc14_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 9280 0 0 {name=MNC14_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 9250 0 0 {name=l1401 lab=nc14_9}
C {devices/lab_pin.sym} 580 9280 0 0 {name=l1402 lab=tc14}
C {devices/lab_pin.sym} 620 9310 0 0 {name=l1403 lab=vss}
C {devices/lab_pin.sym} 620 9280 0 0 {name=l1404 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 9280 0 0 {name=CC14_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 9250 0 0 {name=l1405 lab=vc}
C {devices/lab_pin.sym} 800 9310 0 0 {name=l1406 lab=nc14_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 9280 0 0 {name=MNC14_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 9250 0 0 {name=l1407 lab=nc14_10}
C {devices/lab_pin.sym} 980 9280 0 0 {name=l1408 lab=tc14}
C {devices/lab_pin.sym} 1020 9310 0 0 {name=l1409 lab=vss}
C {devices/lab_pin.sym} 1020 9280 0 0 {name=l1410 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 9280 0 0 {name=CC14_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 9250 0 0 {name=l1411 lab=vc}
C {devices/lab_pin.sym} 1200 9310 0 0 {name=l1412 lab=nc14_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 9280 0 0 {name=MNC14_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 9250 0 0 {name=l1413 lab=nc14_11}
C {devices/lab_pin.sym} 1380 9280 0 0 {name=l1414 lab=tc14}
C {devices/lab_pin.sym} 1420 9310 0 0 {name=l1415 lab=vss}
C {devices/lab_pin.sym} 1420 9280 0 0 {name=l1416 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 9440 0 0 {name=CC14_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 9410 0 0 {name=l1417 lab=vc}
C {devices/lab_pin.sym} 0 9470 0 0 {name=l1418 lab=nc14_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 9440 0 0 {name=MNC14_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 9410 0 0 {name=l1419 lab=nc14_12}
C {devices/lab_pin.sym} 180 9440 0 0 {name=l1420 lab=tc14}
C {devices/lab_pin.sym} 220 9470 0 0 {name=l1421 lab=vss}
C {devices/lab_pin.sym} 220 9440 0 0 {name=l1422 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 9440 0 0 {name=CC14_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 9410 0 0 {name=l1423 lab=vc}
C {devices/lab_pin.sym} 400 9470 0 0 {name=l1424 lab=nc14_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 9440 0 0 {name=MNC14_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 9410 0 0 {name=l1425 lab=nc14_13}
C {devices/lab_pin.sym} 580 9440 0 0 {name=l1426 lab=tc14}
C {devices/lab_pin.sym} 620 9470 0 0 {name=l1427 lab=vss}
C {devices/lab_pin.sym} 620 9440 0 0 {name=l1428 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 9440 0 0 {name=CC14_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 9410 0 0 {name=l1429 lab=vc}
C {devices/lab_pin.sym} 800 9470 0 0 {name=l1430 lab=nc14_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 9440 0 0 {name=MNC14_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 9410 0 0 {name=l1431 lab=nc14_14}
C {devices/lab_pin.sym} 980 9440 0 0 {name=l1432 lab=tc14}
C {devices/lab_pin.sym} 1020 9470 0 0 {name=l1433 lab=vss}
C {devices/lab_pin.sym} 1020 9440 0 0 {name=l1434 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 9440 0 0 {name=CC14_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 9410 0 0 {name=l1435 lab=vc}
C {devices/lab_pin.sym} 1200 9470 0 0 {name=l1436 lab=nc14_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 9440 0 0 {name=MNC14_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 9410 0 0 {name=l1437 lab=nc14_15}
C {devices/lab_pin.sym} 1380 9440 0 0 {name=l1438 lab=tc14}
C {devices/lab_pin.sym} 1420 9470 0 0 {name=l1439 lab=vss}
C {devices/lab_pin.sym} 1420 9440 0 0 {name=l1440 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 9600 0 0 {name=CC15_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 9570 0 0 {name=l1441 lab=vc}
C {devices/lab_pin.sym} 0 9630 0 0 {name=l1442 lab=nc15_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 9600 0 0 {name=MNC15_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 9570 0 0 {name=l1443 lab=nc15_0}
C {devices/lab_pin.sym} 180 9600 0 0 {name=l1444 lab=tc15}
C {devices/lab_pin.sym} 220 9630 0 0 {name=l1445 lab=vss}
C {devices/lab_pin.sym} 220 9600 0 0 {name=l1446 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 9600 0 0 {name=CC15_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 9570 0 0 {name=l1447 lab=vc}
C {devices/lab_pin.sym} 400 9630 0 0 {name=l1448 lab=nc15_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 9600 0 0 {name=MNC15_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 9570 0 0 {name=l1449 lab=nc15_1}
C {devices/lab_pin.sym} 580 9600 0 0 {name=l1450 lab=tc15}
C {devices/lab_pin.sym} 620 9630 0 0 {name=l1451 lab=vss}
C {devices/lab_pin.sym} 620 9600 0 0 {name=l1452 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 9600 0 0 {name=CC15_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 9570 0 0 {name=l1453 lab=vc}
C {devices/lab_pin.sym} 800 9630 0 0 {name=l1454 lab=nc15_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 9600 0 0 {name=MNC15_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 9570 0 0 {name=l1455 lab=nc15_2}
C {devices/lab_pin.sym} 980 9600 0 0 {name=l1456 lab=tc15}
C {devices/lab_pin.sym} 1020 9630 0 0 {name=l1457 lab=vss}
C {devices/lab_pin.sym} 1020 9600 0 0 {name=l1458 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 9600 0 0 {name=CC15_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 9570 0 0 {name=l1459 lab=vc}
C {devices/lab_pin.sym} 1200 9630 0 0 {name=l1460 lab=nc15_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 9600 0 0 {name=MNC15_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 9570 0 0 {name=l1461 lab=nc15_3}
C {devices/lab_pin.sym} 1380 9600 0 0 {name=l1462 lab=tc15}
C {devices/lab_pin.sym} 1420 9630 0 0 {name=l1463 lab=vss}
C {devices/lab_pin.sym} 1420 9600 0 0 {name=l1464 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 9760 0 0 {name=CC15_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 9730 0 0 {name=l1465 lab=vc}
C {devices/lab_pin.sym} 0 9790 0 0 {name=l1466 lab=nc15_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 9760 0 0 {name=MNC15_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 9730 0 0 {name=l1467 lab=nc15_4}
C {devices/lab_pin.sym} 180 9760 0 0 {name=l1468 lab=tc15}
C {devices/lab_pin.sym} 220 9790 0 0 {name=l1469 lab=vss}
C {devices/lab_pin.sym} 220 9760 0 0 {name=l1470 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 9760 0 0 {name=CC15_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 9730 0 0 {name=l1471 lab=vc}
C {devices/lab_pin.sym} 400 9790 0 0 {name=l1472 lab=nc15_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 9760 0 0 {name=MNC15_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 9730 0 0 {name=l1473 lab=nc15_5}
C {devices/lab_pin.sym} 580 9760 0 0 {name=l1474 lab=tc15}
C {devices/lab_pin.sym} 620 9790 0 0 {name=l1475 lab=vss}
C {devices/lab_pin.sym} 620 9760 0 0 {name=l1476 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 9760 0 0 {name=CC15_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 9730 0 0 {name=l1477 lab=vc}
C {devices/lab_pin.sym} 800 9790 0 0 {name=l1478 lab=nc15_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 9760 0 0 {name=MNC15_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 9730 0 0 {name=l1479 lab=nc15_6}
C {devices/lab_pin.sym} 980 9760 0 0 {name=l1480 lab=tc15}
C {devices/lab_pin.sym} 1020 9790 0 0 {name=l1481 lab=vss}
C {devices/lab_pin.sym} 1020 9760 0 0 {name=l1482 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 9760 0 0 {name=CC15_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 9730 0 0 {name=l1483 lab=vc}
C {devices/lab_pin.sym} 1200 9790 0 0 {name=l1484 lab=nc15_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 9760 0 0 {name=MNC15_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 9730 0 0 {name=l1485 lab=nc15_7}
C {devices/lab_pin.sym} 1380 9760 0 0 {name=l1486 lab=tc15}
C {devices/lab_pin.sym} 1420 9790 0 0 {name=l1487 lab=vss}
C {devices/lab_pin.sym} 1420 9760 0 0 {name=l1488 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 9920 0 0 {name=CC15_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 9890 0 0 {name=l1489 lab=vc}
C {devices/lab_pin.sym} 0 9950 0 0 {name=l1490 lab=nc15_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 9920 0 0 {name=MNC15_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 9890 0 0 {name=l1491 lab=nc15_8}
C {devices/lab_pin.sym} 180 9920 0 0 {name=l1492 lab=tc15}
C {devices/lab_pin.sym} 220 9950 0 0 {name=l1493 lab=vss}
C {devices/lab_pin.sym} 220 9920 0 0 {name=l1494 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 9920 0 0 {name=CC15_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 9890 0 0 {name=l1495 lab=vc}
C {devices/lab_pin.sym} 400 9950 0 0 {name=l1496 lab=nc15_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 9920 0 0 {name=MNC15_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 9890 0 0 {name=l1497 lab=nc15_9}
C {devices/lab_pin.sym} 580 9920 0 0 {name=l1498 lab=tc15}
C {devices/lab_pin.sym} 620 9950 0 0 {name=l1499 lab=vss}
C {devices/lab_pin.sym} 620 9920 0 0 {name=l1500 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 9920 0 0 {name=CC15_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 9890 0 0 {name=l1501 lab=vc}
C {devices/lab_pin.sym} 800 9950 0 0 {name=l1502 lab=nc15_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 9920 0 0 {name=MNC15_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 9890 0 0 {name=l1503 lab=nc15_10}
C {devices/lab_pin.sym} 980 9920 0 0 {name=l1504 lab=tc15}
C {devices/lab_pin.sym} 1020 9950 0 0 {name=l1505 lab=vss}
C {devices/lab_pin.sym} 1020 9920 0 0 {name=l1506 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 9920 0 0 {name=CC15_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 9890 0 0 {name=l1507 lab=vc}
C {devices/lab_pin.sym} 1200 9950 0 0 {name=l1508 lab=nc15_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 9920 0 0 {name=MNC15_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 9890 0 0 {name=l1509 lab=nc15_11}
C {devices/lab_pin.sym} 1380 9920 0 0 {name=l1510 lab=tc15}
C {devices/lab_pin.sym} 1420 9950 0 0 {name=l1511 lab=vss}
C {devices/lab_pin.sym} 1420 9920 0 0 {name=l1512 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 10080 0 0 {name=CC15_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 10050 0 0 {name=l1513 lab=vc}
C {devices/lab_pin.sym} 0 10110 0 0 {name=l1514 lab=nc15_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 10080 0 0 {name=MNC15_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 10050 0 0 {name=l1515 lab=nc15_12}
C {devices/lab_pin.sym} 180 10080 0 0 {name=l1516 lab=tc15}
C {devices/lab_pin.sym} 220 10110 0 0 {name=l1517 lab=vss}
C {devices/lab_pin.sym} 220 10080 0 0 {name=l1518 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 10080 0 0 {name=CC15_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 10050 0 0 {name=l1519 lab=vc}
C {devices/lab_pin.sym} 400 10110 0 0 {name=l1520 lab=nc15_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 10080 0 0 {name=MNC15_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 10050 0 0 {name=l1521 lab=nc15_13}
C {devices/lab_pin.sym} 580 10080 0 0 {name=l1522 lab=tc15}
C {devices/lab_pin.sym} 620 10110 0 0 {name=l1523 lab=vss}
C {devices/lab_pin.sym} 620 10080 0 0 {name=l1524 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 10080 0 0 {name=CC15_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 10050 0 0 {name=l1525 lab=vc}
C {devices/lab_pin.sym} 800 10110 0 0 {name=l1526 lab=nc15_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 10080 0 0 {name=MNC15_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 10050 0 0 {name=l1527 lab=nc15_14}
C {devices/lab_pin.sym} 980 10080 0 0 {name=l1528 lab=tc15}
C {devices/lab_pin.sym} 1020 10110 0 0 {name=l1529 lab=vss}
C {devices/lab_pin.sym} 1020 10080 0 0 {name=l1530 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 10080 0 0 {name=CC15_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 10050 0 0 {name=l1531 lab=vc}
C {devices/lab_pin.sym} 1200 10110 0 0 {name=l1532 lab=nc15_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 10080 0 0 {name=MNC15_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 10050 0 0 {name=l1533 lab=nc15_15}
C {devices/lab_pin.sym} 1380 10080 0 0 {name=l1534 lab=tc15}
C {devices/lab_pin.sym} 1420 10110 0 0 {name=l1535 lab=vss}
C {devices/lab_pin.sym} 1420 10080 0 0 {name=l1536 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 10240 0 0 {name=CC16_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 10210 0 0 {name=l1537 lab=vc}
C {devices/lab_pin.sym} 0 10270 0 0 {name=l1538 lab=nc16_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 10240 0 0 {name=MNC16_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 10210 0 0 {name=l1539 lab=nc16_0}
C {devices/lab_pin.sym} 180 10240 0 0 {name=l1540 lab=tc16}
C {devices/lab_pin.sym} 220 10270 0 0 {name=l1541 lab=vss}
C {devices/lab_pin.sym} 220 10240 0 0 {name=l1542 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 10240 0 0 {name=CC16_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 10210 0 0 {name=l1543 lab=vc}
C {devices/lab_pin.sym} 400 10270 0 0 {name=l1544 lab=nc16_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 10240 0 0 {name=MNC16_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 10210 0 0 {name=l1545 lab=nc16_1}
C {devices/lab_pin.sym} 580 10240 0 0 {name=l1546 lab=tc16}
C {devices/lab_pin.sym} 620 10270 0 0 {name=l1547 lab=vss}
C {devices/lab_pin.sym} 620 10240 0 0 {name=l1548 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 10240 0 0 {name=CC16_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 10210 0 0 {name=l1549 lab=vc}
C {devices/lab_pin.sym} 800 10270 0 0 {name=l1550 lab=nc16_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 10240 0 0 {name=MNC16_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 10210 0 0 {name=l1551 lab=nc16_2}
C {devices/lab_pin.sym} 980 10240 0 0 {name=l1552 lab=tc16}
C {devices/lab_pin.sym} 1020 10270 0 0 {name=l1553 lab=vss}
C {devices/lab_pin.sym} 1020 10240 0 0 {name=l1554 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 10240 0 0 {name=CC16_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 10210 0 0 {name=l1555 lab=vc}
C {devices/lab_pin.sym} 1200 10270 0 0 {name=l1556 lab=nc16_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 10240 0 0 {name=MNC16_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 10210 0 0 {name=l1557 lab=nc16_3}
C {devices/lab_pin.sym} 1380 10240 0 0 {name=l1558 lab=tc16}
C {devices/lab_pin.sym} 1420 10270 0 0 {name=l1559 lab=vss}
C {devices/lab_pin.sym} 1420 10240 0 0 {name=l1560 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 10400 0 0 {name=CC16_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 10370 0 0 {name=l1561 lab=vc}
C {devices/lab_pin.sym} 0 10430 0 0 {name=l1562 lab=nc16_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 10400 0 0 {name=MNC16_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 10370 0 0 {name=l1563 lab=nc16_4}
C {devices/lab_pin.sym} 180 10400 0 0 {name=l1564 lab=tc16}
C {devices/lab_pin.sym} 220 10430 0 0 {name=l1565 lab=vss}
C {devices/lab_pin.sym} 220 10400 0 0 {name=l1566 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 10400 0 0 {name=CC16_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 10370 0 0 {name=l1567 lab=vc}
C {devices/lab_pin.sym} 400 10430 0 0 {name=l1568 lab=nc16_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 10400 0 0 {name=MNC16_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 10370 0 0 {name=l1569 lab=nc16_5}
C {devices/lab_pin.sym} 580 10400 0 0 {name=l1570 lab=tc16}
C {devices/lab_pin.sym} 620 10430 0 0 {name=l1571 lab=vss}
C {devices/lab_pin.sym} 620 10400 0 0 {name=l1572 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 10400 0 0 {name=CC16_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 10370 0 0 {name=l1573 lab=vc}
C {devices/lab_pin.sym} 800 10430 0 0 {name=l1574 lab=nc16_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 10400 0 0 {name=MNC16_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 10370 0 0 {name=l1575 lab=nc16_6}
C {devices/lab_pin.sym} 980 10400 0 0 {name=l1576 lab=tc16}
C {devices/lab_pin.sym} 1020 10430 0 0 {name=l1577 lab=vss}
C {devices/lab_pin.sym} 1020 10400 0 0 {name=l1578 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 10400 0 0 {name=CC16_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 10370 0 0 {name=l1579 lab=vc}
C {devices/lab_pin.sym} 1200 10430 0 0 {name=l1580 lab=nc16_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 10400 0 0 {name=MNC16_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 10370 0 0 {name=l1581 lab=nc16_7}
C {devices/lab_pin.sym} 1380 10400 0 0 {name=l1582 lab=tc16}
C {devices/lab_pin.sym} 1420 10430 0 0 {name=l1583 lab=vss}
C {devices/lab_pin.sym} 1420 10400 0 0 {name=l1584 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 10560 0 0 {name=CC16_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 10530 0 0 {name=l1585 lab=vc}
C {devices/lab_pin.sym} 0 10590 0 0 {name=l1586 lab=nc16_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 10560 0 0 {name=MNC16_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 10530 0 0 {name=l1587 lab=nc16_8}
C {devices/lab_pin.sym} 180 10560 0 0 {name=l1588 lab=tc16}
C {devices/lab_pin.sym} 220 10590 0 0 {name=l1589 lab=vss}
C {devices/lab_pin.sym} 220 10560 0 0 {name=l1590 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 10560 0 0 {name=CC16_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 10530 0 0 {name=l1591 lab=vc}
C {devices/lab_pin.sym} 400 10590 0 0 {name=l1592 lab=nc16_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 10560 0 0 {name=MNC16_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 10530 0 0 {name=l1593 lab=nc16_9}
C {devices/lab_pin.sym} 580 10560 0 0 {name=l1594 lab=tc16}
C {devices/lab_pin.sym} 620 10590 0 0 {name=l1595 lab=vss}
C {devices/lab_pin.sym} 620 10560 0 0 {name=l1596 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 10560 0 0 {name=CC16_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 10530 0 0 {name=l1597 lab=vc}
C {devices/lab_pin.sym} 800 10590 0 0 {name=l1598 lab=nc16_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 10560 0 0 {name=MNC16_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 10530 0 0 {name=l1599 lab=nc16_10}
C {devices/lab_pin.sym} 980 10560 0 0 {name=l1600 lab=tc16}
C {devices/lab_pin.sym} 1020 10590 0 0 {name=l1601 lab=vss}
C {devices/lab_pin.sym} 1020 10560 0 0 {name=l1602 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 10560 0 0 {name=CC16_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 10530 0 0 {name=l1603 lab=vc}
C {devices/lab_pin.sym} 1200 10590 0 0 {name=l1604 lab=nc16_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 10560 0 0 {name=MNC16_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 10530 0 0 {name=l1605 lab=nc16_11}
C {devices/lab_pin.sym} 1380 10560 0 0 {name=l1606 lab=tc16}
C {devices/lab_pin.sym} 1420 10590 0 0 {name=l1607 lab=vss}
C {devices/lab_pin.sym} 1420 10560 0 0 {name=l1608 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 10720 0 0 {name=CC16_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 10690 0 0 {name=l1609 lab=vc}
C {devices/lab_pin.sym} 0 10750 0 0 {name=l1610 lab=nc16_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 10720 0 0 {name=MNC16_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 10690 0 0 {name=l1611 lab=nc16_12}
C {devices/lab_pin.sym} 180 10720 0 0 {name=l1612 lab=tc16}
C {devices/lab_pin.sym} 220 10750 0 0 {name=l1613 lab=vss}
C {devices/lab_pin.sym} 220 10720 0 0 {name=l1614 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 10720 0 0 {name=CC16_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 10690 0 0 {name=l1615 lab=vc}
C {devices/lab_pin.sym} 400 10750 0 0 {name=l1616 lab=nc16_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 10720 0 0 {name=MNC16_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 10690 0 0 {name=l1617 lab=nc16_13}
C {devices/lab_pin.sym} 580 10720 0 0 {name=l1618 lab=tc16}
C {devices/lab_pin.sym} 620 10750 0 0 {name=l1619 lab=vss}
C {devices/lab_pin.sym} 620 10720 0 0 {name=l1620 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 10720 0 0 {name=CC16_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 10690 0 0 {name=l1621 lab=vc}
C {devices/lab_pin.sym} 800 10750 0 0 {name=l1622 lab=nc16_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 10720 0 0 {name=MNC16_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 10690 0 0 {name=l1623 lab=nc16_14}
C {devices/lab_pin.sym} 980 10720 0 0 {name=l1624 lab=tc16}
C {devices/lab_pin.sym} 1020 10750 0 0 {name=l1625 lab=vss}
C {devices/lab_pin.sym} 1020 10720 0 0 {name=l1626 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 10720 0 0 {name=CC16_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 10690 0 0 {name=l1627 lab=vc}
C {devices/lab_pin.sym} 1200 10750 0 0 {name=l1628 lab=nc16_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 10720 0 0 {name=MNC16_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 10690 0 0 {name=l1629 lab=nc16_15}
C {devices/lab_pin.sym} 1380 10720 0 0 {name=l1630 lab=tc16}
C {devices/lab_pin.sym} 1420 10750 0 0 {name=l1631 lab=vss}
C {devices/lab_pin.sym} 1420 10720 0 0 {name=l1632 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 10880 0 0 {name=CC17_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 10850 0 0 {name=l1633 lab=vc}
C {devices/lab_pin.sym} 0 10910 0 0 {name=l1634 lab=nc17_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 10880 0 0 {name=MNC17_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 10850 0 0 {name=l1635 lab=nc17_0}
C {devices/lab_pin.sym} 180 10880 0 0 {name=l1636 lab=tc17}
C {devices/lab_pin.sym} 220 10910 0 0 {name=l1637 lab=vss}
C {devices/lab_pin.sym} 220 10880 0 0 {name=l1638 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 10880 0 0 {name=CC17_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 10850 0 0 {name=l1639 lab=vc}
C {devices/lab_pin.sym} 400 10910 0 0 {name=l1640 lab=nc17_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 10880 0 0 {name=MNC17_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 10850 0 0 {name=l1641 lab=nc17_1}
C {devices/lab_pin.sym} 580 10880 0 0 {name=l1642 lab=tc17}
C {devices/lab_pin.sym} 620 10910 0 0 {name=l1643 lab=vss}
C {devices/lab_pin.sym} 620 10880 0 0 {name=l1644 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 10880 0 0 {name=CC17_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 10850 0 0 {name=l1645 lab=vc}
C {devices/lab_pin.sym} 800 10910 0 0 {name=l1646 lab=nc17_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 10880 0 0 {name=MNC17_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 10850 0 0 {name=l1647 lab=nc17_2}
C {devices/lab_pin.sym} 980 10880 0 0 {name=l1648 lab=tc17}
C {devices/lab_pin.sym} 1020 10910 0 0 {name=l1649 lab=vss}
C {devices/lab_pin.sym} 1020 10880 0 0 {name=l1650 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 10880 0 0 {name=CC17_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 10850 0 0 {name=l1651 lab=vc}
C {devices/lab_pin.sym} 1200 10910 0 0 {name=l1652 lab=nc17_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 10880 0 0 {name=MNC17_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 10850 0 0 {name=l1653 lab=nc17_3}
C {devices/lab_pin.sym} 1380 10880 0 0 {name=l1654 lab=tc17}
C {devices/lab_pin.sym} 1420 10910 0 0 {name=l1655 lab=vss}
C {devices/lab_pin.sym} 1420 10880 0 0 {name=l1656 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 11040 0 0 {name=CC17_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 11010 0 0 {name=l1657 lab=vc}
C {devices/lab_pin.sym} 0 11070 0 0 {name=l1658 lab=nc17_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 11040 0 0 {name=MNC17_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 11010 0 0 {name=l1659 lab=nc17_4}
C {devices/lab_pin.sym} 180 11040 0 0 {name=l1660 lab=tc17}
C {devices/lab_pin.sym} 220 11070 0 0 {name=l1661 lab=vss}
C {devices/lab_pin.sym} 220 11040 0 0 {name=l1662 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 11040 0 0 {name=CC17_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 11010 0 0 {name=l1663 lab=vc}
C {devices/lab_pin.sym} 400 11070 0 0 {name=l1664 lab=nc17_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 11040 0 0 {name=MNC17_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 11010 0 0 {name=l1665 lab=nc17_5}
C {devices/lab_pin.sym} 580 11040 0 0 {name=l1666 lab=tc17}
C {devices/lab_pin.sym} 620 11070 0 0 {name=l1667 lab=vss}
C {devices/lab_pin.sym} 620 11040 0 0 {name=l1668 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 11040 0 0 {name=CC17_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 11010 0 0 {name=l1669 lab=vc}
C {devices/lab_pin.sym} 800 11070 0 0 {name=l1670 lab=nc17_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 11040 0 0 {name=MNC17_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 11010 0 0 {name=l1671 lab=nc17_6}
C {devices/lab_pin.sym} 980 11040 0 0 {name=l1672 lab=tc17}
C {devices/lab_pin.sym} 1020 11070 0 0 {name=l1673 lab=vss}
C {devices/lab_pin.sym} 1020 11040 0 0 {name=l1674 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 11040 0 0 {name=CC17_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 11010 0 0 {name=l1675 lab=vc}
C {devices/lab_pin.sym} 1200 11070 0 0 {name=l1676 lab=nc17_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 11040 0 0 {name=MNC17_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 11010 0 0 {name=l1677 lab=nc17_7}
C {devices/lab_pin.sym} 1380 11040 0 0 {name=l1678 lab=tc17}
C {devices/lab_pin.sym} 1420 11070 0 0 {name=l1679 lab=vss}
C {devices/lab_pin.sym} 1420 11040 0 0 {name=l1680 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 11200 0 0 {name=CC17_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 11170 0 0 {name=l1681 lab=vc}
C {devices/lab_pin.sym} 0 11230 0 0 {name=l1682 lab=nc17_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 11200 0 0 {name=MNC17_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 11170 0 0 {name=l1683 lab=nc17_8}
C {devices/lab_pin.sym} 180 11200 0 0 {name=l1684 lab=tc17}
C {devices/lab_pin.sym} 220 11230 0 0 {name=l1685 lab=vss}
C {devices/lab_pin.sym} 220 11200 0 0 {name=l1686 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 11200 0 0 {name=CC17_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 11170 0 0 {name=l1687 lab=vc}
C {devices/lab_pin.sym} 400 11230 0 0 {name=l1688 lab=nc17_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 11200 0 0 {name=MNC17_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 11170 0 0 {name=l1689 lab=nc17_9}
C {devices/lab_pin.sym} 580 11200 0 0 {name=l1690 lab=tc17}
C {devices/lab_pin.sym} 620 11230 0 0 {name=l1691 lab=vss}
C {devices/lab_pin.sym} 620 11200 0 0 {name=l1692 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 11200 0 0 {name=CC17_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 11170 0 0 {name=l1693 lab=vc}
C {devices/lab_pin.sym} 800 11230 0 0 {name=l1694 lab=nc17_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 11200 0 0 {name=MNC17_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 11170 0 0 {name=l1695 lab=nc17_10}
C {devices/lab_pin.sym} 980 11200 0 0 {name=l1696 lab=tc17}
C {devices/lab_pin.sym} 1020 11230 0 0 {name=l1697 lab=vss}
C {devices/lab_pin.sym} 1020 11200 0 0 {name=l1698 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 11200 0 0 {name=CC17_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 11170 0 0 {name=l1699 lab=vc}
C {devices/lab_pin.sym} 1200 11230 0 0 {name=l1700 lab=nc17_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 11200 0 0 {name=MNC17_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 11170 0 0 {name=l1701 lab=nc17_11}
C {devices/lab_pin.sym} 1380 11200 0 0 {name=l1702 lab=tc17}
C {devices/lab_pin.sym} 1420 11230 0 0 {name=l1703 lab=vss}
C {devices/lab_pin.sym} 1420 11200 0 0 {name=l1704 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 11360 0 0 {name=CC17_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 11330 0 0 {name=l1705 lab=vc}
C {devices/lab_pin.sym} 0 11390 0 0 {name=l1706 lab=nc17_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 11360 0 0 {name=MNC17_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 11330 0 0 {name=l1707 lab=nc17_12}
C {devices/lab_pin.sym} 180 11360 0 0 {name=l1708 lab=tc17}
C {devices/lab_pin.sym} 220 11390 0 0 {name=l1709 lab=vss}
C {devices/lab_pin.sym} 220 11360 0 0 {name=l1710 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 11360 0 0 {name=CC17_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 11330 0 0 {name=l1711 lab=vc}
C {devices/lab_pin.sym} 400 11390 0 0 {name=l1712 lab=nc17_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 11360 0 0 {name=MNC17_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 11330 0 0 {name=l1713 lab=nc17_13}
C {devices/lab_pin.sym} 580 11360 0 0 {name=l1714 lab=tc17}
C {devices/lab_pin.sym} 620 11390 0 0 {name=l1715 lab=vss}
C {devices/lab_pin.sym} 620 11360 0 0 {name=l1716 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 11360 0 0 {name=CC17_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 11330 0 0 {name=l1717 lab=vc}
C {devices/lab_pin.sym} 800 11390 0 0 {name=l1718 lab=nc17_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 11360 0 0 {name=MNC17_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 11330 0 0 {name=l1719 lab=nc17_14}
C {devices/lab_pin.sym} 980 11360 0 0 {name=l1720 lab=tc17}
C {devices/lab_pin.sym} 1020 11390 0 0 {name=l1721 lab=vss}
C {devices/lab_pin.sym} 1020 11360 0 0 {name=l1722 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 11360 0 0 {name=CC17_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 11330 0 0 {name=l1723 lab=vc}
C {devices/lab_pin.sym} 1200 11390 0 0 {name=l1724 lab=nc17_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 11360 0 0 {name=MNC17_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 11330 0 0 {name=l1725 lab=nc17_15}
C {devices/lab_pin.sym} 1380 11360 0 0 {name=l1726 lab=tc17}
C {devices/lab_pin.sym} 1420 11390 0 0 {name=l1727 lab=vss}
C {devices/lab_pin.sym} 1420 11360 0 0 {name=l1728 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 11520 0 0 {name=CC18_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 11490 0 0 {name=l1729 lab=vc}
C {devices/lab_pin.sym} 0 11550 0 0 {name=l1730 lab=nc18_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 11520 0 0 {name=MNC18_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 11490 0 0 {name=l1731 lab=nc18_0}
C {devices/lab_pin.sym} 180 11520 0 0 {name=l1732 lab=tc18}
C {devices/lab_pin.sym} 220 11550 0 0 {name=l1733 lab=vss}
C {devices/lab_pin.sym} 220 11520 0 0 {name=l1734 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 11520 0 0 {name=CC18_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 11490 0 0 {name=l1735 lab=vc}
C {devices/lab_pin.sym} 400 11550 0 0 {name=l1736 lab=nc18_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 11520 0 0 {name=MNC18_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 11490 0 0 {name=l1737 lab=nc18_1}
C {devices/lab_pin.sym} 580 11520 0 0 {name=l1738 lab=tc18}
C {devices/lab_pin.sym} 620 11550 0 0 {name=l1739 lab=vss}
C {devices/lab_pin.sym} 620 11520 0 0 {name=l1740 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 11520 0 0 {name=CC18_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 11490 0 0 {name=l1741 lab=vc}
C {devices/lab_pin.sym} 800 11550 0 0 {name=l1742 lab=nc18_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 11520 0 0 {name=MNC18_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 11490 0 0 {name=l1743 lab=nc18_2}
C {devices/lab_pin.sym} 980 11520 0 0 {name=l1744 lab=tc18}
C {devices/lab_pin.sym} 1020 11550 0 0 {name=l1745 lab=vss}
C {devices/lab_pin.sym} 1020 11520 0 0 {name=l1746 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 11520 0 0 {name=CC18_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 11490 0 0 {name=l1747 lab=vc}
C {devices/lab_pin.sym} 1200 11550 0 0 {name=l1748 lab=nc18_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 11520 0 0 {name=MNC18_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 11490 0 0 {name=l1749 lab=nc18_3}
C {devices/lab_pin.sym} 1380 11520 0 0 {name=l1750 lab=tc18}
C {devices/lab_pin.sym} 1420 11550 0 0 {name=l1751 lab=vss}
C {devices/lab_pin.sym} 1420 11520 0 0 {name=l1752 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 11680 0 0 {name=CC18_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 11650 0 0 {name=l1753 lab=vc}
C {devices/lab_pin.sym} 0 11710 0 0 {name=l1754 lab=nc18_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 11680 0 0 {name=MNC18_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 11650 0 0 {name=l1755 lab=nc18_4}
C {devices/lab_pin.sym} 180 11680 0 0 {name=l1756 lab=tc18}
C {devices/lab_pin.sym} 220 11710 0 0 {name=l1757 lab=vss}
C {devices/lab_pin.sym} 220 11680 0 0 {name=l1758 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 11680 0 0 {name=CC18_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 11650 0 0 {name=l1759 lab=vc}
C {devices/lab_pin.sym} 400 11710 0 0 {name=l1760 lab=nc18_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 11680 0 0 {name=MNC18_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 11650 0 0 {name=l1761 lab=nc18_5}
C {devices/lab_pin.sym} 580 11680 0 0 {name=l1762 lab=tc18}
C {devices/lab_pin.sym} 620 11710 0 0 {name=l1763 lab=vss}
C {devices/lab_pin.sym} 620 11680 0 0 {name=l1764 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 11680 0 0 {name=CC18_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 11650 0 0 {name=l1765 lab=vc}
C {devices/lab_pin.sym} 800 11710 0 0 {name=l1766 lab=nc18_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 11680 0 0 {name=MNC18_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 11650 0 0 {name=l1767 lab=nc18_6}
C {devices/lab_pin.sym} 980 11680 0 0 {name=l1768 lab=tc18}
C {devices/lab_pin.sym} 1020 11710 0 0 {name=l1769 lab=vss}
C {devices/lab_pin.sym} 1020 11680 0 0 {name=l1770 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 11680 0 0 {name=CC18_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 11650 0 0 {name=l1771 lab=vc}
C {devices/lab_pin.sym} 1200 11710 0 0 {name=l1772 lab=nc18_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 11680 0 0 {name=MNC18_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 11650 0 0 {name=l1773 lab=nc18_7}
C {devices/lab_pin.sym} 1380 11680 0 0 {name=l1774 lab=tc18}
C {devices/lab_pin.sym} 1420 11710 0 0 {name=l1775 lab=vss}
C {devices/lab_pin.sym} 1420 11680 0 0 {name=l1776 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 11840 0 0 {name=CC18_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 11810 0 0 {name=l1777 lab=vc}
C {devices/lab_pin.sym} 0 11870 0 0 {name=l1778 lab=nc18_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 11840 0 0 {name=MNC18_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 11810 0 0 {name=l1779 lab=nc18_8}
C {devices/lab_pin.sym} 180 11840 0 0 {name=l1780 lab=tc18}
C {devices/lab_pin.sym} 220 11870 0 0 {name=l1781 lab=vss}
C {devices/lab_pin.sym} 220 11840 0 0 {name=l1782 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 11840 0 0 {name=CC18_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 11810 0 0 {name=l1783 lab=vc}
C {devices/lab_pin.sym} 400 11870 0 0 {name=l1784 lab=nc18_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 11840 0 0 {name=MNC18_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 11810 0 0 {name=l1785 lab=nc18_9}
C {devices/lab_pin.sym} 580 11840 0 0 {name=l1786 lab=tc18}
C {devices/lab_pin.sym} 620 11870 0 0 {name=l1787 lab=vss}
C {devices/lab_pin.sym} 620 11840 0 0 {name=l1788 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 11840 0 0 {name=CC18_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 11810 0 0 {name=l1789 lab=vc}
C {devices/lab_pin.sym} 800 11870 0 0 {name=l1790 lab=nc18_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 11840 0 0 {name=MNC18_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 11810 0 0 {name=l1791 lab=nc18_10}
C {devices/lab_pin.sym} 980 11840 0 0 {name=l1792 lab=tc18}
C {devices/lab_pin.sym} 1020 11870 0 0 {name=l1793 lab=vss}
C {devices/lab_pin.sym} 1020 11840 0 0 {name=l1794 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 11840 0 0 {name=CC18_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 11810 0 0 {name=l1795 lab=vc}
C {devices/lab_pin.sym} 1200 11870 0 0 {name=l1796 lab=nc18_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 11840 0 0 {name=MNC18_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 11810 0 0 {name=l1797 lab=nc18_11}
C {devices/lab_pin.sym} 1380 11840 0 0 {name=l1798 lab=tc18}
C {devices/lab_pin.sym} 1420 11870 0 0 {name=l1799 lab=vss}
C {devices/lab_pin.sym} 1420 11840 0 0 {name=l1800 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 12000 0 0 {name=CC18_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 11970 0 0 {name=l1801 lab=vc}
C {devices/lab_pin.sym} 0 12030 0 0 {name=l1802 lab=nc18_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 12000 0 0 {name=MNC18_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 11970 0 0 {name=l1803 lab=nc18_12}
C {devices/lab_pin.sym} 180 12000 0 0 {name=l1804 lab=tc18}
C {devices/lab_pin.sym} 220 12030 0 0 {name=l1805 lab=vss}
C {devices/lab_pin.sym} 220 12000 0 0 {name=l1806 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 12000 0 0 {name=CC18_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 11970 0 0 {name=l1807 lab=vc}
C {devices/lab_pin.sym} 400 12030 0 0 {name=l1808 lab=nc18_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 12000 0 0 {name=MNC18_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 11970 0 0 {name=l1809 lab=nc18_13}
C {devices/lab_pin.sym} 580 12000 0 0 {name=l1810 lab=tc18}
C {devices/lab_pin.sym} 620 12030 0 0 {name=l1811 lab=vss}
C {devices/lab_pin.sym} 620 12000 0 0 {name=l1812 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 12000 0 0 {name=CC18_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 11970 0 0 {name=l1813 lab=vc}
C {devices/lab_pin.sym} 800 12030 0 0 {name=l1814 lab=nc18_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 12000 0 0 {name=MNC18_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 11970 0 0 {name=l1815 lab=nc18_14}
C {devices/lab_pin.sym} 980 12000 0 0 {name=l1816 lab=tc18}
C {devices/lab_pin.sym} 1020 12030 0 0 {name=l1817 lab=vss}
C {devices/lab_pin.sym} 1020 12000 0 0 {name=l1818 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 12000 0 0 {name=CC18_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 11970 0 0 {name=l1819 lab=vc}
C {devices/lab_pin.sym} 1200 12030 0 0 {name=l1820 lab=nc18_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 12000 0 0 {name=MNC18_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 11970 0 0 {name=l1821 lab=nc18_15}
C {devices/lab_pin.sym} 1380 12000 0 0 {name=l1822 lab=tc18}
C {devices/lab_pin.sym} 1420 12030 0 0 {name=l1823 lab=vss}
C {devices/lab_pin.sym} 1420 12000 0 0 {name=l1824 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 12160 0 0 {name=CC19_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 12130 0 0 {name=l1825 lab=vc}
C {devices/lab_pin.sym} 0 12190 0 0 {name=l1826 lab=nc19_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 12160 0 0 {name=MNC19_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 12130 0 0 {name=l1827 lab=nc19_0}
C {devices/lab_pin.sym} 180 12160 0 0 {name=l1828 lab=tc19}
C {devices/lab_pin.sym} 220 12190 0 0 {name=l1829 lab=vss}
C {devices/lab_pin.sym} 220 12160 0 0 {name=l1830 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 12160 0 0 {name=CC19_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 12130 0 0 {name=l1831 lab=vc}
C {devices/lab_pin.sym} 400 12190 0 0 {name=l1832 lab=nc19_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 12160 0 0 {name=MNC19_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 12130 0 0 {name=l1833 lab=nc19_1}
C {devices/lab_pin.sym} 580 12160 0 0 {name=l1834 lab=tc19}
C {devices/lab_pin.sym} 620 12190 0 0 {name=l1835 lab=vss}
C {devices/lab_pin.sym} 620 12160 0 0 {name=l1836 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 12160 0 0 {name=CC19_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 12130 0 0 {name=l1837 lab=vc}
C {devices/lab_pin.sym} 800 12190 0 0 {name=l1838 lab=nc19_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 12160 0 0 {name=MNC19_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 12130 0 0 {name=l1839 lab=nc19_2}
C {devices/lab_pin.sym} 980 12160 0 0 {name=l1840 lab=tc19}
C {devices/lab_pin.sym} 1020 12190 0 0 {name=l1841 lab=vss}
C {devices/lab_pin.sym} 1020 12160 0 0 {name=l1842 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 12160 0 0 {name=CC19_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 12130 0 0 {name=l1843 lab=vc}
C {devices/lab_pin.sym} 1200 12190 0 0 {name=l1844 lab=nc19_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 12160 0 0 {name=MNC19_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 12130 0 0 {name=l1845 lab=nc19_3}
C {devices/lab_pin.sym} 1380 12160 0 0 {name=l1846 lab=tc19}
C {devices/lab_pin.sym} 1420 12190 0 0 {name=l1847 lab=vss}
C {devices/lab_pin.sym} 1420 12160 0 0 {name=l1848 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 12320 0 0 {name=CC19_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 12290 0 0 {name=l1849 lab=vc}
C {devices/lab_pin.sym} 0 12350 0 0 {name=l1850 lab=nc19_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 12320 0 0 {name=MNC19_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 12290 0 0 {name=l1851 lab=nc19_4}
C {devices/lab_pin.sym} 180 12320 0 0 {name=l1852 lab=tc19}
C {devices/lab_pin.sym} 220 12350 0 0 {name=l1853 lab=vss}
C {devices/lab_pin.sym} 220 12320 0 0 {name=l1854 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 12320 0 0 {name=CC19_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 12290 0 0 {name=l1855 lab=vc}
C {devices/lab_pin.sym} 400 12350 0 0 {name=l1856 lab=nc19_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 12320 0 0 {name=MNC19_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 12290 0 0 {name=l1857 lab=nc19_5}
C {devices/lab_pin.sym} 580 12320 0 0 {name=l1858 lab=tc19}
C {devices/lab_pin.sym} 620 12350 0 0 {name=l1859 lab=vss}
C {devices/lab_pin.sym} 620 12320 0 0 {name=l1860 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 12320 0 0 {name=CC19_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 12290 0 0 {name=l1861 lab=vc}
C {devices/lab_pin.sym} 800 12350 0 0 {name=l1862 lab=nc19_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 12320 0 0 {name=MNC19_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 12290 0 0 {name=l1863 lab=nc19_6}
C {devices/lab_pin.sym} 980 12320 0 0 {name=l1864 lab=tc19}
C {devices/lab_pin.sym} 1020 12350 0 0 {name=l1865 lab=vss}
C {devices/lab_pin.sym} 1020 12320 0 0 {name=l1866 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 12320 0 0 {name=CC19_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 12290 0 0 {name=l1867 lab=vc}
C {devices/lab_pin.sym} 1200 12350 0 0 {name=l1868 lab=nc19_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 12320 0 0 {name=MNC19_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 12290 0 0 {name=l1869 lab=nc19_7}
C {devices/lab_pin.sym} 1380 12320 0 0 {name=l1870 lab=tc19}
C {devices/lab_pin.sym} 1420 12350 0 0 {name=l1871 lab=vss}
C {devices/lab_pin.sym} 1420 12320 0 0 {name=l1872 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 12480 0 0 {name=CC19_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 12450 0 0 {name=l1873 lab=vc}
C {devices/lab_pin.sym} 0 12510 0 0 {name=l1874 lab=nc19_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 12480 0 0 {name=MNC19_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 12450 0 0 {name=l1875 lab=nc19_8}
C {devices/lab_pin.sym} 180 12480 0 0 {name=l1876 lab=tc19}
C {devices/lab_pin.sym} 220 12510 0 0 {name=l1877 lab=vss}
C {devices/lab_pin.sym} 220 12480 0 0 {name=l1878 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 12480 0 0 {name=CC19_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 12450 0 0 {name=l1879 lab=vc}
C {devices/lab_pin.sym} 400 12510 0 0 {name=l1880 lab=nc19_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 12480 0 0 {name=MNC19_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 12450 0 0 {name=l1881 lab=nc19_9}
C {devices/lab_pin.sym} 580 12480 0 0 {name=l1882 lab=tc19}
C {devices/lab_pin.sym} 620 12510 0 0 {name=l1883 lab=vss}
C {devices/lab_pin.sym} 620 12480 0 0 {name=l1884 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 12480 0 0 {name=CC19_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 12450 0 0 {name=l1885 lab=vc}
C {devices/lab_pin.sym} 800 12510 0 0 {name=l1886 lab=nc19_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 12480 0 0 {name=MNC19_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 12450 0 0 {name=l1887 lab=nc19_10}
C {devices/lab_pin.sym} 980 12480 0 0 {name=l1888 lab=tc19}
C {devices/lab_pin.sym} 1020 12510 0 0 {name=l1889 lab=vss}
C {devices/lab_pin.sym} 1020 12480 0 0 {name=l1890 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 12480 0 0 {name=CC19_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 12450 0 0 {name=l1891 lab=vc}
C {devices/lab_pin.sym} 1200 12510 0 0 {name=l1892 lab=nc19_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 12480 0 0 {name=MNC19_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 12450 0 0 {name=l1893 lab=nc19_11}
C {devices/lab_pin.sym} 1380 12480 0 0 {name=l1894 lab=tc19}
C {devices/lab_pin.sym} 1420 12510 0 0 {name=l1895 lab=vss}
C {devices/lab_pin.sym} 1420 12480 0 0 {name=l1896 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 12640 0 0 {name=CC19_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 12610 0 0 {name=l1897 lab=vc}
C {devices/lab_pin.sym} 0 12670 0 0 {name=l1898 lab=nc19_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 12640 0 0 {name=MNC19_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 12610 0 0 {name=l1899 lab=nc19_12}
C {devices/lab_pin.sym} 180 12640 0 0 {name=l1900 lab=tc19}
C {devices/lab_pin.sym} 220 12670 0 0 {name=l1901 lab=vss}
C {devices/lab_pin.sym} 220 12640 0 0 {name=l1902 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 12640 0 0 {name=CC19_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 12610 0 0 {name=l1903 lab=vc}
C {devices/lab_pin.sym} 400 12670 0 0 {name=l1904 lab=nc19_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 12640 0 0 {name=MNC19_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 12610 0 0 {name=l1905 lab=nc19_13}
C {devices/lab_pin.sym} 580 12640 0 0 {name=l1906 lab=tc19}
C {devices/lab_pin.sym} 620 12670 0 0 {name=l1907 lab=vss}
C {devices/lab_pin.sym} 620 12640 0 0 {name=l1908 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 12640 0 0 {name=CC19_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 12610 0 0 {name=l1909 lab=vc}
C {devices/lab_pin.sym} 800 12670 0 0 {name=l1910 lab=nc19_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 12640 0 0 {name=MNC19_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 12610 0 0 {name=l1911 lab=nc19_14}
C {devices/lab_pin.sym} 980 12640 0 0 {name=l1912 lab=tc19}
C {devices/lab_pin.sym} 1020 12670 0 0 {name=l1913 lab=vss}
C {devices/lab_pin.sym} 1020 12640 0 0 {name=l1914 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 12640 0 0 {name=CC19_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 12610 0 0 {name=l1915 lab=vc}
C {devices/lab_pin.sym} 1200 12670 0 0 {name=l1916 lab=nc19_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 12640 0 0 {name=MNC19_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 12610 0 0 {name=l1917 lab=nc19_15}
C {devices/lab_pin.sym} 1380 12640 0 0 {name=l1918 lab=tc19}
C {devices/lab_pin.sym} 1420 12670 0 0 {name=l1919 lab=vss}
C {devices/lab_pin.sym} 1420 12640 0 0 {name=l1920 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 12800 0 0 {name=CC20_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 12770 0 0 {name=l1921 lab=vc}
C {devices/lab_pin.sym} 0 12830 0 0 {name=l1922 lab=nc20_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 12800 0 0 {name=MNC20_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 12770 0 0 {name=l1923 lab=nc20_0}
C {devices/lab_pin.sym} 180 12800 0 0 {name=l1924 lab=tc20}
C {devices/lab_pin.sym} 220 12830 0 0 {name=l1925 lab=vss}
C {devices/lab_pin.sym} 220 12800 0 0 {name=l1926 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 12800 0 0 {name=CC20_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 12770 0 0 {name=l1927 lab=vc}
C {devices/lab_pin.sym} 400 12830 0 0 {name=l1928 lab=nc20_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 12800 0 0 {name=MNC20_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 12770 0 0 {name=l1929 lab=nc20_1}
C {devices/lab_pin.sym} 580 12800 0 0 {name=l1930 lab=tc20}
C {devices/lab_pin.sym} 620 12830 0 0 {name=l1931 lab=vss}
C {devices/lab_pin.sym} 620 12800 0 0 {name=l1932 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 12800 0 0 {name=CC20_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 12770 0 0 {name=l1933 lab=vc}
C {devices/lab_pin.sym} 800 12830 0 0 {name=l1934 lab=nc20_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 12800 0 0 {name=MNC20_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 12770 0 0 {name=l1935 lab=nc20_2}
C {devices/lab_pin.sym} 980 12800 0 0 {name=l1936 lab=tc20}
C {devices/lab_pin.sym} 1020 12830 0 0 {name=l1937 lab=vss}
C {devices/lab_pin.sym} 1020 12800 0 0 {name=l1938 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 12800 0 0 {name=CC20_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 12770 0 0 {name=l1939 lab=vc}
C {devices/lab_pin.sym} 1200 12830 0 0 {name=l1940 lab=nc20_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 12800 0 0 {name=MNC20_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 12770 0 0 {name=l1941 lab=nc20_3}
C {devices/lab_pin.sym} 1380 12800 0 0 {name=l1942 lab=tc20}
C {devices/lab_pin.sym} 1420 12830 0 0 {name=l1943 lab=vss}
C {devices/lab_pin.sym} 1420 12800 0 0 {name=l1944 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 12960 0 0 {name=CC20_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 12930 0 0 {name=l1945 lab=vc}
C {devices/lab_pin.sym} 0 12990 0 0 {name=l1946 lab=nc20_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 12960 0 0 {name=MNC20_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 12930 0 0 {name=l1947 lab=nc20_4}
C {devices/lab_pin.sym} 180 12960 0 0 {name=l1948 lab=tc20}
C {devices/lab_pin.sym} 220 12990 0 0 {name=l1949 lab=vss}
C {devices/lab_pin.sym} 220 12960 0 0 {name=l1950 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 12960 0 0 {name=CC20_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 12930 0 0 {name=l1951 lab=vc}
C {devices/lab_pin.sym} 400 12990 0 0 {name=l1952 lab=nc20_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 12960 0 0 {name=MNC20_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 12930 0 0 {name=l1953 lab=nc20_5}
C {devices/lab_pin.sym} 580 12960 0 0 {name=l1954 lab=tc20}
C {devices/lab_pin.sym} 620 12990 0 0 {name=l1955 lab=vss}
C {devices/lab_pin.sym} 620 12960 0 0 {name=l1956 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 12960 0 0 {name=CC20_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 12930 0 0 {name=l1957 lab=vc}
C {devices/lab_pin.sym} 800 12990 0 0 {name=l1958 lab=nc20_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 12960 0 0 {name=MNC20_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 12930 0 0 {name=l1959 lab=nc20_6}
C {devices/lab_pin.sym} 980 12960 0 0 {name=l1960 lab=tc20}
C {devices/lab_pin.sym} 1020 12990 0 0 {name=l1961 lab=vss}
C {devices/lab_pin.sym} 1020 12960 0 0 {name=l1962 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 12960 0 0 {name=CC20_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 12930 0 0 {name=l1963 lab=vc}
C {devices/lab_pin.sym} 1200 12990 0 0 {name=l1964 lab=nc20_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 12960 0 0 {name=MNC20_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 12930 0 0 {name=l1965 lab=nc20_7}
C {devices/lab_pin.sym} 1380 12960 0 0 {name=l1966 lab=tc20}
C {devices/lab_pin.sym} 1420 12990 0 0 {name=l1967 lab=vss}
C {devices/lab_pin.sym} 1420 12960 0 0 {name=l1968 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 13120 0 0 {name=CC20_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 13090 0 0 {name=l1969 lab=vc}
C {devices/lab_pin.sym} 0 13150 0 0 {name=l1970 lab=nc20_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 13120 0 0 {name=MNC20_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 13090 0 0 {name=l1971 lab=nc20_8}
C {devices/lab_pin.sym} 180 13120 0 0 {name=l1972 lab=tc20}
C {devices/lab_pin.sym} 220 13150 0 0 {name=l1973 lab=vss}
C {devices/lab_pin.sym} 220 13120 0 0 {name=l1974 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 13120 0 0 {name=CC20_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 13090 0 0 {name=l1975 lab=vc}
C {devices/lab_pin.sym} 400 13150 0 0 {name=l1976 lab=nc20_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 13120 0 0 {name=MNC20_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 13090 0 0 {name=l1977 lab=nc20_9}
C {devices/lab_pin.sym} 580 13120 0 0 {name=l1978 lab=tc20}
C {devices/lab_pin.sym} 620 13150 0 0 {name=l1979 lab=vss}
C {devices/lab_pin.sym} 620 13120 0 0 {name=l1980 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 13120 0 0 {name=CC20_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 13090 0 0 {name=l1981 lab=vc}
C {devices/lab_pin.sym} 800 13150 0 0 {name=l1982 lab=nc20_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 13120 0 0 {name=MNC20_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 13090 0 0 {name=l1983 lab=nc20_10}
C {devices/lab_pin.sym} 980 13120 0 0 {name=l1984 lab=tc20}
C {devices/lab_pin.sym} 1020 13150 0 0 {name=l1985 lab=vss}
C {devices/lab_pin.sym} 1020 13120 0 0 {name=l1986 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 13120 0 0 {name=CC20_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 13090 0 0 {name=l1987 lab=vc}
C {devices/lab_pin.sym} 1200 13150 0 0 {name=l1988 lab=nc20_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 13120 0 0 {name=MNC20_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 13090 0 0 {name=l1989 lab=nc20_11}
C {devices/lab_pin.sym} 1380 13120 0 0 {name=l1990 lab=tc20}
C {devices/lab_pin.sym} 1420 13150 0 0 {name=l1991 lab=vss}
C {devices/lab_pin.sym} 1420 13120 0 0 {name=l1992 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 13280 0 0 {name=CC20_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 13250 0 0 {name=l1993 lab=vc}
C {devices/lab_pin.sym} 0 13310 0 0 {name=l1994 lab=nc20_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 13280 0 0 {name=MNC20_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 13250 0 0 {name=l1995 lab=nc20_12}
C {devices/lab_pin.sym} 180 13280 0 0 {name=l1996 lab=tc20}
C {devices/lab_pin.sym} 220 13310 0 0 {name=l1997 lab=vss}
C {devices/lab_pin.sym} 220 13280 0 0 {name=l1998 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 13280 0 0 {name=CC20_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 13250 0 0 {name=l1999 lab=vc}
C {devices/lab_pin.sym} 400 13310 0 0 {name=l2000 lab=nc20_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 13280 0 0 {name=MNC20_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 13250 0 0 {name=l2001 lab=nc20_13}
C {devices/lab_pin.sym} 580 13280 0 0 {name=l2002 lab=tc20}
C {devices/lab_pin.sym} 620 13310 0 0 {name=l2003 lab=vss}
C {devices/lab_pin.sym} 620 13280 0 0 {name=l2004 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 13280 0 0 {name=CC20_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 13250 0 0 {name=l2005 lab=vc}
C {devices/lab_pin.sym} 800 13310 0 0 {name=l2006 lab=nc20_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 13280 0 0 {name=MNC20_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 13250 0 0 {name=l2007 lab=nc20_14}
C {devices/lab_pin.sym} 980 13280 0 0 {name=l2008 lab=tc20}
C {devices/lab_pin.sym} 1020 13310 0 0 {name=l2009 lab=vss}
C {devices/lab_pin.sym} 1020 13280 0 0 {name=l2010 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 13280 0 0 {name=CC20_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 13250 0 0 {name=l2011 lab=vc}
C {devices/lab_pin.sym} 1200 13310 0 0 {name=l2012 lab=nc20_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 13280 0 0 {name=MNC20_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 13250 0 0 {name=l2013 lab=nc20_15}
C {devices/lab_pin.sym} 1380 13280 0 0 {name=l2014 lab=tc20}
C {devices/lab_pin.sym} 1420 13310 0 0 {name=l2015 lab=vss}
C {devices/lab_pin.sym} 1420 13280 0 0 {name=l2016 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 13440 0 0 {name=CC21_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 13410 0 0 {name=l2017 lab=vc}
C {devices/lab_pin.sym} 0 13470 0 0 {name=l2018 lab=nc21_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 13440 0 0 {name=MNC21_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 13410 0 0 {name=l2019 lab=nc21_0}
C {devices/lab_pin.sym} 180 13440 0 0 {name=l2020 lab=tc21}
C {devices/lab_pin.sym} 220 13470 0 0 {name=l2021 lab=vss}
C {devices/lab_pin.sym} 220 13440 0 0 {name=l2022 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 13440 0 0 {name=CC21_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 13410 0 0 {name=l2023 lab=vc}
C {devices/lab_pin.sym} 400 13470 0 0 {name=l2024 lab=nc21_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 13440 0 0 {name=MNC21_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 13410 0 0 {name=l2025 lab=nc21_1}
C {devices/lab_pin.sym} 580 13440 0 0 {name=l2026 lab=tc21}
C {devices/lab_pin.sym} 620 13470 0 0 {name=l2027 lab=vss}
C {devices/lab_pin.sym} 620 13440 0 0 {name=l2028 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 13440 0 0 {name=CC21_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 13410 0 0 {name=l2029 lab=vc}
C {devices/lab_pin.sym} 800 13470 0 0 {name=l2030 lab=nc21_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 13440 0 0 {name=MNC21_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 13410 0 0 {name=l2031 lab=nc21_2}
C {devices/lab_pin.sym} 980 13440 0 0 {name=l2032 lab=tc21}
C {devices/lab_pin.sym} 1020 13470 0 0 {name=l2033 lab=vss}
C {devices/lab_pin.sym} 1020 13440 0 0 {name=l2034 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 13440 0 0 {name=CC21_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 13410 0 0 {name=l2035 lab=vc}
C {devices/lab_pin.sym} 1200 13470 0 0 {name=l2036 lab=nc21_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 13440 0 0 {name=MNC21_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 13410 0 0 {name=l2037 lab=nc21_3}
C {devices/lab_pin.sym} 1380 13440 0 0 {name=l2038 lab=tc21}
C {devices/lab_pin.sym} 1420 13470 0 0 {name=l2039 lab=vss}
C {devices/lab_pin.sym} 1420 13440 0 0 {name=l2040 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 13600 0 0 {name=CC21_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 13570 0 0 {name=l2041 lab=vc}
C {devices/lab_pin.sym} 0 13630 0 0 {name=l2042 lab=nc21_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 13600 0 0 {name=MNC21_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 13570 0 0 {name=l2043 lab=nc21_4}
C {devices/lab_pin.sym} 180 13600 0 0 {name=l2044 lab=tc21}
C {devices/lab_pin.sym} 220 13630 0 0 {name=l2045 lab=vss}
C {devices/lab_pin.sym} 220 13600 0 0 {name=l2046 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 13600 0 0 {name=CC21_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 13570 0 0 {name=l2047 lab=vc}
C {devices/lab_pin.sym} 400 13630 0 0 {name=l2048 lab=nc21_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 13600 0 0 {name=MNC21_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 13570 0 0 {name=l2049 lab=nc21_5}
C {devices/lab_pin.sym} 580 13600 0 0 {name=l2050 lab=tc21}
C {devices/lab_pin.sym} 620 13630 0 0 {name=l2051 lab=vss}
C {devices/lab_pin.sym} 620 13600 0 0 {name=l2052 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 13600 0 0 {name=CC21_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 13570 0 0 {name=l2053 lab=vc}
C {devices/lab_pin.sym} 800 13630 0 0 {name=l2054 lab=nc21_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 13600 0 0 {name=MNC21_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 13570 0 0 {name=l2055 lab=nc21_6}
C {devices/lab_pin.sym} 980 13600 0 0 {name=l2056 lab=tc21}
C {devices/lab_pin.sym} 1020 13630 0 0 {name=l2057 lab=vss}
C {devices/lab_pin.sym} 1020 13600 0 0 {name=l2058 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 13600 0 0 {name=CC21_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 13570 0 0 {name=l2059 lab=vc}
C {devices/lab_pin.sym} 1200 13630 0 0 {name=l2060 lab=nc21_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 13600 0 0 {name=MNC21_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 13570 0 0 {name=l2061 lab=nc21_7}
C {devices/lab_pin.sym} 1380 13600 0 0 {name=l2062 lab=tc21}
C {devices/lab_pin.sym} 1420 13630 0 0 {name=l2063 lab=vss}
C {devices/lab_pin.sym} 1420 13600 0 0 {name=l2064 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 13760 0 0 {name=CC21_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 13730 0 0 {name=l2065 lab=vc}
C {devices/lab_pin.sym} 0 13790 0 0 {name=l2066 lab=nc21_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 13760 0 0 {name=MNC21_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 13730 0 0 {name=l2067 lab=nc21_8}
C {devices/lab_pin.sym} 180 13760 0 0 {name=l2068 lab=tc21}
C {devices/lab_pin.sym} 220 13790 0 0 {name=l2069 lab=vss}
C {devices/lab_pin.sym} 220 13760 0 0 {name=l2070 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 13760 0 0 {name=CC21_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 13730 0 0 {name=l2071 lab=vc}
C {devices/lab_pin.sym} 400 13790 0 0 {name=l2072 lab=nc21_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 13760 0 0 {name=MNC21_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 13730 0 0 {name=l2073 lab=nc21_9}
C {devices/lab_pin.sym} 580 13760 0 0 {name=l2074 lab=tc21}
C {devices/lab_pin.sym} 620 13790 0 0 {name=l2075 lab=vss}
C {devices/lab_pin.sym} 620 13760 0 0 {name=l2076 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 13760 0 0 {name=CC21_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 13730 0 0 {name=l2077 lab=vc}
C {devices/lab_pin.sym} 800 13790 0 0 {name=l2078 lab=nc21_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 13760 0 0 {name=MNC21_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 13730 0 0 {name=l2079 lab=nc21_10}
C {devices/lab_pin.sym} 980 13760 0 0 {name=l2080 lab=tc21}
C {devices/lab_pin.sym} 1020 13790 0 0 {name=l2081 lab=vss}
C {devices/lab_pin.sym} 1020 13760 0 0 {name=l2082 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 13760 0 0 {name=CC21_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 13730 0 0 {name=l2083 lab=vc}
C {devices/lab_pin.sym} 1200 13790 0 0 {name=l2084 lab=nc21_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 13760 0 0 {name=MNC21_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 13730 0 0 {name=l2085 lab=nc21_11}
C {devices/lab_pin.sym} 1380 13760 0 0 {name=l2086 lab=tc21}
C {devices/lab_pin.sym} 1420 13790 0 0 {name=l2087 lab=vss}
C {devices/lab_pin.sym} 1420 13760 0 0 {name=l2088 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 13920 0 0 {name=CC21_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 13890 0 0 {name=l2089 lab=vc}
C {devices/lab_pin.sym} 0 13950 0 0 {name=l2090 lab=nc21_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 13920 0 0 {name=MNC21_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 13890 0 0 {name=l2091 lab=nc21_12}
C {devices/lab_pin.sym} 180 13920 0 0 {name=l2092 lab=tc21}
C {devices/lab_pin.sym} 220 13950 0 0 {name=l2093 lab=vss}
C {devices/lab_pin.sym} 220 13920 0 0 {name=l2094 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 13920 0 0 {name=CC21_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 13890 0 0 {name=l2095 lab=vc}
C {devices/lab_pin.sym} 400 13950 0 0 {name=l2096 lab=nc21_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 13920 0 0 {name=MNC21_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 13890 0 0 {name=l2097 lab=nc21_13}
C {devices/lab_pin.sym} 580 13920 0 0 {name=l2098 lab=tc21}
C {devices/lab_pin.sym} 620 13950 0 0 {name=l2099 lab=vss}
C {devices/lab_pin.sym} 620 13920 0 0 {name=l2100 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 13920 0 0 {name=CC21_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 13890 0 0 {name=l2101 lab=vc}
C {devices/lab_pin.sym} 800 13950 0 0 {name=l2102 lab=nc21_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 13920 0 0 {name=MNC21_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 13890 0 0 {name=l2103 lab=nc21_14}
C {devices/lab_pin.sym} 980 13920 0 0 {name=l2104 lab=tc21}
C {devices/lab_pin.sym} 1020 13950 0 0 {name=l2105 lab=vss}
C {devices/lab_pin.sym} 1020 13920 0 0 {name=l2106 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 13920 0 0 {name=CC21_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 13890 0 0 {name=l2107 lab=vc}
C {devices/lab_pin.sym} 1200 13950 0 0 {name=l2108 lab=nc21_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 13920 0 0 {name=MNC21_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 13890 0 0 {name=l2109 lab=nc21_15}
C {devices/lab_pin.sym} 1380 13920 0 0 {name=l2110 lab=tc21}
C {devices/lab_pin.sym} 1420 13950 0 0 {name=l2111 lab=vss}
C {devices/lab_pin.sym} 1420 13920 0 0 {name=l2112 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 14080 0 0 {name=CC22_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 14050 0 0 {name=l2113 lab=vc}
C {devices/lab_pin.sym} 0 14110 0 0 {name=l2114 lab=nc22_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 14080 0 0 {name=MNC22_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 14050 0 0 {name=l2115 lab=nc22_0}
C {devices/lab_pin.sym} 180 14080 0 0 {name=l2116 lab=tc22}
C {devices/lab_pin.sym} 220 14110 0 0 {name=l2117 lab=vss}
C {devices/lab_pin.sym} 220 14080 0 0 {name=l2118 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 14080 0 0 {name=CC22_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 14050 0 0 {name=l2119 lab=vc}
C {devices/lab_pin.sym} 400 14110 0 0 {name=l2120 lab=nc22_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 14080 0 0 {name=MNC22_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 14050 0 0 {name=l2121 lab=nc22_1}
C {devices/lab_pin.sym} 580 14080 0 0 {name=l2122 lab=tc22}
C {devices/lab_pin.sym} 620 14110 0 0 {name=l2123 lab=vss}
C {devices/lab_pin.sym} 620 14080 0 0 {name=l2124 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 14080 0 0 {name=CC22_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 14050 0 0 {name=l2125 lab=vc}
C {devices/lab_pin.sym} 800 14110 0 0 {name=l2126 lab=nc22_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 14080 0 0 {name=MNC22_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 14050 0 0 {name=l2127 lab=nc22_2}
C {devices/lab_pin.sym} 980 14080 0 0 {name=l2128 lab=tc22}
C {devices/lab_pin.sym} 1020 14110 0 0 {name=l2129 lab=vss}
C {devices/lab_pin.sym} 1020 14080 0 0 {name=l2130 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 14080 0 0 {name=CC22_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 14050 0 0 {name=l2131 lab=vc}
C {devices/lab_pin.sym} 1200 14110 0 0 {name=l2132 lab=nc22_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 14080 0 0 {name=MNC22_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 14050 0 0 {name=l2133 lab=nc22_3}
C {devices/lab_pin.sym} 1380 14080 0 0 {name=l2134 lab=tc22}
C {devices/lab_pin.sym} 1420 14110 0 0 {name=l2135 lab=vss}
C {devices/lab_pin.sym} 1420 14080 0 0 {name=l2136 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 14240 0 0 {name=CC22_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 14210 0 0 {name=l2137 lab=vc}
C {devices/lab_pin.sym} 0 14270 0 0 {name=l2138 lab=nc22_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 14240 0 0 {name=MNC22_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 14210 0 0 {name=l2139 lab=nc22_4}
C {devices/lab_pin.sym} 180 14240 0 0 {name=l2140 lab=tc22}
C {devices/lab_pin.sym} 220 14270 0 0 {name=l2141 lab=vss}
C {devices/lab_pin.sym} 220 14240 0 0 {name=l2142 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 14240 0 0 {name=CC22_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 14210 0 0 {name=l2143 lab=vc}
C {devices/lab_pin.sym} 400 14270 0 0 {name=l2144 lab=nc22_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 14240 0 0 {name=MNC22_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 14210 0 0 {name=l2145 lab=nc22_5}
C {devices/lab_pin.sym} 580 14240 0 0 {name=l2146 lab=tc22}
C {devices/lab_pin.sym} 620 14270 0 0 {name=l2147 lab=vss}
C {devices/lab_pin.sym} 620 14240 0 0 {name=l2148 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 14240 0 0 {name=CC22_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 14210 0 0 {name=l2149 lab=vc}
C {devices/lab_pin.sym} 800 14270 0 0 {name=l2150 lab=nc22_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 14240 0 0 {name=MNC22_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 14210 0 0 {name=l2151 lab=nc22_6}
C {devices/lab_pin.sym} 980 14240 0 0 {name=l2152 lab=tc22}
C {devices/lab_pin.sym} 1020 14270 0 0 {name=l2153 lab=vss}
C {devices/lab_pin.sym} 1020 14240 0 0 {name=l2154 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 14240 0 0 {name=CC22_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 14210 0 0 {name=l2155 lab=vc}
C {devices/lab_pin.sym} 1200 14270 0 0 {name=l2156 lab=nc22_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 14240 0 0 {name=MNC22_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 14210 0 0 {name=l2157 lab=nc22_7}
C {devices/lab_pin.sym} 1380 14240 0 0 {name=l2158 lab=tc22}
C {devices/lab_pin.sym} 1420 14270 0 0 {name=l2159 lab=vss}
C {devices/lab_pin.sym} 1420 14240 0 0 {name=l2160 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 14400 0 0 {name=CC22_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 14370 0 0 {name=l2161 lab=vc}
C {devices/lab_pin.sym} 0 14430 0 0 {name=l2162 lab=nc22_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 14400 0 0 {name=MNC22_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 14370 0 0 {name=l2163 lab=nc22_8}
C {devices/lab_pin.sym} 180 14400 0 0 {name=l2164 lab=tc22}
C {devices/lab_pin.sym} 220 14430 0 0 {name=l2165 lab=vss}
C {devices/lab_pin.sym} 220 14400 0 0 {name=l2166 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 14400 0 0 {name=CC22_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 14370 0 0 {name=l2167 lab=vc}
C {devices/lab_pin.sym} 400 14430 0 0 {name=l2168 lab=nc22_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 14400 0 0 {name=MNC22_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 14370 0 0 {name=l2169 lab=nc22_9}
C {devices/lab_pin.sym} 580 14400 0 0 {name=l2170 lab=tc22}
C {devices/lab_pin.sym} 620 14430 0 0 {name=l2171 lab=vss}
C {devices/lab_pin.sym} 620 14400 0 0 {name=l2172 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 14400 0 0 {name=CC22_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 14370 0 0 {name=l2173 lab=vc}
C {devices/lab_pin.sym} 800 14430 0 0 {name=l2174 lab=nc22_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 14400 0 0 {name=MNC22_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 14370 0 0 {name=l2175 lab=nc22_10}
C {devices/lab_pin.sym} 980 14400 0 0 {name=l2176 lab=tc22}
C {devices/lab_pin.sym} 1020 14430 0 0 {name=l2177 lab=vss}
C {devices/lab_pin.sym} 1020 14400 0 0 {name=l2178 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 14400 0 0 {name=CC22_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 14370 0 0 {name=l2179 lab=vc}
C {devices/lab_pin.sym} 1200 14430 0 0 {name=l2180 lab=nc22_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 14400 0 0 {name=MNC22_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 14370 0 0 {name=l2181 lab=nc22_11}
C {devices/lab_pin.sym} 1380 14400 0 0 {name=l2182 lab=tc22}
C {devices/lab_pin.sym} 1420 14430 0 0 {name=l2183 lab=vss}
C {devices/lab_pin.sym} 1420 14400 0 0 {name=l2184 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 14560 0 0 {name=CC22_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 14530 0 0 {name=l2185 lab=vc}
C {devices/lab_pin.sym} 0 14590 0 0 {name=l2186 lab=nc22_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 14560 0 0 {name=MNC22_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 14530 0 0 {name=l2187 lab=nc22_12}
C {devices/lab_pin.sym} 180 14560 0 0 {name=l2188 lab=tc22}
C {devices/lab_pin.sym} 220 14590 0 0 {name=l2189 lab=vss}
C {devices/lab_pin.sym} 220 14560 0 0 {name=l2190 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 14560 0 0 {name=CC22_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 14530 0 0 {name=l2191 lab=vc}
C {devices/lab_pin.sym} 400 14590 0 0 {name=l2192 lab=nc22_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 14560 0 0 {name=MNC22_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 14530 0 0 {name=l2193 lab=nc22_13}
C {devices/lab_pin.sym} 580 14560 0 0 {name=l2194 lab=tc22}
C {devices/lab_pin.sym} 620 14590 0 0 {name=l2195 lab=vss}
C {devices/lab_pin.sym} 620 14560 0 0 {name=l2196 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 14560 0 0 {name=CC22_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 14530 0 0 {name=l2197 lab=vc}
C {devices/lab_pin.sym} 800 14590 0 0 {name=l2198 lab=nc22_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 14560 0 0 {name=MNC22_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 14530 0 0 {name=l2199 lab=nc22_14}
C {devices/lab_pin.sym} 980 14560 0 0 {name=l2200 lab=tc22}
C {devices/lab_pin.sym} 1020 14590 0 0 {name=l2201 lab=vss}
C {devices/lab_pin.sym} 1020 14560 0 0 {name=l2202 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 14560 0 0 {name=CC22_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 14530 0 0 {name=l2203 lab=vc}
C {devices/lab_pin.sym} 1200 14590 0 0 {name=l2204 lab=nc22_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 14560 0 0 {name=MNC22_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 14530 0 0 {name=l2205 lab=nc22_15}
C {devices/lab_pin.sym} 1380 14560 0 0 {name=l2206 lab=tc22}
C {devices/lab_pin.sym} 1420 14590 0 0 {name=l2207 lab=vss}
C {devices/lab_pin.sym} 1420 14560 0 0 {name=l2208 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 14720 0 0 {name=CC23_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 14690 0 0 {name=l2209 lab=vc}
C {devices/lab_pin.sym} 0 14750 0 0 {name=l2210 lab=nc23_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 14720 0 0 {name=MNC23_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 14690 0 0 {name=l2211 lab=nc23_0}
C {devices/lab_pin.sym} 180 14720 0 0 {name=l2212 lab=tc23}
C {devices/lab_pin.sym} 220 14750 0 0 {name=l2213 lab=vss}
C {devices/lab_pin.sym} 220 14720 0 0 {name=l2214 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 14720 0 0 {name=CC23_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 14690 0 0 {name=l2215 lab=vc}
C {devices/lab_pin.sym} 400 14750 0 0 {name=l2216 lab=nc23_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 14720 0 0 {name=MNC23_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 14690 0 0 {name=l2217 lab=nc23_1}
C {devices/lab_pin.sym} 580 14720 0 0 {name=l2218 lab=tc23}
C {devices/lab_pin.sym} 620 14750 0 0 {name=l2219 lab=vss}
C {devices/lab_pin.sym} 620 14720 0 0 {name=l2220 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 14720 0 0 {name=CC23_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 14690 0 0 {name=l2221 lab=vc}
C {devices/lab_pin.sym} 800 14750 0 0 {name=l2222 lab=nc23_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 14720 0 0 {name=MNC23_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 14690 0 0 {name=l2223 lab=nc23_2}
C {devices/lab_pin.sym} 980 14720 0 0 {name=l2224 lab=tc23}
C {devices/lab_pin.sym} 1020 14750 0 0 {name=l2225 lab=vss}
C {devices/lab_pin.sym} 1020 14720 0 0 {name=l2226 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 14720 0 0 {name=CC23_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 14690 0 0 {name=l2227 lab=vc}
C {devices/lab_pin.sym} 1200 14750 0 0 {name=l2228 lab=nc23_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 14720 0 0 {name=MNC23_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 14690 0 0 {name=l2229 lab=nc23_3}
C {devices/lab_pin.sym} 1380 14720 0 0 {name=l2230 lab=tc23}
C {devices/lab_pin.sym} 1420 14750 0 0 {name=l2231 lab=vss}
C {devices/lab_pin.sym} 1420 14720 0 0 {name=l2232 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 14880 0 0 {name=CC23_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 14850 0 0 {name=l2233 lab=vc}
C {devices/lab_pin.sym} 0 14910 0 0 {name=l2234 lab=nc23_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 14880 0 0 {name=MNC23_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 14850 0 0 {name=l2235 lab=nc23_4}
C {devices/lab_pin.sym} 180 14880 0 0 {name=l2236 lab=tc23}
C {devices/lab_pin.sym} 220 14910 0 0 {name=l2237 lab=vss}
C {devices/lab_pin.sym} 220 14880 0 0 {name=l2238 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 14880 0 0 {name=CC23_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 14850 0 0 {name=l2239 lab=vc}
C {devices/lab_pin.sym} 400 14910 0 0 {name=l2240 lab=nc23_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 14880 0 0 {name=MNC23_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 14850 0 0 {name=l2241 lab=nc23_5}
C {devices/lab_pin.sym} 580 14880 0 0 {name=l2242 lab=tc23}
C {devices/lab_pin.sym} 620 14910 0 0 {name=l2243 lab=vss}
C {devices/lab_pin.sym} 620 14880 0 0 {name=l2244 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 14880 0 0 {name=CC23_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 14850 0 0 {name=l2245 lab=vc}
C {devices/lab_pin.sym} 800 14910 0 0 {name=l2246 lab=nc23_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 14880 0 0 {name=MNC23_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 14850 0 0 {name=l2247 lab=nc23_6}
C {devices/lab_pin.sym} 980 14880 0 0 {name=l2248 lab=tc23}
C {devices/lab_pin.sym} 1020 14910 0 0 {name=l2249 lab=vss}
C {devices/lab_pin.sym} 1020 14880 0 0 {name=l2250 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 14880 0 0 {name=CC23_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 14850 0 0 {name=l2251 lab=vc}
C {devices/lab_pin.sym} 1200 14910 0 0 {name=l2252 lab=nc23_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 14880 0 0 {name=MNC23_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 14850 0 0 {name=l2253 lab=nc23_7}
C {devices/lab_pin.sym} 1380 14880 0 0 {name=l2254 lab=tc23}
C {devices/lab_pin.sym} 1420 14910 0 0 {name=l2255 lab=vss}
C {devices/lab_pin.sym} 1420 14880 0 0 {name=l2256 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 15040 0 0 {name=CC23_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 15010 0 0 {name=l2257 lab=vc}
C {devices/lab_pin.sym} 0 15070 0 0 {name=l2258 lab=nc23_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 15040 0 0 {name=MNC23_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 15010 0 0 {name=l2259 lab=nc23_8}
C {devices/lab_pin.sym} 180 15040 0 0 {name=l2260 lab=tc23}
C {devices/lab_pin.sym} 220 15070 0 0 {name=l2261 lab=vss}
C {devices/lab_pin.sym} 220 15040 0 0 {name=l2262 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 15040 0 0 {name=CC23_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 15010 0 0 {name=l2263 lab=vc}
C {devices/lab_pin.sym} 400 15070 0 0 {name=l2264 lab=nc23_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 15040 0 0 {name=MNC23_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 15010 0 0 {name=l2265 lab=nc23_9}
C {devices/lab_pin.sym} 580 15040 0 0 {name=l2266 lab=tc23}
C {devices/lab_pin.sym} 620 15070 0 0 {name=l2267 lab=vss}
C {devices/lab_pin.sym} 620 15040 0 0 {name=l2268 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 15040 0 0 {name=CC23_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 15010 0 0 {name=l2269 lab=vc}
C {devices/lab_pin.sym} 800 15070 0 0 {name=l2270 lab=nc23_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 15040 0 0 {name=MNC23_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 15010 0 0 {name=l2271 lab=nc23_10}
C {devices/lab_pin.sym} 980 15040 0 0 {name=l2272 lab=tc23}
C {devices/lab_pin.sym} 1020 15070 0 0 {name=l2273 lab=vss}
C {devices/lab_pin.sym} 1020 15040 0 0 {name=l2274 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 15040 0 0 {name=CC23_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 15010 0 0 {name=l2275 lab=vc}
C {devices/lab_pin.sym} 1200 15070 0 0 {name=l2276 lab=nc23_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 15040 0 0 {name=MNC23_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 15010 0 0 {name=l2277 lab=nc23_11}
C {devices/lab_pin.sym} 1380 15040 0 0 {name=l2278 lab=tc23}
C {devices/lab_pin.sym} 1420 15070 0 0 {name=l2279 lab=vss}
C {devices/lab_pin.sym} 1420 15040 0 0 {name=l2280 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 15200 0 0 {name=CC23_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 15170 0 0 {name=l2281 lab=vc}
C {devices/lab_pin.sym} 0 15230 0 0 {name=l2282 lab=nc23_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 15200 0 0 {name=MNC23_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 15170 0 0 {name=l2283 lab=nc23_12}
C {devices/lab_pin.sym} 180 15200 0 0 {name=l2284 lab=tc23}
C {devices/lab_pin.sym} 220 15230 0 0 {name=l2285 lab=vss}
C {devices/lab_pin.sym} 220 15200 0 0 {name=l2286 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 15200 0 0 {name=CC23_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 15170 0 0 {name=l2287 lab=vc}
C {devices/lab_pin.sym} 400 15230 0 0 {name=l2288 lab=nc23_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 15200 0 0 {name=MNC23_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 15170 0 0 {name=l2289 lab=nc23_13}
C {devices/lab_pin.sym} 580 15200 0 0 {name=l2290 lab=tc23}
C {devices/lab_pin.sym} 620 15230 0 0 {name=l2291 lab=vss}
C {devices/lab_pin.sym} 620 15200 0 0 {name=l2292 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 15200 0 0 {name=CC23_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 15170 0 0 {name=l2293 lab=vc}
C {devices/lab_pin.sym} 800 15230 0 0 {name=l2294 lab=nc23_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 15200 0 0 {name=MNC23_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 15170 0 0 {name=l2295 lab=nc23_14}
C {devices/lab_pin.sym} 980 15200 0 0 {name=l2296 lab=tc23}
C {devices/lab_pin.sym} 1020 15230 0 0 {name=l2297 lab=vss}
C {devices/lab_pin.sym} 1020 15200 0 0 {name=l2298 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 15200 0 0 {name=CC23_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 15170 0 0 {name=l2299 lab=vc}
C {devices/lab_pin.sym} 1200 15230 0 0 {name=l2300 lab=nc23_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 15200 0 0 {name=MNC23_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 15170 0 0 {name=l2301 lab=nc23_15}
C {devices/lab_pin.sym} 1380 15200 0 0 {name=l2302 lab=tc23}
C {devices/lab_pin.sym} 1420 15230 0 0 {name=l2303 lab=vss}
C {devices/lab_pin.sym} 1420 15200 0 0 {name=l2304 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 15360 0 0 {name=CC24_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 15330 0 0 {name=l2305 lab=vc}
C {devices/lab_pin.sym} 0 15390 0 0 {name=l2306 lab=nc24_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 15360 0 0 {name=MNC24_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 15330 0 0 {name=l2307 lab=nc24_0}
C {devices/lab_pin.sym} 180 15360 0 0 {name=l2308 lab=tc24}
C {devices/lab_pin.sym} 220 15390 0 0 {name=l2309 lab=vss}
C {devices/lab_pin.sym} 220 15360 0 0 {name=l2310 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 15360 0 0 {name=CC24_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 15330 0 0 {name=l2311 lab=vc}
C {devices/lab_pin.sym} 400 15390 0 0 {name=l2312 lab=nc24_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 15360 0 0 {name=MNC24_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 15330 0 0 {name=l2313 lab=nc24_1}
C {devices/lab_pin.sym} 580 15360 0 0 {name=l2314 lab=tc24}
C {devices/lab_pin.sym} 620 15390 0 0 {name=l2315 lab=vss}
C {devices/lab_pin.sym} 620 15360 0 0 {name=l2316 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 15360 0 0 {name=CC24_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 15330 0 0 {name=l2317 lab=vc}
C {devices/lab_pin.sym} 800 15390 0 0 {name=l2318 lab=nc24_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 15360 0 0 {name=MNC24_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 15330 0 0 {name=l2319 lab=nc24_2}
C {devices/lab_pin.sym} 980 15360 0 0 {name=l2320 lab=tc24}
C {devices/lab_pin.sym} 1020 15390 0 0 {name=l2321 lab=vss}
C {devices/lab_pin.sym} 1020 15360 0 0 {name=l2322 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 15360 0 0 {name=CC24_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 15330 0 0 {name=l2323 lab=vc}
C {devices/lab_pin.sym} 1200 15390 0 0 {name=l2324 lab=nc24_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 15360 0 0 {name=MNC24_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 15330 0 0 {name=l2325 lab=nc24_3}
C {devices/lab_pin.sym} 1380 15360 0 0 {name=l2326 lab=tc24}
C {devices/lab_pin.sym} 1420 15390 0 0 {name=l2327 lab=vss}
C {devices/lab_pin.sym} 1420 15360 0 0 {name=l2328 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 15520 0 0 {name=CC24_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 15490 0 0 {name=l2329 lab=vc}
C {devices/lab_pin.sym} 0 15550 0 0 {name=l2330 lab=nc24_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 15520 0 0 {name=MNC24_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 15490 0 0 {name=l2331 lab=nc24_4}
C {devices/lab_pin.sym} 180 15520 0 0 {name=l2332 lab=tc24}
C {devices/lab_pin.sym} 220 15550 0 0 {name=l2333 lab=vss}
C {devices/lab_pin.sym} 220 15520 0 0 {name=l2334 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 15520 0 0 {name=CC24_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 15490 0 0 {name=l2335 lab=vc}
C {devices/lab_pin.sym} 400 15550 0 0 {name=l2336 lab=nc24_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 15520 0 0 {name=MNC24_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 15490 0 0 {name=l2337 lab=nc24_5}
C {devices/lab_pin.sym} 580 15520 0 0 {name=l2338 lab=tc24}
C {devices/lab_pin.sym} 620 15550 0 0 {name=l2339 lab=vss}
C {devices/lab_pin.sym} 620 15520 0 0 {name=l2340 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 15520 0 0 {name=CC24_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 15490 0 0 {name=l2341 lab=vc}
C {devices/lab_pin.sym} 800 15550 0 0 {name=l2342 lab=nc24_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 15520 0 0 {name=MNC24_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 15490 0 0 {name=l2343 lab=nc24_6}
C {devices/lab_pin.sym} 980 15520 0 0 {name=l2344 lab=tc24}
C {devices/lab_pin.sym} 1020 15550 0 0 {name=l2345 lab=vss}
C {devices/lab_pin.sym} 1020 15520 0 0 {name=l2346 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 15520 0 0 {name=CC24_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 15490 0 0 {name=l2347 lab=vc}
C {devices/lab_pin.sym} 1200 15550 0 0 {name=l2348 lab=nc24_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 15520 0 0 {name=MNC24_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 15490 0 0 {name=l2349 lab=nc24_7}
C {devices/lab_pin.sym} 1380 15520 0 0 {name=l2350 lab=tc24}
C {devices/lab_pin.sym} 1420 15550 0 0 {name=l2351 lab=vss}
C {devices/lab_pin.sym} 1420 15520 0 0 {name=l2352 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 15680 0 0 {name=CC24_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 15650 0 0 {name=l2353 lab=vc}
C {devices/lab_pin.sym} 0 15710 0 0 {name=l2354 lab=nc24_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 15680 0 0 {name=MNC24_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 15650 0 0 {name=l2355 lab=nc24_8}
C {devices/lab_pin.sym} 180 15680 0 0 {name=l2356 lab=tc24}
C {devices/lab_pin.sym} 220 15710 0 0 {name=l2357 lab=vss}
C {devices/lab_pin.sym} 220 15680 0 0 {name=l2358 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 15680 0 0 {name=CC24_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 15650 0 0 {name=l2359 lab=vc}
C {devices/lab_pin.sym} 400 15710 0 0 {name=l2360 lab=nc24_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 15680 0 0 {name=MNC24_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 15650 0 0 {name=l2361 lab=nc24_9}
C {devices/lab_pin.sym} 580 15680 0 0 {name=l2362 lab=tc24}
C {devices/lab_pin.sym} 620 15710 0 0 {name=l2363 lab=vss}
C {devices/lab_pin.sym} 620 15680 0 0 {name=l2364 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 15680 0 0 {name=CC24_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 15650 0 0 {name=l2365 lab=vc}
C {devices/lab_pin.sym} 800 15710 0 0 {name=l2366 lab=nc24_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 15680 0 0 {name=MNC24_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 15650 0 0 {name=l2367 lab=nc24_10}
C {devices/lab_pin.sym} 980 15680 0 0 {name=l2368 lab=tc24}
C {devices/lab_pin.sym} 1020 15710 0 0 {name=l2369 lab=vss}
C {devices/lab_pin.sym} 1020 15680 0 0 {name=l2370 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 15680 0 0 {name=CC24_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 15650 0 0 {name=l2371 lab=vc}
C {devices/lab_pin.sym} 1200 15710 0 0 {name=l2372 lab=nc24_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 15680 0 0 {name=MNC24_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 15650 0 0 {name=l2373 lab=nc24_11}
C {devices/lab_pin.sym} 1380 15680 0 0 {name=l2374 lab=tc24}
C {devices/lab_pin.sym} 1420 15710 0 0 {name=l2375 lab=vss}
C {devices/lab_pin.sym} 1420 15680 0 0 {name=l2376 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 15840 0 0 {name=CC24_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 15810 0 0 {name=l2377 lab=vc}
C {devices/lab_pin.sym} 0 15870 0 0 {name=l2378 lab=nc24_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 15840 0 0 {name=MNC24_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 15810 0 0 {name=l2379 lab=nc24_12}
C {devices/lab_pin.sym} 180 15840 0 0 {name=l2380 lab=tc24}
C {devices/lab_pin.sym} 220 15870 0 0 {name=l2381 lab=vss}
C {devices/lab_pin.sym} 220 15840 0 0 {name=l2382 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 15840 0 0 {name=CC24_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 15810 0 0 {name=l2383 lab=vc}
C {devices/lab_pin.sym} 400 15870 0 0 {name=l2384 lab=nc24_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 15840 0 0 {name=MNC24_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 15810 0 0 {name=l2385 lab=nc24_13}
C {devices/lab_pin.sym} 580 15840 0 0 {name=l2386 lab=tc24}
C {devices/lab_pin.sym} 620 15870 0 0 {name=l2387 lab=vss}
C {devices/lab_pin.sym} 620 15840 0 0 {name=l2388 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 15840 0 0 {name=CC24_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 15810 0 0 {name=l2389 lab=vc}
C {devices/lab_pin.sym} 800 15870 0 0 {name=l2390 lab=nc24_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 15840 0 0 {name=MNC24_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 15810 0 0 {name=l2391 lab=nc24_14}
C {devices/lab_pin.sym} 980 15840 0 0 {name=l2392 lab=tc24}
C {devices/lab_pin.sym} 1020 15870 0 0 {name=l2393 lab=vss}
C {devices/lab_pin.sym} 1020 15840 0 0 {name=l2394 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 15840 0 0 {name=CC24_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 15810 0 0 {name=l2395 lab=vc}
C {devices/lab_pin.sym} 1200 15870 0 0 {name=l2396 lab=nc24_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 15840 0 0 {name=MNC24_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 15810 0 0 {name=l2397 lab=nc24_15}
C {devices/lab_pin.sym} 1380 15840 0 0 {name=l2398 lab=tc24}
C {devices/lab_pin.sym} 1420 15870 0 0 {name=l2399 lab=vss}
C {devices/lab_pin.sym} 1420 15840 0 0 {name=l2400 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 16000 0 0 {name=CC25_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 15970 0 0 {name=l2401 lab=vc}
C {devices/lab_pin.sym} 0 16030 0 0 {name=l2402 lab=nc25_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 16000 0 0 {name=MNC25_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 15970 0 0 {name=l2403 lab=nc25_0}
C {devices/lab_pin.sym} 180 16000 0 0 {name=l2404 lab=tc25}
C {devices/lab_pin.sym} 220 16030 0 0 {name=l2405 lab=vss}
C {devices/lab_pin.sym} 220 16000 0 0 {name=l2406 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 16000 0 0 {name=CC25_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 15970 0 0 {name=l2407 lab=vc}
C {devices/lab_pin.sym} 400 16030 0 0 {name=l2408 lab=nc25_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 16000 0 0 {name=MNC25_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 15970 0 0 {name=l2409 lab=nc25_1}
C {devices/lab_pin.sym} 580 16000 0 0 {name=l2410 lab=tc25}
C {devices/lab_pin.sym} 620 16030 0 0 {name=l2411 lab=vss}
C {devices/lab_pin.sym} 620 16000 0 0 {name=l2412 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 16000 0 0 {name=CC25_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 15970 0 0 {name=l2413 lab=vc}
C {devices/lab_pin.sym} 800 16030 0 0 {name=l2414 lab=nc25_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 16000 0 0 {name=MNC25_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 15970 0 0 {name=l2415 lab=nc25_2}
C {devices/lab_pin.sym} 980 16000 0 0 {name=l2416 lab=tc25}
C {devices/lab_pin.sym} 1020 16030 0 0 {name=l2417 lab=vss}
C {devices/lab_pin.sym} 1020 16000 0 0 {name=l2418 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 16000 0 0 {name=CC25_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 15970 0 0 {name=l2419 lab=vc}
C {devices/lab_pin.sym} 1200 16030 0 0 {name=l2420 lab=nc25_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 16000 0 0 {name=MNC25_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 15970 0 0 {name=l2421 lab=nc25_3}
C {devices/lab_pin.sym} 1380 16000 0 0 {name=l2422 lab=tc25}
C {devices/lab_pin.sym} 1420 16030 0 0 {name=l2423 lab=vss}
C {devices/lab_pin.sym} 1420 16000 0 0 {name=l2424 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 16160 0 0 {name=CC25_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 16130 0 0 {name=l2425 lab=vc}
C {devices/lab_pin.sym} 0 16190 0 0 {name=l2426 lab=nc25_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 16160 0 0 {name=MNC25_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 16130 0 0 {name=l2427 lab=nc25_4}
C {devices/lab_pin.sym} 180 16160 0 0 {name=l2428 lab=tc25}
C {devices/lab_pin.sym} 220 16190 0 0 {name=l2429 lab=vss}
C {devices/lab_pin.sym} 220 16160 0 0 {name=l2430 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 16160 0 0 {name=CC25_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 16130 0 0 {name=l2431 lab=vc}
C {devices/lab_pin.sym} 400 16190 0 0 {name=l2432 lab=nc25_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 16160 0 0 {name=MNC25_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 16130 0 0 {name=l2433 lab=nc25_5}
C {devices/lab_pin.sym} 580 16160 0 0 {name=l2434 lab=tc25}
C {devices/lab_pin.sym} 620 16190 0 0 {name=l2435 lab=vss}
C {devices/lab_pin.sym} 620 16160 0 0 {name=l2436 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 16160 0 0 {name=CC25_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 16130 0 0 {name=l2437 lab=vc}
C {devices/lab_pin.sym} 800 16190 0 0 {name=l2438 lab=nc25_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 16160 0 0 {name=MNC25_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 16130 0 0 {name=l2439 lab=nc25_6}
C {devices/lab_pin.sym} 980 16160 0 0 {name=l2440 lab=tc25}
C {devices/lab_pin.sym} 1020 16190 0 0 {name=l2441 lab=vss}
C {devices/lab_pin.sym} 1020 16160 0 0 {name=l2442 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 16160 0 0 {name=CC25_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 16130 0 0 {name=l2443 lab=vc}
C {devices/lab_pin.sym} 1200 16190 0 0 {name=l2444 lab=nc25_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 16160 0 0 {name=MNC25_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 16130 0 0 {name=l2445 lab=nc25_7}
C {devices/lab_pin.sym} 1380 16160 0 0 {name=l2446 lab=tc25}
C {devices/lab_pin.sym} 1420 16190 0 0 {name=l2447 lab=vss}
C {devices/lab_pin.sym} 1420 16160 0 0 {name=l2448 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 16320 0 0 {name=CC25_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 16290 0 0 {name=l2449 lab=vc}
C {devices/lab_pin.sym} 0 16350 0 0 {name=l2450 lab=nc25_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 16320 0 0 {name=MNC25_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 16290 0 0 {name=l2451 lab=nc25_8}
C {devices/lab_pin.sym} 180 16320 0 0 {name=l2452 lab=tc25}
C {devices/lab_pin.sym} 220 16350 0 0 {name=l2453 lab=vss}
C {devices/lab_pin.sym} 220 16320 0 0 {name=l2454 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 16320 0 0 {name=CC25_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 16290 0 0 {name=l2455 lab=vc}
C {devices/lab_pin.sym} 400 16350 0 0 {name=l2456 lab=nc25_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 16320 0 0 {name=MNC25_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 16290 0 0 {name=l2457 lab=nc25_9}
C {devices/lab_pin.sym} 580 16320 0 0 {name=l2458 lab=tc25}
C {devices/lab_pin.sym} 620 16350 0 0 {name=l2459 lab=vss}
C {devices/lab_pin.sym} 620 16320 0 0 {name=l2460 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 16320 0 0 {name=CC25_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 16290 0 0 {name=l2461 lab=vc}
C {devices/lab_pin.sym} 800 16350 0 0 {name=l2462 lab=nc25_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 16320 0 0 {name=MNC25_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 16290 0 0 {name=l2463 lab=nc25_10}
C {devices/lab_pin.sym} 980 16320 0 0 {name=l2464 lab=tc25}
C {devices/lab_pin.sym} 1020 16350 0 0 {name=l2465 lab=vss}
C {devices/lab_pin.sym} 1020 16320 0 0 {name=l2466 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 16320 0 0 {name=CC25_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 16290 0 0 {name=l2467 lab=vc}
C {devices/lab_pin.sym} 1200 16350 0 0 {name=l2468 lab=nc25_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 16320 0 0 {name=MNC25_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 16290 0 0 {name=l2469 lab=nc25_11}
C {devices/lab_pin.sym} 1380 16320 0 0 {name=l2470 lab=tc25}
C {devices/lab_pin.sym} 1420 16350 0 0 {name=l2471 lab=vss}
C {devices/lab_pin.sym} 1420 16320 0 0 {name=l2472 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 16480 0 0 {name=CC25_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 16450 0 0 {name=l2473 lab=vc}
C {devices/lab_pin.sym} 0 16510 0 0 {name=l2474 lab=nc25_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 16480 0 0 {name=MNC25_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 16450 0 0 {name=l2475 lab=nc25_12}
C {devices/lab_pin.sym} 180 16480 0 0 {name=l2476 lab=tc25}
C {devices/lab_pin.sym} 220 16510 0 0 {name=l2477 lab=vss}
C {devices/lab_pin.sym} 220 16480 0 0 {name=l2478 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 16480 0 0 {name=CC25_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 16450 0 0 {name=l2479 lab=vc}
C {devices/lab_pin.sym} 400 16510 0 0 {name=l2480 lab=nc25_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 16480 0 0 {name=MNC25_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 16450 0 0 {name=l2481 lab=nc25_13}
C {devices/lab_pin.sym} 580 16480 0 0 {name=l2482 lab=tc25}
C {devices/lab_pin.sym} 620 16510 0 0 {name=l2483 lab=vss}
C {devices/lab_pin.sym} 620 16480 0 0 {name=l2484 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 16480 0 0 {name=CC25_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 16450 0 0 {name=l2485 lab=vc}
C {devices/lab_pin.sym} 800 16510 0 0 {name=l2486 lab=nc25_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 16480 0 0 {name=MNC25_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 16450 0 0 {name=l2487 lab=nc25_14}
C {devices/lab_pin.sym} 980 16480 0 0 {name=l2488 lab=tc25}
C {devices/lab_pin.sym} 1020 16510 0 0 {name=l2489 lab=vss}
C {devices/lab_pin.sym} 1020 16480 0 0 {name=l2490 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 16480 0 0 {name=CC25_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 16450 0 0 {name=l2491 lab=vc}
C {devices/lab_pin.sym} 1200 16510 0 0 {name=l2492 lab=nc25_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 16480 0 0 {name=MNC25_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 16450 0 0 {name=l2493 lab=nc25_15}
C {devices/lab_pin.sym} 1380 16480 0 0 {name=l2494 lab=tc25}
C {devices/lab_pin.sym} 1420 16510 0 0 {name=l2495 lab=vss}
C {devices/lab_pin.sym} 1420 16480 0 0 {name=l2496 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 16640 0 0 {name=CC26_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 16610 0 0 {name=l2497 lab=vc}
C {devices/lab_pin.sym} 0 16670 0 0 {name=l2498 lab=nc26_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 16640 0 0 {name=MNC26_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 16610 0 0 {name=l2499 lab=nc26_0}
C {devices/lab_pin.sym} 180 16640 0 0 {name=l2500 lab=tc26}
C {devices/lab_pin.sym} 220 16670 0 0 {name=l2501 lab=vss}
C {devices/lab_pin.sym} 220 16640 0 0 {name=l2502 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 16640 0 0 {name=CC26_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 16610 0 0 {name=l2503 lab=vc}
C {devices/lab_pin.sym} 400 16670 0 0 {name=l2504 lab=nc26_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 16640 0 0 {name=MNC26_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 16610 0 0 {name=l2505 lab=nc26_1}
C {devices/lab_pin.sym} 580 16640 0 0 {name=l2506 lab=tc26}
C {devices/lab_pin.sym} 620 16670 0 0 {name=l2507 lab=vss}
C {devices/lab_pin.sym} 620 16640 0 0 {name=l2508 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 16640 0 0 {name=CC26_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 16610 0 0 {name=l2509 lab=vc}
C {devices/lab_pin.sym} 800 16670 0 0 {name=l2510 lab=nc26_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 16640 0 0 {name=MNC26_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 16610 0 0 {name=l2511 lab=nc26_2}
C {devices/lab_pin.sym} 980 16640 0 0 {name=l2512 lab=tc26}
C {devices/lab_pin.sym} 1020 16670 0 0 {name=l2513 lab=vss}
C {devices/lab_pin.sym} 1020 16640 0 0 {name=l2514 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 16640 0 0 {name=CC26_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 16610 0 0 {name=l2515 lab=vc}
C {devices/lab_pin.sym} 1200 16670 0 0 {name=l2516 lab=nc26_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 16640 0 0 {name=MNC26_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 16610 0 0 {name=l2517 lab=nc26_3}
C {devices/lab_pin.sym} 1380 16640 0 0 {name=l2518 lab=tc26}
C {devices/lab_pin.sym} 1420 16670 0 0 {name=l2519 lab=vss}
C {devices/lab_pin.sym} 1420 16640 0 0 {name=l2520 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 16800 0 0 {name=CC26_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 16770 0 0 {name=l2521 lab=vc}
C {devices/lab_pin.sym} 0 16830 0 0 {name=l2522 lab=nc26_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 16800 0 0 {name=MNC26_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 16770 0 0 {name=l2523 lab=nc26_4}
C {devices/lab_pin.sym} 180 16800 0 0 {name=l2524 lab=tc26}
C {devices/lab_pin.sym} 220 16830 0 0 {name=l2525 lab=vss}
C {devices/lab_pin.sym} 220 16800 0 0 {name=l2526 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 16800 0 0 {name=CC26_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 16770 0 0 {name=l2527 lab=vc}
C {devices/lab_pin.sym} 400 16830 0 0 {name=l2528 lab=nc26_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 16800 0 0 {name=MNC26_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 16770 0 0 {name=l2529 lab=nc26_5}
C {devices/lab_pin.sym} 580 16800 0 0 {name=l2530 lab=tc26}
C {devices/lab_pin.sym} 620 16830 0 0 {name=l2531 lab=vss}
C {devices/lab_pin.sym} 620 16800 0 0 {name=l2532 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 16800 0 0 {name=CC26_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 16770 0 0 {name=l2533 lab=vc}
C {devices/lab_pin.sym} 800 16830 0 0 {name=l2534 lab=nc26_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 16800 0 0 {name=MNC26_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 16770 0 0 {name=l2535 lab=nc26_6}
C {devices/lab_pin.sym} 980 16800 0 0 {name=l2536 lab=tc26}
C {devices/lab_pin.sym} 1020 16830 0 0 {name=l2537 lab=vss}
C {devices/lab_pin.sym} 1020 16800 0 0 {name=l2538 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 16800 0 0 {name=CC26_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 16770 0 0 {name=l2539 lab=vc}
C {devices/lab_pin.sym} 1200 16830 0 0 {name=l2540 lab=nc26_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 16800 0 0 {name=MNC26_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 16770 0 0 {name=l2541 lab=nc26_7}
C {devices/lab_pin.sym} 1380 16800 0 0 {name=l2542 lab=tc26}
C {devices/lab_pin.sym} 1420 16830 0 0 {name=l2543 lab=vss}
C {devices/lab_pin.sym} 1420 16800 0 0 {name=l2544 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 16960 0 0 {name=CC26_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 16930 0 0 {name=l2545 lab=vc}
C {devices/lab_pin.sym} 0 16990 0 0 {name=l2546 lab=nc26_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 16960 0 0 {name=MNC26_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 16930 0 0 {name=l2547 lab=nc26_8}
C {devices/lab_pin.sym} 180 16960 0 0 {name=l2548 lab=tc26}
C {devices/lab_pin.sym} 220 16990 0 0 {name=l2549 lab=vss}
C {devices/lab_pin.sym} 220 16960 0 0 {name=l2550 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 16960 0 0 {name=CC26_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 16930 0 0 {name=l2551 lab=vc}
C {devices/lab_pin.sym} 400 16990 0 0 {name=l2552 lab=nc26_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 16960 0 0 {name=MNC26_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 16930 0 0 {name=l2553 lab=nc26_9}
C {devices/lab_pin.sym} 580 16960 0 0 {name=l2554 lab=tc26}
C {devices/lab_pin.sym} 620 16990 0 0 {name=l2555 lab=vss}
C {devices/lab_pin.sym} 620 16960 0 0 {name=l2556 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 16960 0 0 {name=CC26_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 16930 0 0 {name=l2557 lab=vc}
C {devices/lab_pin.sym} 800 16990 0 0 {name=l2558 lab=nc26_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 16960 0 0 {name=MNC26_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 16930 0 0 {name=l2559 lab=nc26_10}
C {devices/lab_pin.sym} 980 16960 0 0 {name=l2560 lab=tc26}
C {devices/lab_pin.sym} 1020 16990 0 0 {name=l2561 lab=vss}
C {devices/lab_pin.sym} 1020 16960 0 0 {name=l2562 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 16960 0 0 {name=CC26_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 16930 0 0 {name=l2563 lab=vc}
C {devices/lab_pin.sym} 1200 16990 0 0 {name=l2564 lab=nc26_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 16960 0 0 {name=MNC26_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 16930 0 0 {name=l2565 lab=nc26_11}
C {devices/lab_pin.sym} 1380 16960 0 0 {name=l2566 lab=tc26}
C {devices/lab_pin.sym} 1420 16990 0 0 {name=l2567 lab=vss}
C {devices/lab_pin.sym} 1420 16960 0 0 {name=l2568 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 17120 0 0 {name=CC26_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 17090 0 0 {name=l2569 lab=vc}
C {devices/lab_pin.sym} 0 17150 0 0 {name=l2570 lab=nc26_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 17120 0 0 {name=MNC26_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 17090 0 0 {name=l2571 lab=nc26_12}
C {devices/lab_pin.sym} 180 17120 0 0 {name=l2572 lab=tc26}
C {devices/lab_pin.sym} 220 17150 0 0 {name=l2573 lab=vss}
C {devices/lab_pin.sym} 220 17120 0 0 {name=l2574 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 17120 0 0 {name=CC26_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 17090 0 0 {name=l2575 lab=vc}
C {devices/lab_pin.sym} 400 17150 0 0 {name=l2576 lab=nc26_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 17120 0 0 {name=MNC26_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 17090 0 0 {name=l2577 lab=nc26_13}
C {devices/lab_pin.sym} 580 17120 0 0 {name=l2578 lab=tc26}
C {devices/lab_pin.sym} 620 17150 0 0 {name=l2579 lab=vss}
C {devices/lab_pin.sym} 620 17120 0 0 {name=l2580 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 17120 0 0 {name=CC26_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 17090 0 0 {name=l2581 lab=vc}
C {devices/lab_pin.sym} 800 17150 0 0 {name=l2582 lab=nc26_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 17120 0 0 {name=MNC26_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 17090 0 0 {name=l2583 lab=nc26_14}
C {devices/lab_pin.sym} 980 17120 0 0 {name=l2584 lab=tc26}
C {devices/lab_pin.sym} 1020 17150 0 0 {name=l2585 lab=vss}
C {devices/lab_pin.sym} 1020 17120 0 0 {name=l2586 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 17120 0 0 {name=CC26_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 17090 0 0 {name=l2587 lab=vc}
C {devices/lab_pin.sym} 1200 17150 0 0 {name=l2588 lab=nc26_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 17120 0 0 {name=MNC26_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 17090 0 0 {name=l2589 lab=nc26_15}
C {devices/lab_pin.sym} 1380 17120 0 0 {name=l2590 lab=tc26}
C {devices/lab_pin.sym} 1420 17150 0 0 {name=l2591 lab=vss}
C {devices/lab_pin.sym} 1420 17120 0 0 {name=l2592 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 17280 0 0 {name=CC27_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 17250 0 0 {name=l2593 lab=vc}
C {devices/lab_pin.sym} 0 17310 0 0 {name=l2594 lab=nc27_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 17280 0 0 {name=MNC27_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 17250 0 0 {name=l2595 lab=nc27_0}
C {devices/lab_pin.sym} 180 17280 0 0 {name=l2596 lab=tc27}
C {devices/lab_pin.sym} 220 17310 0 0 {name=l2597 lab=vss}
C {devices/lab_pin.sym} 220 17280 0 0 {name=l2598 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 17280 0 0 {name=CC27_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 17250 0 0 {name=l2599 lab=vc}
C {devices/lab_pin.sym} 400 17310 0 0 {name=l2600 lab=nc27_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 17280 0 0 {name=MNC27_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 17250 0 0 {name=l2601 lab=nc27_1}
C {devices/lab_pin.sym} 580 17280 0 0 {name=l2602 lab=tc27}
C {devices/lab_pin.sym} 620 17310 0 0 {name=l2603 lab=vss}
C {devices/lab_pin.sym} 620 17280 0 0 {name=l2604 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 17280 0 0 {name=CC27_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 17250 0 0 {name=l2605 lab=vc}
C {devices/lab_pin.sym} 800 17310 0 0 {name=l2606 lab=nc27_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 17280 0 0 {name=MNC27_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 17250 0 0 {name=l2607 lab=nc27_2}
C {devices/lab_pin.sym} 980 17280 0 0 {name=l2608 lab=tc27}
C {devices/lab_pin.sym} 1020 17310 0 0 {name=l2609 lab=vss}
C {devices/lab_pin.sym} 1020 17280 0 0 {name=l2610 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 17280 0 0 {name=CC27_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 17250 0 0 {name=l2611 lab=vc}
C {devices/lab_pin.sym} 1200 17310 0 0 {name=l2612 lab=nc27_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 17280 0 0 {name=MNC27_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 17250 0 0 {name=l2613 lab=nc27_3}
C {devices/lab_pin.sym} 1380 17280 0 0 {name=l2614 lab=tc27}
C {devices/lab_pin.sym} 1420 17310 0 0 {name=l2615 lab=vss}
C {devices/lab_pin.sym} 1420 17280 0 0 {name=l2616 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 17440 0 0 {name=CC27_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 17410 0 0 {name=l2617 lab=vc}
C {devices/lab_pin.sym} 0 17470 0 0 {name=l2618 lab=nc27_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 17440 0 0 {name=MNC27_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 17410 0 0 {name=l2619 lab=nc27_4}
C {devices/lab_pin.sym} 180 17440 0 0 {name=l2620 lab=tc27}
C {devices/lab_pin.sym} 220 17470 0 0 {name=l2621 lab=vss}
C {devices/lab_pin.sym} 220 17440 0 0 {name=l2622 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 17440 0 0 {name=CC27_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 17410 0 0 {name=l2623 lab=vc}
C {devices/lab_pin.sym} 400 17470 0 0 {name=l2624 lab=nc27_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 17440 0 0 {name=MNC27_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 17410 0 0 {name=l2625 lab=nc27_5}
C {devices/lab_pin.sym} 580 17440 0 0 {name=l2626 lab=tc27}
C {devices/lab_pin.sym} 620 17470 0 0 {name=l2627 lab=vss}
C {devices/lab_pin.sym} 620 17440 0 0 {name=l2628 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 17440 0 0 {name=CC27_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 17410 0 0 {name=l2629 lab=vc}
C {devices/lab_pin.sym} 800 17470 0 0 {name=l2630 lab=nc27_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 17440 0 0 {name=MNC27_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 17410 0 0 {name=l2631 lab=nc27_6}
C {devices/lab_pin.sym} 980 17440 0 0 {name=l2632 lab=tc27}
C {devices/lab_pin.sym} 1020 17470 0 0 {name=l2633 lab=vss}
C {devices/lab_pin.sym} 1020 17440 0 0 {name=l2634 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 17440 0 0 {name=CC27_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 17410 0 0 {name=l2635 lab=vc}
C {devices/lab_pin.sym} 1200 17470 0 0 {name=l2636 lab=nc27_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 17440 0 0 {name=MNC27_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 17410 0 0 {name=l2637 lab=nc27_7}
C {devices/lab_pin.sym} 1380 17440 0 0 {name=l2638 lab=tc27}
C {devices/lab_pin.sym} 1420 17470 0 0 {name=l2639 lab=vss}
C {devices/lab_pin.sym} 1420 17440 0 0 {name=l2640 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 17600 0 0 {name=CC27_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 17570 0 0 {name=l2641 lab=vc}
C {devices/lab_pin.sym} 0 17630 0 0 {name=l2642 lab=nc27_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 17600 0 0 {name=MNC27_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 17570 0 0 {name=l2643 lab=nc27_8}
C {devices/lab_pin.sym} 180 17600 0 0 {name=l2644 lab=tc27}
C {devices/lab_pin.sym} 220 17630 0 0 {name=l2645 lab=vss}
C {devices/lab_pin.sym} 220 17600 0 0 {name=l2646 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 17600 0 0 {name=CC27_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 17570 0 0 {name=l2647 lab=vc}
C {devices/lab_pin.sym} 400 17630 0 0 {name=l2648 lab=nc27_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 17600 0 0 {name=MNC27_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 17570 0 0 {name=l2649 lab=nc27_9}
C {devices/lab_pin.sym} 580 17600 0 0 {name=l2650 lab=tc27}
C {devices/lab_pin.sym} 620 17630 0 0 {name=l2651 lab=vss}
C {devices/lab_pin.sym} 620 17600 0 0 {name=l2652 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 17600 0 0 {name=CC27_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 17570 0 0 {name=l2653 lab=vc}
C {devices/lab_pin.sym} 800 17630 0 0 {name=l2654 lab=nc27_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 17600 0 0 {name=MNC27_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 17570 0 0 {name=l2655 lab=nc27_10}
C {devices/lab_pin.sym} 980 17600 0 0 {name=l2656 lab=tc27}
C {devices/lab_pin.sym} 1020 17630 0 0 {name=l2657 lab=vss}
C {devices/lab_pin.sym} 1020 17600 0 0 {name=l2658 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 17600 0 0 {name=CC27_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 17570 0 0 {name=l2659 lab=vc}
C {devices/lab_pin.sym} 1200 17630 0 0 {name=l2660 lab=nc27_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 17600 0 0 {name=MNC27_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 17570 0 0 {name=l2661 lab=nc27_11}
C {devices/lab_pin.sym} 1380 17600 0 0 {name=l2662 lab=tc27}
C {devices/lab_pin.sym} 1420 17630 0 0 {name=l2663 lab=vss}
C {devices/lab_pin.sym} 1420 17600 0 0 {name=l2664 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 17760 0 0 {name=CC27_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 17730 0 0 {name=l2665 lab=vc}
C {devices/lab_pin.sym} 0 17790 0 0 {name=l2666 lab=nc27_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 17760 0 0 {name=MNC27_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 17730 0 0 {name=l2667 lab=nc27_12}
C {devices/lab_pin.sym} 180 17760 0 0 {name=l2668 lab=tc27}
C {devices/lab_pin.sym} 220 17790 0 0 {name=l2669 lab=vss}
C {devices/lab_pin.sym} 220 17760 0 0 {name=l2670 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 17760 0 0 {name=CC27_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 17730 0 0 {name=l2671 lab=vc}
C {devices/lab_pin.sym} 400 17790 0 0 {name=l2672 lab=nc27_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 17760 0 0 {name=MNC27_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 17730 0 0 {name=l2673 lab=nc27_13}
C {devices/lab_pin.sym} 580 17760 0 0 {name=l2674 lab=tc27}
C {devices/lab_pin.sym} 620 17790 0 0 {name=l2675 lab=vss}
C {devices/lab_pin.sym} 620 17760 0 0 {name=l2676 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 17760 0 0 {name=CC27_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 17730 0 0 {name=l2677 lab=vc}
C {devices/lab_pin.sym} 800 17790 0 0 {name=l2678 lab=nc27_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 17760 0 0 {name=MNC27_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 17730 0 0 {name=l2679 lab=nc27_14}
C {devices/lab_pin.sym} 980 17760 0 0 {name=l2680 lab=tc27}
C {devices/lab_pin.sym} 1020 17790 0 0 {name=l2681 lab=vss}
C {devices/lab_pin.sym} 1020 17760 0 0 {name=l2682 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 17760 0 0 {name=CC27_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 17730 0 0 {name=l2683 lab=vc}
C {devices/lab_pin.sym} 1200 17790 0 0 {name=l2684 lab=nc27_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 17760 0 0 {name=MNC27_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 17730 0 0 {name=l2685 lab=nc27_15}
C {devices/lab_pin.sym} 1380 17760 0 0 {name=l2686 lab=tc27}
C {devices/lab_pin.sym} 1420 17790 0 0 {name=l2687 lab=vss}
C {devices/lab_pin.sym} 1420 17760 0 0 {name=l2688 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 17920 0 0 {name=CC28_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 17890 0 0 {name=l2689 lab=vc}
C {devices/lab_pin.sym} 0 17950 0 0 {name=l2690 lab=nc28_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 17920 0 0 {name=MNC28_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 17890 0 0 {name=l2691 lab=nc28_0}
C {devices/lab_pin.sym} 180 17920 0 0 {name=l2692 lab=tc28}
C {devices/lab_pin.sym} 220 17950 0 0 {name=l2693 lab=vss}
C {devices/lab_pin.sym} 220 17920 0 0 {name=l2694 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 17920 0 0 {name=CC28_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 17890 0 0 {name=l2695 lab=vc}
C {devices/lab_pin.sym} 400 17950 0 0 {name=l2696 lab=nc28_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 17920 0 0 {name=MNC28_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 17890 0 0 {name=l2697 lab=nc28_1}
C {devices/lab_pin.sym} 580 17920 0 0 {name=l2698 lab=tc28}
C {devices/lab_pin.sym} 620 17950 0 0 {name=l2699 lab=vss}
C {devices/lab_pin.sym} 620 17920 0 0 {name=l2700 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 17920 0 0 {name=CC28_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 17890 0 0 {name=l2701 lab=vc}
C {devices/lab_pin.sym} 800 17950 0 0 {name=l2702 lab=nc28_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 17920 0 0 {name=MNC28_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 17890 0 0 {name=l2703 lab=nc28_2}
C {devices/lab_pin.sym} 980 17920 0 0 {name=l2704 lab=tc28}
C {devices/lab_pin.sym} 1020 17950 0 0 {name=l2705 lab=vss}
C {devices/lab_pin.sym} 1020 17920 0 0 {name=l2706 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 17920 0 0 {name=CC28_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 17890 0 0 {name=l2707 lab=vc}
C {devices/lab_pin.sym} 1200 17950 0 0 {name=l2708 lab=nc28_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 17920 0 0 {name=MNC28_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 17890 0 0 {name=l2709 lab=nc28_3}
C {devices/lab_pin.sym} 1380 17920 0 0 {name=l2710 lab=tc28}
C {devices/lab_pin.sym} 1420 17950 0 0 {name=l2711 lab=vss}
C {devices/lab_pin.sym} 1420 17920 0 0 {name=l2712 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 18080 0 0 {name=CC28_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 18050 0 0 {name=l2713 lab=vc}
C {devices/lab_pin.sym} 0 18110 0 0 {name=l2714 lab=nc28_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 18080 0 0 {name=MNC28_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 18050 0 0 {name=l2715 lab=nc28_4}
C {devices/lab_pin.sym} 180 18080 0 0 {name=l2716 lab=tc28}
C {devices/lab_pin.sym} 220 18110 0 0 {name=l2717 lab=vss}
C {devices/lab_pin.sym} 220 18080 0 0 {name=l2718 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 18080 0 0 {name=CC28_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 18050 0 0 {name=l2719 lab=vc}
C {devices/lab_pin.sym} 400 18110 0 0 {name=l2720 lab=nc28_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 18080 0 0 {name=MNC28_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 18050 0 0 {name=l2721 lab=nc28_5}
C {devices/lab_pin.sym} 580 18080 0 0 {name=l2722 lab=tc28}
C {devices/lab_pin.sym} 620 18110 0 0 {name=l2723 lab=vss}
C {devices/lab_pin.sym} 620 18080 0 0 {name=l2724 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 18080 0 0 {name=CC28_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 18050 0 0 {name=l2725 lab=vc}
C {devices/lab_pin.sym} 800 18110 0 0 {name=l2726 lab=nc28_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 18080 0 0 {name=MNC28_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 18050 0 0 {name=l2727 lab=nc28_6}
C {devices/lab_pin.sym} 980 18080 0 0 {name=l2728 lab=tc28}
C {devices/lab_pin.sym} 1020 18110 0 0 {name=l2729 lab=vss}
C {devices/lab_pin.sym} 1020 18080 0 0 {name=l2730 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 18080 0 0 {name=CC28_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 18050 0 0 {name=l2731 lab=vc}
C {devices/lab_pin.sym} 1200 18110 0 0 {name=l2732 lab=nc28_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 18080 0 0 {name=MNC28_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 18050 0 0 {name=l2733 lab=nc28_7}
C {devices/lab_pin.sym} 1380 18080 0 0 {name=l2734 lab=tc28}
C {devices/lab_pin.sym} 1420 18110 0 0 {name=l2735 lab=vss}
C {devices/lab_pin.sym} 1420 18080 0 0 {name=l2736 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 18240 0 0 {name=CC28_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 18210 0 0 {name=l2737 lab=vc}
C {devices/lab_pin.sym} 0 18270 0 0 {name=l2738 lab=nc28_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 18240 0 0 {name=MNC28_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 18210 0 0 {name=l2739 lab=nc28_8}
C {devices/lab_pin.sym} 180 18240 0 0 {name=l2740 lab=tc28}
C {devices/lab_pin.sym} 220 18270 0 0 {name=l2741 lab=vss}
C {devices/lab_pin.sym} 220 18240 0 0 {name=l2742 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 18240 0 0 {name=CC28_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 18210 0 0 {name=l2743 lab=vc}
C {devices/lab_pin.sym} 400 18270 0 0 {name=l2744 lab=nc28_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 18240 0 0 {name=MNC28_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 18210 0 0 {name=l2745 lab=nc28_9}
C {devices/lab_pin.sym} 580 18240 0 0 {name=l2746 lab=tc28}
C {devices/lab_pin.sym} 620 18270 0 0 {name=l2747 lab=vss}
C {devices/lab_pin.sym} 620 18240 0 0 {name=l2748 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 18240 0 0 {name=CC28_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 18210 0 0 {name=l2749 lab=vc}
C {devices/lab_pin.sym} 800 18270 0 0 {name=l2750 lab=nc28_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 18240 0 0 {name=MNC28_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 18210 0 0 {name=l2751 lab=nc28_10}
C {devices/lab_pin.sym} 980 18240 0 0 {name=l2752 lab=tc28}
C {devices/lab_pin.sym} 1020 18270 0 0 {name=l2753 lab=vss}
C {devices/lab_pin.sym} 1020 18240 0 0 {name=l2754 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 18240 0 0 {name=CC28_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 18210 0 0 {name=l2755 lab=vc}
C {devices/lab_pin.sym} 1200 18270 0 0 {name=l2756 lab=nc28_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 18240 0 0 {name=MNC28_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 18210 0 0 {name=l2757 lab=nc28_11}
C {devices/lab_pin.sym} 1380 18240 0 0 {name=l2758 lab=tc28}
C {devices/lab_pin.sym} 1420 18270 0 0 {name=l2759 lab=vss}
C {devices/lab_pin.sym} 1420 18240 0 0 {name=l2760 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 18400 0 0 {name=CC28_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 18370 0 0 {name=l2761 lab=vc}
C {devices/lab_pin.sym} 0 18430 0 0 {name=l2762 lab=nc28_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 18400 0 0 {name=MNC28_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 18370 0 0 {name=l2763 lab=nc28_12}
C {devices/lab_pin.sym} 180 18400 0 0 {name=l2764 lab=tc28}
C {devices/lab_pin.sym} 220 18430 0 0 {name=l2765 lab=vss}
C {devices/lab_pin.sym} 220 18400 0 0 {name=l2766 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 18400 0 0 {name=CC28_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 18370 0 0 {name=l2767 lab=vc}
C {devices/lab_pin.sym} 400 18430 0 0 {name=l2768 lab=nc28_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 18400 0 0 {name=MNC28_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 18370 0 0 {name=l2769 lab=nc28_13}
C {devices/lab_pin.sym} 580 18400 0 0 {name=l2770 lab=tc28}
C {devices/lab_pin.sym} 620 18430 0 0 {name=l2771 lab=vss}
C {devices/lab_pin.sym} 620 18400 0 0 {name=l2772 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 18400 0 0 {name=CC28_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 18370 0 0 {name=l2773 lab=vc}
C {devices/lab_pin.sym} 800 18430 0 0 {name=l2774 lab=nc28_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 18400 0 0 {name=MNC28_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 18370 0 0 {name=l2775 lab=nc28_14}
C {devices/lab_pin.sym} 980 18400 0 0 {name=l2776 lab=tc28}
C {devices/lab_pin.sym} 1020 18430 0 0 {name=l2777 lab=vss}
C {devices/lab_pin.sym} 1020 18400 0 0 {name=l2778 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 18400 0 0 {name=CC28_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 18370 0 0 {name=l2779 lab=vc}
C {devices/lab_pin.sym} 1200 18430 0 0 {name=l2780 lab=nc28_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 18400 0 0 {name=MNC28_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 18370 0 0 {name=l2781 lab=nc28_15}
C {devices/lab_pin.sym} 1380 18400 0 0 {name=l2782 lab=tc28}
C {devices/lab_pin.sym} 1420 18430 0 0 {name=l2783 lab=vss}
C {devices/lab_pin.sym} 1420 18400 0 0 {name=l2784 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 18560 0 0 {name=CC29_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 18530 0 0 {name=l2785 lab=vc}
C {devices/lab_pin.sym} 0 18590 0 0 {name=l2786 lab=nc29_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 18560 0 0 {name=MNC29_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 18530 0 0 {name=l2787 lab=nc29_0}
C {devices/lab_pin.sym} 180 18560 0 0 {name=l2788 lab=tc29}
C {devices/lab_pin.sym} 220 18590 0 0 {name=l2789 lab=vss}
C {devices/lab_pin.sym} 220 18560 0 0 {name=l2790 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 18560 0 0 {name=CC29_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 18530 0 0 {name=l2791 lab=vc}
C {devices/lab_pin.sym} 400 18590 0 0 {name=l2792 lab=nc29_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 18560 0 0 {name=MNC29_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 18530 0 0 {name=l2793 lab=nc29_1}
C {devices/lab_pin.sym} 580 18560 0 0 {name=l2794 lab=tc29}
C {devices/lab_pin.sym} 620 18590 0 0 {name=l2795 lab=vss}
C {devices/lab_pin.sym} 620 18560 0 0 {name=l2796 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 18560 0 0 {name=CC29_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 18530 0 0 {name=l2797 lab=vc}
C {devices/lab_pin.sym} 800 18590 0 0 {name=l2798 lab=nc29_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 18560 0 0 {name=MNC29_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 18530 0 0 {name=l2799 lab=nc29_2}
C {devices/lab_pin.sym} 980 18560 0 0 {name=l2800 lab=tc29}
C {devices/lab_pin.sym} 1020 18590 0 0 {name=l2801 lab=vss}
C {devices/lab_pin.sym} 1020 18560 0 0 {name=l2802 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 18560 0 0 {name=CC29_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 18530 0 0 {name=l2803 lab=vc}
C {devices/lab_pin.sym} 1200 18590 0 0 {name=l2804 lab=nc29_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 18560 0 0 {name=MNC29_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 18530 0 0 {name=l2805 lab=nc29_3}
C {devices/lab_pin.sym} 1380 18560 0 0 {name=l2806 lab=tc29}
C {devices/lab_pin.sym} 1420 18590 0 0 {name=l2807 lab=vss}
C {devices/lab_pin.sym} 1420 18560 0 0 {name=l2808 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 18720 0 0 {name=CC29_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 18690 0 0 {name=l2809 lab=vc}
C {devices/lab_pin.sym} 0 18750 0 0 {name=l2810 lab=nc29_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 18720 0 0 {name=MNC29_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 18690 0 0 {name=l2811 lab=nc29_4}
C {devices/lab_pin.sym} 180 18720 0 0 {name=l2812 lab=tc29}
C {devices/lab_pin.sym} 220 18750 0 0 {name=l2813 lab=vss}
C {devices/lab_pin.sym} 220 18720 0 0 {name=l2814 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 18720 0 0 {name=CC29_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 18690 0 0 {name=l2815 lab=vc}
C {devices/lab_pin.sym} 400 18750 0 0 {name=l2816 lab=nc29_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 18720 0 0 {name=MNC29_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 18690 0 0 {name=l2817 lab=nc29_5}
C {devices/lab_pin.sym} 580 18720 0 0 {name=l2818 lab=tc29}
C {devices/lab_pin.sym} 620 18750 0 0 {name=l2819 lab=vss}
C {devices/lab_pin.sym} 620 18720 0 0 {name=l2820 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 18720 0 0 {name=CC29_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 18690 0 0 {name=l2821 lab=vc}
C {devices/lab_pin.sym} 800 18750 0 0 {name=l2822 lab=nc29_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 18720 0 0 {name=MNC29_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 18690 0 0 {name=l2823 lab=nc29_6}
C {devices/lab_pin.sym} 980 18720 0 0 {name=l2824 lab=tc29}
C {devices/lab_pin.sym} 1020 18750 0 0 {name=l2825 lab=vss}
C {devices/lab_pin.sym} 1020 18720 0 0 {name=l2826 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 18720 0 0 {name=CC29_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 18690 0 0 {name=l2827 lab=vc}
C {devices/lab_pin.sym} 1200 18750 0 0 {name=l2828 lab=nc29_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 18720 0 0 {name=MNC29_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 18690 0 0 {name=l2829 lab=nc29_7}
C {devices/lab_pin.sym} 1380 18720 0 0 {name=l2830 lab=tc29}
C {devices/lab_pin.sym} 1420 18750 0 0 {name=l2831 lab=vss}
C {devices/lab_pin.sym} 1420 18720 0 0 {name=l2832 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 18880 0 0 {name=CC29_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 18850 0 0 {name=l2833 lab=vc}
C {devices/lab_pin.sym} 0 18910 0 0 {name=l2834 lab=nc29_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 18880 0 0 {name=MNC29_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 18850 0 0 {name=l2835 lab=nc29_8}
C {devices/lab_pin.sym} 180 18880 0 0 {name=l2836 lab=tc29}
C {devices/lab_pin.sym} 220 18910 0 0 {name=l2837 lab=vss}
C {devices/lab_pin.sym} 220 18880 0 0 {name=l2838 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 18880 0 0 {name=CC29_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 18850 0 0 {name=l2839 lab=vc}
C {devices/lab_pin.sym} 400 18910 0 0 {name=l2840 lab=nc29_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 18880 0 0 {name=MNC29_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 18850 0 0 {name=l2841 lab=nc29_9}
C {devices/lab_pin.sym} 580 18880 0 0 {name=l2842 lab=tc29}
C {devices/lab_pin.sym} 620 18910 0 0 {name=l2843 lab=vss}
C {devices/lab_pin.sym} 620 18880 0 0 {name=l2844 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 18880 0 0 {name=CC29_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 18850 0 0 {name=l2845 lab=vc}
C {devices/lab_pin.sym} 800 18910 0 0 {name=l2846 lab=nc29_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 18880 0 0 {name=MNC29_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 18850 0 0 {name=l2847 lab=nc29_10}
C {devices/lab_pin.sym} 980 18880 0 0 {name=l2848 lab=tc29}
C {devices/lab_pin.sym} 1020 18910 0 0 {name=l2849 lab=vss}
C {devices/lab_pin.sym} 1020 18880 0 0 {name=l2850 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 18880 0 0 {name=CC29_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 18850 0 0 {name=l2851 lab=vc}
C {devices/lab_pin.sym} 1200 18910 0 0 {name=l2852 lab=nc29_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 18880 0 0 {name=MNC29_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 18850 0 0 {name=l2853 lab=nc29_11}
C {devices/lab_pin.sym} 1380 18880 0 0 {name=l2854 lab=tc29}
C {devices/lab_pin.sym} 1420 18910 0 0 {name=l2855 lab=vss}
C {devices/lab_pin.sym} 1420 18880 0 0 {name=l2856 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 19040 0 0 {name=CC29_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 19010 0 0 {name=l2857 lab=vc}
C {devices/lab_pin.sym} 0 19070 0 0 {name=l2858 lab=nc29_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 19040 0 0 {name=MNC29_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 19010 0 0 {name=l2859 lab=nc29_12}
C {devices/lab_pin.sym} 180 19040 0 0 {name=l2860 lab=tc29}
C {devices/lab_pin.sym} 220 19070 0 0 {name=l2861 lab=vss}
C {devices/lab_pin.sym} 220 19040 0 0 {name=l2862 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 19040 0 0 {name=CC29_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 19010 0 0 {name=l2863 lab=vc}
C {devices/lab_pin.sym} 400 19070 0 0 {name=l2864 lab=nc29_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 19040 0 0 {name=MNC29_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 19010 0 0 {name=l2865 lab=nc29_13}
C {devices/lab_pin.sym} 580 19040 0 0 {name=l2866 lab=tc29}
C {devices/lab_pin.sym} 620 19070 0 0 {name=l2867 lab=vss}
C {devices/lab_pin.sym} 620 19040 0 0 {name=l2868 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 19040 0 0 {name=CC29_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 19010 0 0 {name=l2869 lab=vc}
C {devices/lab_pin.sym} 800 19070 0 0 {name=l2870 lab=nc29_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 19040 0 0 {name=MNC29_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 19010 0 0 {name=l2871 lab=nc29_14}
C {devices/lab_pin.sym} 980 19040 0 0 {name=l2872 lab=tc29}
C {devices/lab_pin.sym} 1020 19070 0 0 {name=l2873 lab=vss}
C {devices/lab_pin.sym} 1020 19040 0 0 {name=l2874 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 19040 0 0 {name=CC29_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 19010 0 0 {name=l2875 lab=vc}
C {devices/lab_pin.sym} 1200 19070 0 0 {name=l2876 lab=nc29_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 19040 0 0 {name=MNC29_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 19010 0 0 {name=l2877 lab=nc29_15}
C {devices/lab_pin.sym} 1380 19040 0 0 {name=l2878 lab=tc29}
C {devices/lab_pin.sym} 1420 19070 0 0 {name=l2879 lab=vss}
C {devices/lab_pin.sym} 1420 19040 0 0 {name=l2880 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 19200 0 0 {name=CC30_0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 19170 0 0 {name=l2881 lab=vc}
C {devices/lab_pin.sym} 0 19230 0 0 {name=l2882 lab=nc30_0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 19200 0 0 {name=MNC30_0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 19170 0 0 {name=l2883 lab=nc30_0}
C {devices/lab_pin.sym} 180 19200 0 0 {name=l2884 lab=tc30}
C {devices/lab_pin.sym} 220 19230 0 0 {name=l2885 lab=vss}
C {devices/lab_pin.sym} 220 19200 0 0 {name=l2886 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 19200 0 0 {name=CC30_1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 19170 0 0 {name=l2887 lab=vc}
C {devices/lab_pin.sym} 400 19230 0 0 {name=l2888 lab=nc30_1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 19200 0 0 {name=MNC30_1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 19170 0 0 {name=l2889 lab=nc30_1}
C {devices/lab_pin.sym} 580 19200 0 0 {name=l2890 lab=tc30}
C {devices/lab_pin.sym} 620 19230 0 0 {name=l2891 lab=vss}
C {devices/lab_pin.sym} 620 19200 0 0 {name=l2892 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 19200 0 0 {name=CC30_2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 19170 0 0 {name=l2893 lab=vc}
C {devices/lab_pin.sym} 800 19230 0 0 {name=l2894 lab=nc30_2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 19200 0 0 {name=MNC30_2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 19170 0 0 {name=l2895 lab=nc30_2}
C {devices/lab_pin.sym} 980 19200 0 0 {name=l2896 lab=tc30}
C {devices/lab_pin.sym} 1020 19230 0 0 {name=l2897 lab=vss}
C {devices/lab_pin.sym} 1020 19200 0 0 {name=l2898 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 19200 0 0 {name=CC30_3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 19170 0 0 {name=l2899 lab=vc}
C {devices/lab_pin.sym} 1200 19230 0 0 {name=l2900 lab=nc30_3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 19200 0 0 {name=MNC30_3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 19170 0 0 {name=l2901 lab=nc30_3}
C {devices/lab_pin.sym} 1380 19200 0 0 {name=l2902 lab=tc30}
C {devices/lab_pin.sym} 1420 19230 0 0 {name=l2903 lab=vss}
C {devices/lab_pin.sym} 1420 19200 0 0 {name=l2904 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 19360 0 0 {name=CC30_4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 19330 0 0 {name=l2905 lab=vc}
C {devices/lab_pin.sym} 0 19390 0 0 {name=l2906 lab=nc30_4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 19360 0 0 {name=MNC30_4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 19330 0 0 {name=l2907 lab=nc30_4}
C {devices/lab_pin.sym} 180 19360 0 0 {name=l2908 lab=tc30}
C {devices/lab_pin.sym} 220 19390 0 0 {name=l2909 lab=vss}
C {devices/lab_pin.sym} 220 19360 0 0 {name=l2910 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 19360 0 0 {name=CC30_5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 19330 0 0 {name=l2911 lab=vc}
C {devices/lab_pin.sym} 400 19390 0 0 {name=l2912 lab=nc30_5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 19360 0 0 {name=MNC30_5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 19330 0 0 {name=l2913 lab=nc30_5}
C {devices/lab_pin.sym} 580 19360 0 0 {name=l2914 lab=tc30}
C {devices/lab_pin.sym} 620 19390 0 0 {name=l2915 lab=vss}
C {devices/lab_pin.sym} 620 19360 0 0 {name=l2916 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 19360 0 0 {name=CC30_6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 19330 0 0 {name=l2917 lab=vc}
C {devices/lab_pin.sym} 800 19390 0 0 {name=l2918 lab=nc30_6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 19360 0 0 {name=MNC30_6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 19330 0 0 {name=l2919 lab=nc30_6}
C {devices/lab_pin.sym} 980 19360 0 0 {name=l2920 lab=tc30}
C {devices/lab_pin.sym} 1020 19390 0 0 {name=l2921 lab=vss}
C {devices/lab_pin.sym} 1020 19360 0 0 {name=l2922 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 19360 0 0 {name=CC30_7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 19330 0 0 {name=l2923 lab=vc}
C {devices/lab_pin.sym} 1200 19390 0 0 {name=l2924 lab=nc30_7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 19360 0 0 {name=MNC30_7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 19330 0 0 {name=l2925 lab=nc30_7}
C {devices/lab_pin.sym} 1380 19360 0 0 {name=l2926 lab=tc30}
C {devices/lab_pin.sym} 1420 19390 0 0 {name=l2927 lab=vss}
C {devices/lab_pin.sym} 1420 19360 0 0 {name=l2928 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 19520 0 0 {name=CC30_8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 19490 0 0 {name=l2929 lab=vc}
C {devices/lab_pin.sym} 0 19550 0 0 {name=l2930 lab=nc30_8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 19520 0 0 {name=MNC30_8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 19490 0 0 {name=l2931 lab=nc30_8}
C {devices/lab_pin.sym} 180 19520 0 0 {name=l2932 lab=tc30}
C {devices/lab_pin.sym} 220 19550 0 0 {name=l2933 lab=vss}
C {devices/lab_pin.sym} 220 19520 0 0 {name=l2934 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 19520 0 0 {name=CC30_9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 19490 0 0 {name=l2935 lab=vc}
C {devices/lab_pin.sym} 400 19550 0 0 {name=l2936 lab=nc30_9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 19520 0 0 {name=MNC30_9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 19490 0 0 {name=l2937 lab=nc30_9}
C {devices/lab_pin.sym} 580 19520 0 0 {name=l2938 lab=tc30}
C {devices/lab_pin.sym} 620 19550 0 0 {name=l2939 lab=vss}
C {devices/lab_pin.sym} 620 19520 0 0 {name=l2940 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 19520 0 0 {name=CC30_10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 19490 0 0 {name=l2941 lab=vc}
C {devices/lab_pin.sym} 800 19550 0 0 {name=l2942 lab=nc30_10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 19520 0 0 {name=MNC30_10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 19490 0 0 {name=l2943 lab=nc30_10}
C {devices/lab_pin.sym} 980 19520 0 0 {name=l2944 lab=tc30}
C {devices/lab_pin.sym} 1020 19550 0 0 {name=l2945 lab=vss}
C {devices/lab_pin.sym} 1020 19520 0 0 {name=l2946 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 19520 0 0 {name=CC30_11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 19490 0 0 {name=l2947 lab=vc}
C {devices/lab_pin.sym} 1200 19550 0 0 {name=l2948 lab=nc30_11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 19520 0 0 {name=MNC30_11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 19490 0 0 {name=l2949 lab=nc30_11}
C {devices/lab_pin.sym} 1380 19520 0 0 {name=l2950 lab=tc30}
C {devices/lab_pin.sym} 1420 19550 0 0 {name=l2951 lab=vss}
C {devices/lab_pin.sym} 1420 19520 0 0 {name=l2952 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 19680 0 0 {name=CC30_12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 19650 0 0 {name=l2953 lab=vc}
C {devices/lab_pin.sym} 0 19710 0 0 {name=l2954 lab=nc30_12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 19680 0 0 {name=MNC30_12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 19650 0 0 {name=l2955 lab=nc30_12}
C {devices/lab_pin.sym} 180 19680 0 0 {name=l2956 lab=tc30}
C {devices/lab_pin.sym} 220 19710 0 0 {name=l2957 lab=vss}
C {devices/lab_pin.sym} 220 19680 0 0 {name=l2958 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 19680 0 0 {name=CC30_13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 19650 0 0 {name=l2959 lab=vc}
C {devices/lab_pin.sym} 400 19710 0 0 {name=l2960 lab=nc30_13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 19680 0 0 {name=MNC30_13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 19650 0 0 {name=l2961 lab=nc30_13}
C {devices/lab_pin.sym} 580 19680 0 0 {name=l2962 lab=tc30}
C {devices/lab_pin.sym} 620 19710 0 0 {name=l2963 lab=vss}
C {devices/lab_pin.sym} 620 19680 0 0 {name=l2964 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 19680 0 0 {name=CC30_14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 19650 0 0 {name=l2965 lab=vc}
C {devices/lab_pin.sym} 800 19710 0 0 {name=l2966 lab=nc30_14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 19680 0 0 {name=MNC30_14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 19650 0 0 {name=l2967 lab=nc30_14}
C {devices/lab_pin.sym} 980 19680 0 0 {name=l2968 lab=tc30}
C {devices/lab_pin.sym} 1020 19710 0 0 {name=l2969 lab=vss}
C {devices/lab_pin.sym} 1020 19680 0 0 {name=l2970 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 19680 0 0 {name=CC30_15
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 19650 0 0 {name=l2971 lab=vc}
C {devices/lab_pin.sym} 1200 19710 0 0 {name=l2972 lab=nc30_15}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 19680 0 0 {name=MNC30_15
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 19650 0 0 {name=l2973 lab=nc30_15}
C {devices/lab_pin.sym} 1380 19680 0 0 {name=l2974 lab=tc30}
C {devices/lab_pin.sym} 1420 19710 0 0 {name=l2975 lab=vss}
C {devices/lab_pin.sym} 1420 19680 0 0 {name=l2976 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 19840 0 0 {name=CF0
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 19810 0 0 {name=l2977 lab=vc}
C {devices/lab_pin.sym} 0 19870 0 0 {name=l2978 lab=nf0}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 19840 0 0 {name=MNF0
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 19810 0 0 {name=l2979 lab=nf0}
C {devices/lab_pin.sym} 180 19840 0 0 {name=l2980 lab=tf0}
C {devices/lab_pin.sym} 220 19870 0 0 {name=l2981 lab=vss}
C {devices/lab_pin.sym} 220 19840 0 0 {name=l2982 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 19840 0 0 {name=CF1
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 19810 0 0 {name=l2983 lab=vc}
C {devices/lab_pin.sym} 400 19870 0 0 {name=l2984 lab=nf1}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 19840 0 0 {name=MNF1
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 19810 0 0 {name=l2985 lab=nf1}
C {devices/lab_pin.sym} 580 19840 0 0 {name=l2986 lab=tf1}
C {devices/lab_pin.sym} 620 19870 0 0 {name=l2987 lab=vss}
C {devices/lab_pin.sym} 620 19840 0 0 {name=l2988 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 19840 0 0 {name=CF2
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 19810 0 0 {name=l2989 lab=vc}
C {devices/lab_pin.sym} 800 19870 0 0 {name=l2990 lab=nf2}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 19840 0 0 {name=MNF2
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 19810 0 0 {name=l2991 lab=nf2}
C {devices/lab_pin.sym} 980 19840 0 0 {name=l2992 lab=tf2}
C {devices/lab_pin.sym} 1020 19870 0 0 {name=l2993 lab=vss}
C {devices/lab_pin.sym} 1020 19840 0 0 {name=l2994 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 19840 0 0 {name=CF3
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 19810 0 0 {name=l2995 lab=vc}
C {devices/lab_pin.sym} 1200 19870 0 0 {name=l2996 lab=nf3}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 19840 0 0 {name=MNF3
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 19810 0 0 {name=l2997 lab=nf3}
C {devices/lab_pin.sym} 1380 19840 0 0 {name=l2998 lab=tf3}
C {devices/lab_pin.sym} 1420 19870 0 0 {name=l2999 lab=vss}
C {devices/lab_pin.sym} 1420 19840 0 0 {name=l3000 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 20000 0 0 {name=CF4
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 19970 0 0 {name=l3001 lab=vc}
C {devices/lab_pin.sym} 0 20030 0 0 {name=l3002 lab=nf4}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 20000 0 0 {name=MNF4
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 19970 0 0 {name=l3003 lab=nf4}
C {devices/lab_pin.sym} 180 20000 0 0 {name=l3004 lab=tf4}
C {devices/lab_pin.sym} 220 20030 0 0 {name=l3005 lab=vss}
C {devices/lab_pin.sym} 220 20000 0 0 {name=l3006 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 20000 0 0 {name=CF5
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 19970 0 0 {name=l3007 lab=vc}
C {devices/lab_pin.sym} 400 20030 0 0 {name=l3008 lab=nf5}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 20000 0 0 {name=MNF5
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 19970 0 0 {name=l3009 lab=nf5}
C {devices/lab_pin.sym} 580 20000 0 0 {name=l3010 lab=tf5}
C {devices/lab_pin.sym} 620 20030 0 0 {name=l3011 lab=vss}
C {devices/lab_pin.sym} 620 20000 0 0 {name=l3012 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 20000 0 0 {name=CF6
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 19970 0 0 {name=l3013 lab=vc}
C {devices/lab_pin.sym} 800 20030 0 0 {name=l3014 lab=nf6}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 20000 0 0 {name=MNF6
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 19970 0 0 {name=l3015 lab=nf6}
C {devices/lab_pin.sym} 980 20000 0 0 {name=l3016 lab=tf6}
C {devices/lab_pin.sym} 1020 20030 0 0 {name=l3017 lab=vss}
C {devices/lab_pin.sym} 1020 20000 0 0 {name=l3018 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 20000 0 0 {name=CF7
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 19970 0 0 {name=l3019 lab=vc}
C {devices/lab_pin.sym} 1200 20030 0 0 {name=l3020 lab=nf7}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 20000 0 0 {name=MNF7
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 19970 0 0 {name=l3021 lab=nf7}
C {devices/lab_pin.sym} 1380 20000 0 0 {name=l3022 lab=tf7}
C {devices/lab_pin.sym} 1420 20030 0 0 {name=l3023 lab=vss}
C {devices/lab_pin.sym} 1420 20000 0 0 {name=l3024 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 20160 0 0 {name=CF8
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 20130 0 0 {name=l3025 lab=vc}
C {devices/lab_pin.sym} 0 20190 0 0 {name=l3026 lab=nf8}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 20160 0 0 {name=MNF8
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 20130 0 0 {name=l3027 lab=nf8}
C {devices/lab_pin.sym} 180 20160 0 0 {name=l3028 lab=tf8}
C {devices/lab_pin.sym} 220 20190 0 0 {name=l3029 lab=vss}
C {devices/lab_pin.sym} 220 20160 0 0 {name=l3030 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 20160 0 0 {name=CF9
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 20130 0 0 {name=l3031 lab=vc}
C {devices/lab_pin.sym} 400 20190 0 0 {name=l3032 lab=nf9}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 20160 0 0 {name=MNF9
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 20130 0 0 {name=l3033 lab=nf9}
C {devices/lab_pin.sym} 580 20160 0 0 {name=l3034 lab=tf9}
C {devices/lab_pin.sym} 620 20190 0 0 {name=l3035 lab=vss}
C {devices/lab_pin.sym} 620 20160 0 0 {name=l3036 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 20160 0 0 {name=CF10
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 20130 0 0 {name=l3037 lab=vc}
C {devices/lab_pin.sym} 800 20190 0 0 {name=l3038 lab=nf10}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 20160 0 0 {name=MNF10
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 20130 0 0 {name=l3039 lab=nf10}
C {devices/lab_pin.sym} 980 20160 0 0 {name=l3040 lab=tf10}
C {devices/lab_pin.sym} 1020 20190 0 0 {name=l3041 lab=vss}
C {devices/lab_pin.sym} 1020 20160 0 0 {name=l3042 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 1200 20160 0 0 {name=CF11
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 1200 20130 0 0 {name=l3043 lab=vc}
C {devices/lab_pin.sym} 1200 20190 0 0 {name=l3044 lab=nf11}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 20160 0 0 {name=MNF11
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1420 20130 0 0 {name=l3045 lab=nf11}
C {devices/lab_pin.sym} 1380 20160 0 0 {name=l3046 lab=tf11}
C {devices/lab_pin.sym} 1420 20190 0 0 {name=l3047 lab=vss}
C {devices/lab_pin.sym} 1420 20160 0 0 {name=l3048 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 0 20320 0 0 {name=CF12
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 0 20290 0 0 {name=l3049 lab=vc}
C {devices/lab_pin.sym} 0 20350 0 0 {name=l3050 lab=nf12}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 20320 0 0 {name=MNF12
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 220 20290 0 0 {name=l3051 lab=nf12}
C {devices/lab_pin.sym} 180 20320 0 0 {name=l3052 lab=tf12}
C {devices/lab_pin.sym} 220 20350 0 0 {name=l3053 lab=vss}
C {devices/lab_pin.sym} 220 20320 0 0 {name=l3054 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 400 20320 0 0 {name=CF13
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 400 20290 0 0 {name=l3055 lab=vc}
C {devices/lab_pin.sym} 400 20350 0 0 {name=l3056 lab=nf13}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 20320 0 0 {name=MNF13
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 620 20290 0 0 {name=l3057 lab=nf13}
C {devices/lab_pin.sym} 580 20320 0 0 {name=l3058 lab=tf13}
C {devices/lab_pin.sym} 620 20350 0 0 {name=l3059 lab=vss}
C {devices/lab_pin.sym} 620 20320 0 0 {name=l3060 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 20320 0 0 {name=CF14
w=1.35u
l=1.35u
m=1
model=cap_cmim
spiceprefix=X
}
C {devices/lab_pin.sym} 800 20290 0 0 {name=l3061 lab=vc}
C {devices/lab_pin.sym} 800 20350 0 0 {name=l3062 lab=nf14}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 20320 0 0 {name=MNF14
l=0.13u
w=0.5u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {devices/lab_pin.sym} 1020 20290 0 0 {name=l3063 lab=nf14}
C {devices/lab_pin.sym} 980 20320 0 0 {name=l3064 lab=tf14}
C {devices/lab_pin.sym} 1020 20350 0 0 {name=l3065 lab=vss}
C {devices/lab_pin.sym} 1020 20320 0 0 {name=l3066 lab=vss}
