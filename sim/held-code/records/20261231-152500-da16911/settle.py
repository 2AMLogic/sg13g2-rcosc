import sys,re,subprocess
src=open(sys.argv[1]).read()
src=re.sub(r'^tran .*$','tran 0.1n 14u 0 0.1n',src,flags=re.M)
v=float(re.search(r'^Vdd vdd 0 (\S+)',src,re.M)[1])
extra=''.join(f"meas tran rise{i} WHEN v(out)={v/2:g} rise={i}\n" for i in (60,80,180,200))
src=src.replace('quit\n',extra+'quit\n')
open('settle.spice','w').write(src)
o=subprocess.run(['ngspice','-b','settle.spice'],capture_output=True,text=True,timeout=550).stdout
g={i:float(re.search(rf'^rise{i}\s*=\s*(\S+)',o,re.M)[1]) for i in (10,30,60,80,180,200)}
print(sys.argv[1].split('/')[-1], ' '.join(f"f[{a},{b}]={20/(g[b]-g[a])/1e6:.4f}" for a,b in ((10,30),(60,80),(180,200))))
