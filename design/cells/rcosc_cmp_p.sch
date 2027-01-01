v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=XMl1 l=0.25u w=4u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 20 30 0 1 {name=pXMl1_D lab=oa}
C {devices/lab_pin.sym} -20 0 0 1 {name=pXMl1_G lab=ref}
C {devices/lab_pin.sym} 20 -30 0 1 {name=pXMl1_S lab=tp}
C {devices/lab_pin.sym} 20 0 0 1 {name=pXMl1_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 200 0 0 0 {name=XMl2 l=0.25u w=4u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 220 30 0 1 {name=pXMl2_D lab=ob}
C {devices/lab_pin.sym} 180 0 0 1 {name=pXMl2_G lab=in}
C {devices/lab_pin.sym} 220 -30 0 1 {name=pXMl2_S lab=tp}
C {devices/lab_pin.sym} 220 0 0 1 {name=pXMl2_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 0 0 0 {name=XMl3 l=1u w=10u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 420 30 0 1 {name=pXMl3_D lab=tp}
C {devices/lab_pin.sym} 380 0 0 1 {name=pXMl3_G lab=nbp}
C {devices/lab_pin.sym} 420 -30 0 1 {name=pXMl3_S lab=vdd}
C {devices/lab_pin.sym} 420 0 0 1 {name=pXMl3_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 0 0 0 {name=XMl4 l=0.5u w=2u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 620 -30 0 1 {name=pXMl4_D lab=ob}
C {devices/lab_pin.sym} 580 0 0 1 {name=pXMl4_G lab=ob}
C {devices/lab_pin.sym} 620 30 0 1 {name=pXMl4_S lab=vss}
C {devices/lab_pin.sym} 620 0 0 1 {name=pXMl4_B lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 800 0 0 0 {name=XMl5 l=0.5u w=2u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 820 -30 0 1 {name=pXMl5_D lab=oa}
C {devices/lab_pin.sym} 780 0 0 1 {name=pXMl5_G lab=ob}
C {devices/lab_pin.sym} 820 30 0 1 {name=pXMl5_S lab=vss}
C {devices/lab_pin.sym} 820 0 0 1 {name=pXMl5_B lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 0 0 0 {name=XMl6 l=0.5u w=2u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1020 -30 0 1 {name=pXMl6_D lab=s2}
C {devices/lab_pin.sym} 980 0 0 1 {name=pXMl6_G lab=oa}
C {devices/lab_pin.sym} 1020 30 0 1 {name=pXMl6_S lab=vss}
C {devices/lab_pin.sym} 1020 0 0 1 {name=pXMl6_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1200 0 0 0 {name=XMl7 l=0.5u w=5u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1220 30 0 1 {name=pXMl7_D lab=s2}
C {devices/lab_pin.sym} 1180 0 0 1 {name=pXMl7_G lab=nbp}
C {devices/lab_pin.sym} 1220 -30 0 1 {name=pXMl7_S lab=vdd}
C {devices/lab_pin.sym} 1220 0 0 1 {name=pXMl7_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1400 0 0 0 {name=XMl8 l=0.13u w=2u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1420 30 0 1 {name=pXMl8_D lab=out}
C {devices/lab_pin.sym} 1380 0 0 1 {name=pXMl8_G lab=s2}
C {devices/lab_pin.sym} 1420 -30 0 1 {name=pXMl8_S lab=vdd}
C {devices/lab_pin.sym} 1420 0 0 1 {name=pXMl8_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 0 0 0 {name=XMl9 l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1620 -30 0 1 {name=pXMl9_D lab=out}
C {devices/lab_pin.sym} 1580 0 0 1 {name=pXMl9_G lab=s2}
C {devices/lab_pin.sym} 1620 30 0 1 {name=pXMl9_S lab=vss}
C {devices/lab_pin.sym} 1620 0 0 1 {name=pXMl9_B lab=vss}
C {devices/ipin.sym} 0 -400 0 0 {name=pvdd lab=vdd}
C {devices/ipin.sym} 200 -400 0 0 {name=pin lab=in}
C {devices/ipin.sym} 400 -400 0 0 {name=pref lab=ref}
C {devices/ipin.sym} 600 -400 0 0 {name=pnbp lab=nbp}
C {devices/opin.sym} 800 -400 0 0 {name=pout lab=out}
C {devices/iopin.sym} 1000 -400 0 0 {name=pvss lab=vss}
