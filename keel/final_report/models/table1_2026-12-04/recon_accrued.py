from datetime import date
# WInS transaction history (pasted 1 Dec 2026): qty, price per $1,000 face, net amount (excl. $10 commission)
B=[('912810PT9 4.750% 15-Feb-2037',4.75,20,960.18963,19336.53,date(2026,8,15),date(2027,2,15),date(2026,8,15)),
   ('912810PX0 4.500% 15-May-2038',4.50,20,930.76285,18741.01,date(2026,5,15),date(2026,11,15),date(2026,8,15)),
   ('912810QD3 4.375% 15-Nov-2039',4.375,18,900.05290,16507.32,date(2026,5,15),date(2026,11,15),date(2026,5,16)),
   ('912810QL5 4.250% 15-Nov-2040',4.25,18,877.24008,16090.03,date(2026,5,15),date(2026,11,15),date(2026,5,15)),
   ('912810QT8 3.125% 15-Nov-2041',3.125,20,749.54956,15235.86,date(2026,5,15),date(2026,11,15),date(2026,5,15))]
T=dict(principal=0,charged=0,wins=0,std=0,a=0,b=0,c=0)
print('bond | principal | charged | WInS rule (act/365 to 5 Oct from WInS date) | std act/act to 8 Oct settle')
for n,c,q,p,amt,l,nx,wl in B:
    face=q*1000; prin=face*p/1000; ch=amt-prin
    wins=face*c/100*(date(2026,10,5)-wl).days/365
    std=face*c/100/2*(date(2026,10,8)-l).days/(nx-l).days
    # step decomposition: wins -> fix coupon date (act/365, 5 Oct) -> fix day count (act/act, 5 Oct) -> fix date to 8 Oct
    s1=face*c/100*(date(2026,10,5)-l).days/365
    s2=face*c/100/2*(date(2026,10,5)-l).days/(nx-l).days
    T['principal']+=prin;T['charged']+=ch;T['wins']+=wins;T['std']+=std;T['a']+=s1-wins;T['b']+=s2-s1;T['c']+=std-s2
    print(f'{n} | {prin:,.4f} | {ch:.4f} | {wins:.4f} (days {(date(2026,10,5)-wl).days}) | {std:.2f}  diff {std-ch:.2f}')
for k,v in T.items(): print(k, round(v,4))
etf=[('IBTM',4503,21.65),('IBTO',1024,22.86),('IBTP',927,23.90),('IBTQ',894,23.46),('IBTR',853,23.24),('VT',167,158.83)]
e=sum(q*p for _,q,p in etf); print('ETF principal',round(e,2))
bonds_amt=sum(b[4] for b in B); print('bond net amounts',round(bonds_amt,2))
print('cash = 300000 - ETFs - bond amounts - 200 =', round(300000-e-bonds_amt-200,2))
print('cash after Nov income: +', round(393.75+382.50+312.50+334.33+75.64+87.33+75.68+63.17,2), '=', round(3513.79+393.75+382.50+312.50+334.33+75.64+87.33+75.68+63.17,2))
# 23 Oct WInS accrued 1,285.99 check with WInS rule: to 22 Oct?
for d in [21,22,23]:
    print('WInS rule to',d,'Oct:', round(sum(q*1000*c/100*(date(2026,10,d)-wl).days/365 for n,c,q,p,amt,l,nx,wl in B),2))
