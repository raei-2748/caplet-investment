from decimal import Decimal as D, ROUND_HALF_UP
rows=[('IBTM','iShares iBonds Dec 2032 Term Treasury ETF','ETF',D('97489.95')),
('IBTO','iShares iBonds Dec 2033 Term Treasury ETF','ETF',D('23408.64')),
('IBTP','iShares iBonds Dec 2034 Term Treasury ETF','ETF',D('22155.30')),
('IBTQ','iShares iBonds Dec 2035 Term Treasury ETF','ETF',D('20973.24')),
('IBTR','iShares iBonds Dec 2036 Term Treasury ETF','ETF',D('19823.72')),
('912810PT9','T-Bond 4.750% 15-Feb-2037','Treasury Bond',D('19336.53')),
('912810PX0','T-Bond 4.500% 15-May-2038','Treasury Bond',D('18741.01')),
('912810QD3','T-Bond 4.375% 15-Nov-2039','Treasury Bond',D('16507.32')),
('912810QL5','T-Bond 4.250% 15-Nov-2040','Treasury Bond',D('16090.03')),
('912810QT8','T-Bond 3.125% 15-Nov-2041','Treasury Bond',D('15235.86')),
('VT','Vanguard Total World Stock ETF','ETF',D('26524.61')),]
out=[]
for t,n,a,amt in rows:
    c=D(10) if a=='Treasury Bond' else D(25)
    out.append([t,n,a,amt+c])
out.append(['N/A','Cash','Cash',D('3513.79')])
tot=sum(r[3] for r in out); print('total',tot)
# largest remainder to 2dp
raw=[r[3]/tot*10000 for r in out]; fl=[int(x) for x in raw]; left=10000-sum(fl)
order=sorted(range(len(raw)),key=lambda i:raw[i]-fl[i],reverse=True)
for i in order[:left]: fl[i]+=1
for r,f,x in zip(out,fl,raw): print(f'{r[0]} | {r[1]} | {r[2]} | ${r[3]:,.2f} | {f/100:.2f}% (raw {x/100:.4f})')
tre=sum(r[3] for r in out[:10]); print('Treasuries',tre, sum(fl[:10])/100, 'raw',tre/tot*100)
print('iBond ETFs',sum(r[3] for r in out[:5]),sum(fl[:5])/100,' bonds',sum(r[3] for r in out[5:10]),sum(fl[5:10])/100)
