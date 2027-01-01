v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {sg13g2_pr/rhigh.sym} 0 0 0 0 {name=XR1 w=0.5u l=66u m=1 b=0 body=0 model=rhigh}
C {devices/lab_pin.sym} 0 -30 0 1 {name=pXR1_P lab=vdd}
C {devices/lab_pin.sym} 0 30 0 1 {name=pXR1_M lab=vh}
C {sg13g2_pr/rhigh.sym} 200 0 0 0 {name=XR2 w=0.5u l=132u m=1 b=0 body=0 model=rhigh}
C {devices/lab_pin.sym} 200 -30 0 1 {name=pXR2_P lab=vh}
C {devices/lab_pin.sym} 200 30 0 1 {name=pXR2_M lab=vl}
C {sg13g2_pr/rhigh.sym} 400 0 0 0 {name=XR3 w=0.5u l=66u m=1 b=0 body=0 model=rhigh}
C {devices/lab_pin.sym} 400 -30 0 1 {name=pXR3_P lab=vl}
C {devices/lab_pin.sym} 400 30 0 1 {name=pXR3_M lab=vss}
C {sg13g2_pr/cap_cmim.sym} 600 0 0 0 {name=XCdh w=40u l=40u m=1 model=cap_cmim}
C {devices/lab_pin.sym} 600 -30 0 1 {name=pXCdh_c0 lab=vh}
C {devices/lab_pin.sym} 600 30 0 1 {name=pXCdh_c1 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 0 0 0 {name=XCdl w=40u l=40u m=1 model=cap_cmim}
C {devices/lab_pin.sym} 800 -30 0 1 {name=pXCdl_c0 lab=vl}
C {devices/lab_pin.sym} 800 30 0 1 {name=pXCdl_c1 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 0 0 0 {name=XMdn l=1.5u w=0.22u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1020 -30 0 1 {name=pXMdn_D lab=vl}
C {devices/lab_pin.sym} 980 0 0 1 {name=pXMdn_G lab=vl}
C {devices/lab_pin.sym} 1020 30 0 1 {name=pXMdn_S lab=vss}
C {devices/lab_pin.sym} 1020 0 0 1 {name=pXMdn_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1200 0 0 0 {name=XMdp l=1.5u w=0.66u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1220 30 0 1 {name=pXMdp_D lab=vh}
C {devices/lab_pin.sym} 1180 0 0 1 {name=pXMdp_G lab=vh}
C {devices/lab_pin.sym} 1220 -30 0 1 {name=pXMdp_S lab=vdd}
C {devices/lab_pin.sym} 1220 0 0 1 {name=pXMdp_B lab=vdd}
C {devices/ipin.sym} 0 -400 0 0 {name=pvdd lab=vdd}
C {devices/opin.sym} 200 -400 0 0 {name=pvh lab=vh}
C {devices/opin.sym} 400 -400 0 0 {name=pvl lab=vl}
C {devices/iopin.sym} 600 -400 0 0 {name=pvss lab=vss}
