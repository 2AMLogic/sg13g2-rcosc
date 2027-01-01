v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {sg13g2_pr/rppd.sym} 0 0 0 0 {name=XRb w=0.5u l=80u m=1 b=0 body=0 model=rppd}
C {devices/lab_pin.sym} 0 -30 0 1 {name=pXRb_P lab=vdd}
C {devices/lab_pin.sym} 0 30 0 1 {name=pXRb_M lab=nbx}
C {sg13g2_pr/rppd.sym} 200 0 0 0 {name=XRp w=0.5u l=7u m=1 b=0 body=0 model=rppd}
C {devices/lab_pin.sym} 200 -30 0 1 {name=pXRp_P lab=nbx}
C {devices/lab_pin.sym} 200 30 0 1 {name=pXRp_M lab=nb}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 0 0 0 {name=XMnb l=0.5u w=5u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 420 -30 0 1 {name=pXMnb_D lab=nb}
C {devices/lab_pin.sym} 380 0 0 1 {name=pXMnb_G lab=nbx}
C {devices/lab_pin.sym} 420 30 0 1 {name=pXMnb_S lab=vss}
C {devices/lab_pin.sym} 420 0 0 1 {name=pXMnb_B lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 0 0 0 {name=XMnp l=0.5u w=10u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 620 -30 0 1 {name=pXMnp_D lab=nbp}
C {devices/lab_pin.sym} 580 0 0 1 {name=pXMnp_G lab=nb}
C {devices/lab_pin.sym} 620 30 0 1 {name=pXMnp_S lab=vss}
C {devices/lab_pin.sym} 620 0 0 1 {name=pXMnp_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 0 0 0 {name=XMpb l=0.5u w=10u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 820 30 0 1 {name=pXMpb_D lab=nbp}
C {devices/lab_pin.sym} 780 0 0 1 {name=pXMpb_G lab=nbp}
C {devices/lab_pin.sym} 820 -30 0 1 {name=pXMpb_S lab=vdd}
C {devices/lab_pin.sym} 820 0 0 1 {name=pXMpb_B lab=vdd}
C {devices/ipin.sym} 0 -400 0 0 {name=pvdd lab=vdd}
C {devices/opin.sym} 200 -400 0 0 {name=pnb lab=nb}
C {devices/opin.sym} 400 -400 0 0 {name=pnbp lab=nbp}
C {devices/iopin.sym} 600 -400 0 0 {name=pvss lab=vss}
