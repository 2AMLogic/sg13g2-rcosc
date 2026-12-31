v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=XMl1 l=0.25u w=4u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 20 30 0 1 {name=pXMl1_D lab=out}
C {devices/lab_pin.sym} -20 0 0 1 {name=pXMl1_G lab=ref}
C {devices/lab_pin.sym} 20 -30 0 1 {name=pXMl1_S lab=tp}
C {devices/lab_pin.sym} 20 0 0 1 {name=pXMl1_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 200 0 0 0 {name=XMl2 l=0.25u w=4u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 220 30 0 1 {name=pXMl2_D lab=ob}
C {devices/lab_pin.sym} 180 0 0 1 {name=pXMl2_G lab=in}
C {devices/lab_pin.sym} 220 -30 0 1 {name=pXMl2_S lab=tp}
C {devices/lab_pin.sym} 220 0 0 1 {name=pXMl2_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 400 0 0 0 {name=XMl3 l=1u w=20u ng=1 m=1 model=sg13_lv_pmos}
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
C {devices/lab_pin.sym} 820 -30 0 1 {name=pXMl5_D lab=out}
C {devices/lab_pin.sym} 780 0 0 1 {name=pXMl5_G lab=ob}
C {devices/lab_pin.sym} 820 30 0 1 {name=pXMl5_S lab=vss}
C {devices/lab_pin.sym} 820 0 0 1 {name=pXMl5_B lab=vss}
C {devices/ipin.sym} 0 -400 0 0 {name=pvdd lab=vdd}
C {devices/ipin.sym} 200 -400 0 0 {name=pin lab=in}
C {devices/ipin.sym} 400 -400 0 0 {name=pref lab=ref}
C {devices/ipin.sym} 600 -400 0 0 {name=pnbp lab=nbp}
C {devices/opin.sym} 800 -400 0 0 {name=pout lab=out}
C {devices/iopin.sym} 1000 -400 0 0 {name=pvss lab=vss}
