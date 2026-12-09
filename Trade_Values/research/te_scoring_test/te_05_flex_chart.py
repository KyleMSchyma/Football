import json,sys,pandas as pd,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=pd.read_csv(sys.argv[1]); O=sys.argv[2]
B,OR,AQ,YE="#257de0","#f47230","#00b894","#f2a600"; TX="#191919"; T2="#666666"
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#bbbbbb","xtick.color":T2,"ytick.color":T2,"axes.labelcolor":T2})
lab={"current":"Now: 2 FLEX","s1_1flex_1wrf":"1 FLEX + 1 RB/WR flex","s2_1flex_2wrf":"1 FLEX + 2 RB/WR flex","s3_2flex_1wrf":"2 FLEX + 1 RB/WR flex"}
S=S.set_index("sc").loc[list(lab)]; fig,ax=plt.subplots(figsize=(9,3.8)); lf=np.zeros(len(S)); y=[lab[i] for i in S.index][::-1]
for p,c in zip(["QB","RB","WR","TE"],[B,AQ,YE,OR]):
    v=S["sh_"+p].values[::-1]; ax.barh(y,v,left=lf,color=c,label=p,edgecolor="white",lw=2)
    for i,(x,w) in enumerate(zip(lf,v)): ax.text(x+w/2,i,f"{w:.1f}%",ha="center",va="center",color="white" if p in("QB","TE") else TX,fontsize=9)
    lf+=v
ax.set_xlim(0,100); ax.set_xlabel("Share of all player dynasty value (%)"); ax.legend(ncol=4,frameon=False,loc="upper center",bbox_to_anchor=(.5,1.16))
ax.set_title("Flex changes barely move TE value (current TE scoring kept)",loc="left",color=TX,pad=30); fig.tight_layout(); fig.savefig(O+"7_flex_share_by_position.png",dpi=110)
