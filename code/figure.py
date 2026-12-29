"""Plots of the two channel comparisons. No Monte Carlo data are used here."""
from verify import W,V,C,profile,weighted_cells
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
colors=['#00655d','#ae4324','#56647d']
fig,axes=plt.subplots(1,2,figsize=(9,3.0))
fig.subplots_adjust(left=.068,right=.97,top=.845,bottom=.232,wspace=.235)
for ax in axes:
    ax.grid(axis='y',color='#e2e7ed',linewidth=.8)
    ax.tick_params(axis='both',length=0,labelsize=9,pad=5,colors='#3e5061')
    for sp in ax.spines.values():sp.set_visible(False)
x=np.linspace(0,7,401)
ax=axes[0]
ax.set_title('A    Critical budget coefficient',loc='left',fontsize=11,color='#182837',pad=8,weight='bold')
for k,ch in enumerate([W,V,C]):
    j,s,_=profile(ch)
    y=np.maximum(1/s,2*(1-j*x))
    ax.plot(x,y,color=colors[k],lw=2 if k<2 else 1.6,ls=['-','--','-.'][k])
    ax.text(7.15,y[-1],['W','V','C'][k],va='center',weight='bold',color=colors[k],fontsize=9.8)
ax.set_xlim(-.1,7.9)
ax.set_ylim(1.27,2.02)
ax.set_xticks([0,2,4,6]);ax.set_yticks([1.3,1.5,1.7,1.9])
ax.axhline(1.4,color='#6f7881',lw=.9,ls=':')
ax.text(.12,1.415,'Budget 1.4',fontsize=8.5,color='#4b5e6e')
ax.set_xlabel(r'Warning coefficient $\ell$',labelpad=5,fontsize=10)
ax=axes[1]
t=np.unique(np.r_[np.linspace(0,1,601),[1/13,9/17,3/7,1/5,1/2]])
def hinge(ch):
    return sum(np.maximum(t*float(a+b)-float(b),0) for a,b in weighted_cells(ch))
delta=hinge(W)-hinge(V)
ax.set_title('B    Difference in expected payoffs',loc='left',fontsize=11,color='#182837',pad=8,weight='bold')
ax.axhline(0,color='#475967',lw=.7)
for k,mask in enumerate([delta>=-1e-12,delta<=1e-12]):
    ax.fill_between(t,0,delta,where=mask,interpolate=True,alpha=.13,color=colors[k])
    ax.plot(t,np.where(mask,delta,np.nan),lw=2,color=colors[k])
ax.set_xlim(0,1)
ax.set_ylim(-.044,.049);ax.set_yticks([-.04,-.02,0,.02,.04])
ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
ax.set_xlabel(r'Posterior cutoff $u$',labelpad=5,fontsize=10)
ax.text(.615,.037,'W better',color=colors[0],weight='bold',fontsize=9)
ax.text(.16,-.036,'V better',color=colors[1],weight='bold',fontsize=9)
fig.savefig('comparisons.png',dpi=300)
