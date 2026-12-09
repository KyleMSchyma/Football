import json,sys,pandas as pd,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R=json.load(open(sys.argv[1])); O=sys.argv[2]
B,OR,AQ,YE="#257de0","#f47230","#00b894","#f2a600"; TX="#191919"; T2="#666666"
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#bbbbbb","xtick.color":T2,"ytick.color":T2,"axes.labelcolor":T2,"axes.grid":True,"grid.color":"#eeeeee"})
lab={"current":"Now (TE +0.5 premium, +1 first down)","fd05":"Keep premium, TE first down +0.5","fd025":"Keep premium, TE first down +0.25","proposed":"Earlier idea: no premium, +0.5, 2 TE"}
fig,ax=plt.subplots(figsize=(9,5.2))
for (k,l),c in zip(lab.items(),[B,AQ,YE,OR]):
    d=pd.DataFrame(R[k]["dyn"]); te=d[d.p=="TE"].sort_values("v",ascending=False).v.values; wr=d[d.p=="WR"].sort_values("v",ascending=False).v.values
    ax.plot(range(1,19),[(wr>=v).sum()+0.5 for v in te[:18]],color=c,lw=2,marker="o",ms=4,label=l)
x=np.arange(1,19); ax.plot(x,3*x,color="#999999",ls="--",lw=1.5,label="Balanced yardstick: TE n = WR 3n (1 TE slot vs 3 WR slots)")
ax.set_xticks(range(1,19)); ax.set_xlabel("TE rank"); ax.set_ylabel("WR rank with the same dynasty value"); ax.set_ylim(0,60); ax.legend(frameon=False,fontsize=9,loc="upper left")
ax.set_title("Below the dashed line = TEs overpowered; on it = balanced",loc="left",color=TX); fig.tight_layout(); fig.savefig(O+"8_te_vs_wr_balance.png",dpi=110)
