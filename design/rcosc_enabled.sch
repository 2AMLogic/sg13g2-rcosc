v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {rcosc_bias.sym} 0 -250 0 0 {name=XB}
C {devices/lab_pin.sym} -100 -290 0 1 {name=pXB_vdd lab=vdd}
C {devices/lab_pin.sym} -100 -210 0 1 {name=pXB_vss lab=vss}
C {devices/lab_pin.sym} -100 -250 0 1 {name=pXB_en lab=en}
C {devices/lab_pin.sym} 100 -310 0 1 {name=pXB_eni lab=eni}
C {devices/lab_pin.sym} 100 -270 0 1 {name=pXB_enb lab=enb}
C {devices/lab_pin.sym} 100 -230 0 1 {name=pXB_pbias lab=pbias}
C {devices/lab_pin.sym} 100 -190 0 1 {name=pXB_nbias lab=nbias}
C {rcosc_cmp_n_en.sym} 400 -250 0 0 {name=XCH}
C {devices/lab_pin.sym} 300 -310 0 1 {name=pXCH_vdd lab=vdd}
C {devices/lab_pin.sym} 300 -270 0 1 {name=pXCH_vss lab=vss}
C {devices/lab_pin.sym} 300 -230 0 1 {name=pXCH_in lab=cap}
C {devices/lab_pin.sym} 300 -190 0 1 {name=pXCH_ref lab=vh}
C {devices/lab_pin.sym} 500 -190 0 1 {name=pXCH_nb lab=nbias}
C {devices/lab_pin.sym} 500 -270 0 1 {name=pXCH_out lab=oh}
C {devices/lab_pin.sym} 500 -230 0 1 {name=pXCH_eni lab=eni}
C {rcosc_cmp_p_en.sym} 800 -250 0 0 {name=XCL}
C {devices/lab_pin.sym} 700 -310 0 1 {name=pXCL_vdd lab=vdd}
C {devices/lab_pin.sym} 700 -270 0 1 {name=pXCL_vss lab=vss}
C {devices/lab_pin.sym} 700 -230 0 1 {name=pXCL_in lab=cap}
C {devices/lab_pin.sym} 700 -190 0 1 {name=pXCL_ref lab=vl}
C {devices/lab_pin.sym} 900 -190 0 1 {name=pXCL_nbp lab=pbias}
C {devices/lab_pin.sym} 900 -270 0 1 {name=pXCL_out lab=ol}
C {devices/lab_pin.sym} 900 -230 0 1 {name=pXCL_eni lab=eni}
C {devices/lab_pin.sym} 900 -310 0 1 {name=pXCL_enb lab=enb}
C {sg13g2_pr/rhigh.sym} 0 0 0 0 {name=XR1 w=0.5u l=88u m=1 b=0 body=0 model=rhigh}
C {devices/lab_pin.sym} 0 -30 0 1 {name=pXR1_P lab=vdd}
C {devices/lab_pin.sym} 0 30 0 1 {name=pXR1_M lab=vh}
C {sg13g2_pr/rhigh.sym} 200 0 0 0 {name=XR2 w=0.5u l=88u m=1 b=0 body=0 model=rhigh}
C {devices/lab_pin.sym} 200 -30 0 1 {name=pXR2_P lab=vh}
C {devices/lab_pin.sym} 200 30 0 1 {name=pXR2_M lab=vl}
C {sg13g2_pr/rhigh.sym} 400 0 0 0 {name=XR3 w=0.5u l=88u m=1 b=0 body=0 model=rhigh}
C {devices/lab_pin.sym} 400 -30 0 1 {name=pXR3_P lab=vl}
C {devices/lab_pin.sym} 400 30 0 1 {name=pXR3_M lab=vbot}
C {sg13g2_pr/cap_cmim.sym} 600 0 0 0 {name=XCdh w=4u l=4u m=1 model=cap_cmim}
C {devices/lab_pin.sym} 600 -30 0 1 {name=pXCdh_c0 lab=vh}
C {devices/lab_pin.sym} 600 30 0 1 {name=pXCdh_c1 lab=vss}
C {sg13g2_pr/cap_cmim.sym} 800 0 0 0 {name=XCdl w=4u l=4u m=1 model=cap_cmim}
C {devices/lab_pin.sym} 800 -30 0 1 {name=pXCdl_c0 lab=vl}
C {devices/lab_pin.sym} 800 30 0 1 {name=pXCdl_c1 lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 0 0 0 {name=XMfoot l=0.13u w=8u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1020 -30 0 1 {name=pXMfoot_D lab=vbot}
C {devices/lab_pin.sym} 980 0 0 1 {name=pXMfoot_G lab=eni}
C {devices/lab_pin.sym} 1020 30 0 1 {name=pXMfoot_S lab=vss}
C {devices/lab_pin.sym} 1020 0 0 1 {name=pXMfoot_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1200 0 0 0 {name=XMoff_vbot l=0.13u w=1u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1220 30 0 1 {name=pXMoff_vbot_D lab=vbot}
C {devices/lab_pin.sym} 1180 0 0 1 {name=pXMoff_vbot_G lab=eni}
C {devices/lab_pin.sym} 1220 -30 0 1 {name=pXMoff_vbot_S lab=vdd}
C {devices/lab_pin.sym} 1220 0 0 1 {name=pXMoff_vbot_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1400 0 0 0 {name=XMoff_vl l=0.13u w=1u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1420 30 0 1 {name=pXMoff_vl_D lab=vl}
C {devices/lab_pin.sym} 1380 0 0 1 {name=pXMoff_vl_G lab=eni}
C {devices/lab_pin.sym} 1420 -30 0 1 {name=pXMoff_vl_S lab=vdd}
C {devices/lab_pin.sym} 1420 0 0 1 {name=pXMoff_vl_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1600 0 0 0 {name=XMoff_vh l=0.13u w=1u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1620 30 0 1 {name=pXMoff_vh_D lab=vh}
C {devices/lab_pin.sym} 1580 0 0 1 {name=pXMoff_vh_G lab=eni}
C {devices/lab_pin.sym} 1620 -30 0 1 {name=pXMoff_vh_S lab=vdd}
C {devices/lab_pin.sym} 1620 0 0 1 {name=pXMoff_vh_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 1800 0 0 0 {name=XMq1 l=0.13u w=2u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1820 30 0 1 {name=pXMq1_D lab=q}
C {devices/lab_pin.sym} 1780 0 0 1 {name=pXMq1_G lab=ol}
C {devices/lab_pin.sym} 1820 -30 0 1 {name=pXMq1_S lab=vdd}
C {devices/lab_pin.sym} 1820 0 0 1 {name=pXMq1_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 0 200 0 0 {name=XMq2 l=0.13u w=2u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 20 230 0 1 {name=pXMq2_D lab=q}
C {devices/lab_pin.sym} -20 200 0 1 {name=pXMq2_G lab=qb}
C {devices/lab_pin.sym} 20 170 0 1 {name=pXMq2_S lab=vdd}
C {devices/lab_pin.sym} 20 200 0 1 {name=pXMq2_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 200 200 0 0 {name=XMq3 l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 220 170 0 1 {name=pXMq3_D lab=q}
C {devices/lab_pin.sym} 180 200 0 1 {name=pXMq3_G lab=ol}
C {devices/lab_pin.sym} 220 230 0 1 {name=pXMq3_S lab=n1}
C {devices/lab_pin.sym} 220 200 0 1 {name=pXMq3_B lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 400 200 0 0 {name=XMq4 l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 420 170 0 1 {name=pXMq4_D lab=n1}
C {devices/lab_pin.sym} 380 200 0 1 {name=pXMq4_G lab=qb}
C {devices/lab_pin.sym} 420 230 0 1 {name=pXMq4_S lab=vss}
C {devices/lab_pin.sym} 420 200 0 1 {name=pXMq4_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 600 200 0 0 {name=XMq5 l=0.13u w=2u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 620 230 0 1 {name=pXMq5_D lab=qb}
C {devices/lab_pin.sym} 580 200 0 1 {name=pXMq5_G lab=oh}
C {devices/lab_pin.sym} 620 170 0 1 {name=pXMq5_S lab=vdd}
C {devices/lab_pin.sym} 620 200 0 1 {name=pXMq5_B lab=vdd}
C {sg13g2_pr/sg13_lv_pmos.sym} 800 200 0 0 {name=XMq6 l=0.13u w=2u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 820 230 0 1 {name=pXMq6_D lab=qb}
C {devices/lab_pin.sym} 780 200 0 1 {name=pXMq6_G lab=q}
C {devices/lab_pin.sym} 820 170 0 1 {name=pXMq6_S lab=vdd}
C {devices/lab_pin.sym} 820 200 0 1 {name=pXMq6_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1000 200 0 0 {name=XMq7 l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1020 170 0 1 {name=pXMq7_D lab=qb}
C {devices/lab_pin.sym} 980 200 0 1 {name=pXMq7_G lab=oh}
C {devices/lab_pin.sym} 1020 230 0 1 {name=pXMq7_S lab=n2}
C {devices/lab_pin.sym} 1020 200 0 1 {name=pXMq7_B lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 200 0 0 {name=XMq8 l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1220 170 0 1 {name=pXMq8_D lab=n2}
C {devices/lab_pin.sym} 1180 200 0 1 {name=pXMq8_G lab=q}
C {devices/lab_pin.sym} 1220 230 0 1 {name=pXMq8_S lab=vss}
C {devices/lab_pin.sym} 1220 200 0 1 {name=pXMq8_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1400 200 0 0 {name=XMd1p l=0.13u w=2u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1420 230 0 1 {name=pXMd1p_D lab=d1}
C {devices/lab_pin.sym} 1380 200 0 1 {name=pXMd1p_G lab=q}
C {devices/lab_pin.sym} 1420 170 0 1 {name=pXMd1p_S lab=vdd}
C {devices/lab_pin.sym} 1420 200 0 1 {name=pXMd1p_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 200 0 0 {name=XMd1n l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1620 170 0 1 {name=pXMd1n_D lab=d1}
C {devices/lab_pin.sym} 1580 200 0 1 {name=pXMd1n_G lab=q}
C {devices/lab_pin.sym} 1620 230 0 1 {name=pXMd1n_S lab=vss}
C {devices/lab_pin.sym} 1620 200 0 1 {name=pXMd1n_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1800 200 0 0 {name=XMd2p l=0.13u w=16u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1820 230 0 1 {name=pXMd2p_D lab=drv}
C {devices/lab_pin.sym} 1780 200 0 1 {name=pXMd2p_G lab=d1}
C {devices/lab_pin.sym} 1820 170 0 1 {name=pXMd2p_S lab=vdd}
C {devices/lab_pin.sym} 1820 200 0 1 {name=pXMd2p_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 0 400 0 0 {name=XMd2n l=0.13u w=8u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 20 370 0 1 {name=pXMd2n_D lab=drv}
C {devices/lab_pin.sym} -20 400 0 1 {name=pXMd2n_G lab=d1}
C {devices/lab_pin.sym} 20 430 0 1 {name=pXMd2n_S lab=vss}
C {devices/lab_pin.sym} 20 400 0 1 {name=pXMd2n_B lab=vss}
C {sg13g2_pr/rppd.sym} 200 400 0 0 {name=XRt w=0.5u l=60u m=1 b=0 body=0 model=rppd}
C {devices/lab_pin.sym} 200 370 0 1 {name=pXRt_P lab=drv}
C {devices/lab_pin.sym} 200 430 0 1 {name=pXRt_M lab=cap}
C {sg13g2_pr/cap_cmim.sym} 400 400 0 0 {name=XCt w=25.8u l=25.8u m=1 model=cap_cmim}
C {devices/lab_pin.sym} 400 370 0 1 {name=pXCt_c0 lab=cap}
C {devices/lab_pin.sym} 400 430 0 1 {name=pXCt_c1 lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 600 400 0 0 {name=XMo1p l=0.13u w=4u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 620 430 0 1 {name=pXMo1p_D lab=o1}
C {devices/lab_pin.sym} 580 400 0 1 {name=pXMo1p_G lab=q}
C {devices/lab_pin.sym} 620 370 0 1 {name=pXMo1p_S lab=vdd}
C {devices/lab_pin.sym} 620 400 0 1 {name=pXMo1p_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 800 400 0 0 {name=XMo1n l=0.13u w=2u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 820 370 0 1 {name=pXMo1n_D lab=o1}
C {devices/lab_pin.sym} 780 400 0 1 {name=pXMo1n_G lab=q}
C {devices/lab_pin.sym} 820 430 0 1 {name=pXMo1n_S lab=vss}
C {devices/lab_pin.sym} 820 400 0 1 {name=pXMo1n_B lab=vss}
C {sg13g2_pr/sg13_lv_pmos.sym} 1000 400 0 0 {name=XMo2p l=0.13u w=8u ng=1 m=1 model=sg13_lv_pmos}
C {devices/lab_pin.sym} 1020 430 0 1 {name=pXMo2p_D lab=out}
C {devices/lab_pin.sym} 980 400 0 1 {name=pXMo2p_G lab=o1}
C {devices/lab_pin.sym} 1020 370 0 1 {name=pXMo2p_S lab=vdd}
C {devices/lab_pin.sym} 1020 400 0 1 {name=pXMo2p_B lab=vdd}
C {sg13g2_pr/sg13_lv_nmos.sym} 1200 400 0 0 {name=XMo2n l=0.13u w=4u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1220 370 0 1 {name=pXMo2n_D lab=out}
C {devices/lab_pin.sym} 1180 400 0 1 {name=pXMo2n_G lab=o1}
C {devices/lab_pin.sym} 1220 430 0 1 {name=pXMo2n_S lab=vss}
C {devices/lab_pin.sym} 1220 400 0 1 {name=pXMo2n_B lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1400 400 0 0 {name=XMoff_cap l=0.13u w=4u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1420 370 0 1 {name=pXMoff_cap_D lab=cap}
C {devices/lab_pin.sym} 1380 400 0 1 {name=pXMoff_cap_G lab=enb}
C {devices/lab_pin.sym} 1420 430 0 1 {name=pXMoff_cap_S lab=vss}
C {devices/lab_pin.sym} 1420 400 0 1 {name=pXMoff_cap_B lab=vss}
C {sg13g2_pr/sg13_lv_nmos.sym} 1600 400 0 0 {name=XMoff_n2 l=0.13u w=1u ng=1 m=1 model=sg13_lv_nmos}
C {devices/lab_pin.sym} 1620 370 0 1 {name=pXMoff_n2_D lab=n2}
C {devices/lab_pin.sym} 1580 400 0 1 {name=pXMoff_n2_G lab=enb}
C {devices/lab_pin.sym} 1620 430 0 1 {name=pXMoff_n2_S lab=vss}
C {devices/lab_pin.sym} 1620 400 0 1 {name=pXMoff_n2_B lab=vss}
C {devices/ipin.sym} 0 -600 0 0 {name=pvdd lab=vdd}
C {devices/iopin.sym} 200 -600 0 0 {name=pvss lab=vss}
C {devices/ipin.sym} 400 -600 0 0 {name=pen lab=en}
C {devices/opin.sym} 600 -600 0 0 {name=pout lab=out}
C {devices/iopin.sym} 800 -600 0 0 {name=pcap lab=cap}
