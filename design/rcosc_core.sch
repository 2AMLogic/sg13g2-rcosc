v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {rcosc_core_bias.sym} 0 0 0 0 {name=XB}
C {devices/lab_pin.sym} -100 -40 0 1 {name=pXB_vdd lab=vdd}
C {devices/lab_pin.sym} -100 40 0 1 {name=pXB_vss lab=vss}
C {devices/lab_pin.sym} 100 40 0 1 {name=pXB_nb lab=nb}
C {devices/lab_pin.sym} 100 -40 0 1 {name=pXB_nbp lab=nbp}
C {rcosc_refdiv.sym} 400 0 0 0 {name=XR}
C {devices/lab_pin.sym} 300 -40 0 1 {name=pXR_vdd lab=vdd}
C {devices/lab_pin.sym} 300 40 0 1 {name=pXR_vss lab=vss}
C {devices/lab_pin.sym} 500 -40 0 1 {name=pXR_vh lab=vh}
C {devices/lab_pin.sym} 500 40 0 1 {name=pXR_vl lab=vl}
C {rcosc_cmp_n.sym} 0 400 0 0 {name=XCH}
C {devices/lab_pin.sym} -100 340 0 1 {name=pXCH_vdd lab=vdd}
C {devices/lab_pin.sym} -100 380 0 1 {name=pXCH_vss lab=vss}
C {devices/lab_pin.sym} -100 420 0 1 {name=pXCH_in lab=cap}
C {devices/lab_pin.sym} -100 460 0 1 {name=pXCH_ref lab=vh}
C {devices/lab_pin.sym} 100 460 0 1 {name=pXCH_nb lab=nb}
C {devices/lab_pin.sym} 100 380 0 1 {name=pXCH_out lab=oh}
C {rcosc_cmp_p.sym} 400 400 0 0 {name=XCL}
C {devices/lab_pin.sym} 300 340 0 1 {name=pXCL_vdd lab=vdd}
C {devices/lab_pin.sym} 300 380 0 1 {name=pXCL_vss lab=vss}
C {devices/lab_pin.sym} 300 420 0 1 {name=pXCL_in lab=cap}
C {devices/lab_pin.sym} 300 460 0 1 {name=pXCL_ref lab=vl}
C {devices/lab_pin.sym} 500 460 0 1 {name=pXCL_nbp lab=nbp}
C {devices/lab_pin.sym} 500 380 0 1 {name=pXCL_out lab=ol}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 0 0 0 {name=XMq1 l=0.13u w=2u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 20 30 0 1 {name=pXMq1_D lab=q}
C {devices/lab_pin.sym} -20 0 0 1 {name=pXMq1_G lab=ol}
C {devices/lab_pin.sym} 20 -30 0 1 {name=pXMq1_S lab=vdd}
C {devices/lab_pin.sym} 20 0 0 1 {name=pXMq1_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 200 0 0 0 {name=XMq2 l=0.13u w=2u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 220 30 0 1 {name=pXMq2_D lab=q}
C {devices/lab_pin.sym} 180 0 0 1 {name=pXMq2_G lab=qb}
C {devices/lab_pin.sym} 220 -30 0 1 {name=pXMq2_S lab=vdd}
C {devices/lab_pin.sym} 220 0 0 1 {name=pXMq2_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 0 0 0 {name=XMq3 l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 420 -30 0 1 {name=pXMq3_D lab=q}
C {devices/lab_pin.sym} 380 0 0 1 {name=pXMq3_G lab=ol}
C {devices/lab_pin.sym} 420 30 0 1 {name=pXMq3_S lab=n1}
C {devices/lab_pin.sym} 420 0 0 1 {name=pXMq3_B lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 600 0 0 0 {name=XMq4 l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 620 -30 0 1 {name=pXMq4_D lab=n1}
C {devices/lab_pin.sym} 580 0 0 1 {name=pXMq4_G lab=qb}
C {devices/lab_pin.sym} 620 30 0 1 {name=pXMq4_S lab=vss}
C {devices/lab_pin.sym} 620 0 0 1 {name=pXMq4_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 0 0 0 {name=XMq5 l=0.13u w=2u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 820 30 0 1 {name=pXMq5_D lab=qb}
C {devices/lab_pin.sym} 780 0 0 1 {name=pXMq5_G lab=oh}
C {devices/lab_pin.sym} 820 -30 0 1 {name=pXMq5_S lab=vdd}
C {devices/lab_pin.sym} 820 0 0 1 {name=pXMq5_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1000 0 0 0 {name=XMq6 l=0.13u w=2u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1020 30 0 1 {name=pXMq6_D lab=qb}
C {devices/lab_pin.sym} 980 0 0 1 {name=pXMq6_G lab=q}
C {devices/lab_pin.sym} 1020 -30 0 1 {name=pXMq6_S lab=vdd}
C {devices/lab_pin.sym} 1020 0 0 1 {name=pXMq6_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 0 0 0 {name=XMq7 l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1220 -30 0 1 {name=pXMq7_D lab=qb}
C {devices/lab_pin.sym} 1180 0 0 1 {name=pXMq7_G lab=oh}
C {devices/lab_pin.sym} 1220 30 0 1 {name=pXMq7_S lab=n2}
C {devices/lab_pin.sym} 1220 0 0 1 {name=pXMq7_B lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 0 0 0 {name=XMq8 l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1420 -30 0 1 {name=pXMq8_D lab=n2}
C {devices/lab_pin.sym} 1380 0 0 1 {name=pXMq8_G lab=q}
C {devices/lab_pin.sym} 1420 30 0 1 {name=pXMq8_S lab=vss}
C {devices/lab_pin.sym} 1420 0 0 1 {name=pXMq8_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1600 0 0 0 {name=XMd1p l=0.13u w=2u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1620 30 0 1 {name=pXMd1p_D lab=d1}
C {devices/lab_pin.sym} 1580 0 0 1 {name=pXMd1p_G lab=q}
C {devices/lab_pin.sym} 1620 -30 0 1 {name=pXMd1p_S lab=vdd}
C {devices/lab_pin.sym} 1620 0 0 1 {name=pXMd1p_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1800 0 0 0 {name=XMd1n l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1820 -30 0 1 {name=pXMd1n_D lab=d1}
C {devices/lab_pin.sym} 1780 0 0 1 {name=pXMd1n_G lab=q}
C {devices/lab_pin.sym} 1820 30 0 1 {name=pXMd1n_S lab=vss}
C {devices/lab_pin.sym} 1820 0 0 1 {name=pXMd1n_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 200 0 0 {name=XMd2p l=0.13u w=16u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 20 230 0 1 {name=pXMd2p_D lab=drv}
C {devices/lab_pin.sym} -20 200 0 1 {name=pXMd2p_G lab=d1}
C {devices/lab_pin.sym} 20 170 0 1 {name=pXMd2p_S lab=vdd}
C {devices/lab_pin.sym} 20 200 0 1 {name=pXMd2p_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 200 0 0 {name=XMd2n l=0.13u w=8u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 220 170 0 1 {name=pXMd2n_D lab=drv}
C {devices/lab_pin.sym} 180 200 0 1 {name=pXMd2n_G lab=d1}
C {devices/lab_pin.sym} 220 230 0 1 {name=pXMd2n_S lab=vss}
C {devices/lab_pin.sym} 220 200 0 1 {name=pXMd2n_B lab=vss}
C {sg13g2_pr/rppd.sym} 400 200 0 0 {name=XRt w=0.5u l=46.5u m=1 b=0 body=0 model=rppd}
C {devices/lab_pin.sym} 400 170 0 1 {name=pXRt_P lab=drv}
C {devices/lab_pin.sym} 400 230 0 1 {name=pXRt_M lab=rtm}
C {sg13g2_pr/rsil.sym} 600 200 0 0 {name=XRtc w=0.5u l=37u m=1 b=0 body=0 model=rsil}
C {devices/lab_pin.sym} 600 170 0 1 {name=pXRtc_P lab=rtm}
C {devices/lab_pin.sym} 600 230 0 1 {name=pXRtc_M lab=cap}
C {sg13g2_pr/cap_cmim.sym} 800 200 0 0 {name=XCt w=25.8u l=ctim_l m=1 model=cap_cmim}
C {devices/lab_pin.sym} 800 170 0 1 {name=pXCt_c0 lab=cap}
C {devices/lab_pin.sym} 800 230 0 1 {name=pXCt_c1 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1000 200 0 0 {name=XMo1p l=0.13u w=4u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1020 230 0 1 {name=pXMo1p_D lab=o1}
C {devices/lab_pin.sym} 980 200 0 1 {name=pXMo1p_G lab=q}
C {devices/lab_pin.sym} 1020 170 0 1 {name=pXMo1p_S lab=vdd}
C {devices/lab_pin.sym} 1020 200 0 1 {name=pXMo1p_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 200 0 0 {name=XMo1n l=0.13u w=2u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1220 170 0 1 {name=pXMo1n_D lab=o1}
C {devices/lab_pin.sym} 1180 200 0 1 {name=pXMo1n_G lab=q}
C {devices/lab_pin.sym} 1220 230 0 1 {name=pXMo1n_S lab=vss}
C {devices/lab_pin.sym} 1220 200 0 1 {name=pXMo1n_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1400 200 0 0 {name=XMo2p l=0.13u w=8u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1420 230 0 1 {name=pXMo2p_D lab=out}
C {devices/lab_pin.sym} 1380 200 0 1 {name=pXMo2p_G lab=o1}
C {devices/lab_pin.sym} 1420 170 0 1 {name=pXMo2p_S lab=vdd}
C {devices/lab_pin.sym} 1420 200 0 1 {name=pXMo2p_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 200 0 0 {name=XMo2n l=0.13u w=4u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1620 170 0 1 {name=pXMo2n_D lab=out}
C {devices/lab_pin.sym} 1580 200 0 1 {name=pXMo2n_G lab=o1}
C {devices/lab_pin.sym} 1620 230 0 1 {name=pXMo2n_S lab=vss}
C {devices/lab_pin.sym} 1620 200 0 1 {name=pXMo2n_B lab=vss}
C {devices/ipin.sym} -400 -600 0 0 {name=pvdd lab=vdd}
C {devices/iopin.sym} -200 -600 0 0 {name=pvss lab=vss}
C {devices/opin.sym} 0 -600 0 0 {name=pout lab=out}
C {devices/iopin.sym} 200 -600 0 0 {name=pcap lab=cap}
C {devices/code_shown.sym} -400 -800 0 0 {name=CTIM_DEFAULT only_toplevel=true value=".param ctim_l=25.8u"}
