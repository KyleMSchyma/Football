import json,pandas as pd,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import sys; R=json.load(open(sys.argv[1] if len(sys.argv)>1 else "res.json")); O="./"
B,OR,AQ,YE="#257de0","#f47230","#00b894","#f2a600"; TX="#191919"; T2="#666666"
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#bbbbbb","axes.labelcolor":T2,"xtick.color":T2,"ytick.color":T2,"axes.grid":True,"grid.color":"#eeeeee","figure.dpi":110})
D={k:pd.DataFrame(v["dyn"]) for k,v in R.items()}
# 1 TE curve
fig,ax=plt.subplots(figsize=(9,5))
for k,c,l in [("current",B,"Current (TE +0.5 premium, +1 per first down, 1 TE)"),("proposed",OR,"Proposed (no premium, +0.5 per first down, 2 TE)")]:
    t=D[k][D[k].p=="TE"].sort_values("v",ascending=False).head(36); ax.plot(range(1,len(t)+1),t.v/1000,color=c,lw=2,marker="o",ms=4,label=l)
ax.axvline(12.5,color="#cccccc",ls="--",lw=1); ax.axvline(24.5,color="#cccccc",ls="--",lw=1)
ax.text(12.7,90,"12 teams x 1 TE",color=T2,fontsize=9); ax.text(24.7,90,"12 teams x 2 TE",color=T2,fontsize=9)
ax.set_xlabel("TE rank"); ax.set_ylabel("Dynasty value (thousands, 100k scale)"); ax.set_title("TE dynasty values drop about 20% at every rank",loc="left",color=TX); ax.legend(frameon=False); fig.tight_layout(); fig.savefig(O+"1_te_value_curve.png"); plt.close()
# 2 share by position
sc=[("current","Current"),("tep0","TE premium 0 only"),("fd05","TE 1st down 0.5 only"),("scoring","Both scoring changes"),("te2","2 TE only"),("proposed","Proposed (all 3)")]
rows=[]
for k,l in sc:
    d=D[k][D[k].p!="PICK"]; t=d.v.sum(); rows.append([l]+[100*d[d.p==p].v.sum()/t for p in ["QB","RB","WR","TE"]])
S=pd.DataFrame(rows,columns=["sc","QB","RB","WR","TE"]).set_index("sc")
fig,ax=plt.subplots(figsize=(9,4.6)); left=[0]*len(S)
for p,c in zip(["QB","RB","WR","TE"],[B,AQ,YE,OR]):
    ax.barh(S.index[::-1],S[p][::-1],left=left[::-1] if False else None,color=c,label=p,edgecolor="white",lw=2) if False else None
import numpy as np; lf=np.zeros(len(S))
for p,c in zip(["QB","RB","WR","TE"],[B,AQ,YE,OR]):
    v=S[p].values[::-1]; ax.barh(S.index[::-1],v,left=lf,color=c,label=p,edgecolor="white",lw=2)
    for i,(x,w) in enumerate(zip(lf,v)): ax.text(x+w/2,i,f"{w:.0f}%",ha="center",va="center",color="white" if p in("QB","TE") else TX,fontsize=9)
    lf+=v
ax.set_xlim(0,100); ax.grid(False); ax.set_xlabel("Share of all player dynasty value (%)"); ax.legend(ncol=4,frameon=False,loc="upper center",bbox_to_anchor=(.5,1.13))
ax.set_title("TE share of league value: 16.5% now, 12.6% proposed",loc="left",color=TX,pad=28); fig.tight_layout(); fig.savefig(O+"2_value_share_by_position.png"); plt.close()
# 3 replacement
fig,ax=plt.subplots(figsize=(8,4.3)); x=np.arange(4); P=["QB","RB","WR","TE"]
for j,(k,c,l) in enumerate([("current",B,"Current"),("proposed",OR,"Proposed")]):
    v=[R[k]["rep"][p] for p in P]; n=[R[k]["n"][p] for p in P]; ax.bar(x+(j-.5)*.38,v,.36,color=c,label=l,edgecolor="white",lw=2)
    for xi,vi,ni in zip(x,v,n): ax.text(xi+(j-.5)*.38,vi+.2,f"{vi:.1f}\n({ni} started)",ha="center",fontsize=8.5,color=T2)
ax.set_xticks(x,P); ax.set_ylim(0,19); ax.set_ylabel("Replacement-level PPG"); ax.legend(frameon=False)
ax.set_title("Replacement TE falls from 9.3 to 6.9 PPG; RB/WR lines fall ~0.6",loc="left",color=TX); fig.tight_layout(); fig.savefig(O+"3_replacement_levels.png"); plt.close()
# 4 overall rank of top TEs
c,p=D["current"],D["proposed"]; t=c[c.p=="TE"].sort_values("v",ascending=False).head(12).merge(p[["n","p","r"]],on=["n","p"],suffixes=("_c","_p"))
fig,ax=plt.subplots(figsize=(8,5.2))
for i,r in enumerate(t.itertuples()):
    ax.plot([r.r_c,r.r_p],[i,i],color="#cccccc",lw=2,zorder=1); ax.scatter(r.r_c,i,color=B,s=60,zorder=2,edgecolor="white"); ax.scatter(r.r_p,i,color=OR,s=60,zorder=2,edgecolor="white")
    ax.text(max(r.r_c,r.r_p)+3,i,f"#{r.r_c} -> #{r.r_p}",va="center",fontsize=8.5,color=T2)
ax.set_yticks(range(len(t)),t.n); ax.invert_yaxis(); ax.set_xlabel("Overall dynasty rank (players + 2027 picks)")
ax.scatter([],[],color=B,label="Current");ax.scatter([],[],color=OR,label="Proposed"); ax.legend(frameon=False,loc="upper right"); ax.set_xlim(0,165)
ax.set_title("Top-12 TEs slide down the overall board",loc="left",color=TX); fig.tight_layout(); fig.savefig(O+"4_te_overall_rank.png"); plt.close()
# 6 picks
fig,ax=plt.subplots(figsize=(9,4.3))
for k,cc,l in [("current",B,"Current"),("proposed",OR,"Proposed")]:
    pk=D[k][D[k].p=="PICK"].head(48); ax.plot(range(1,49),pk.v/1000,color=cc,lw=2,label=l)
for s in [12.5,24.5,36.5]: ax.axvline(s,color="#dddddd",lw=1)
ax.set_xticks([1,12,13,24,25,36,37,48],["1.01","1.12","2.01","2.12","3.01","3.12","4.01","4.12"]); ax.set_ylabel("Value (thousands)"); ax.legend(frameon=False)
ax.set_title("2027 rookie picks: small change; 1.01 up ~11%, late 1sts/early 2nds down",loc="left",color=TX); fig.tight_layout(); fig.savefig(O+"6_rookie_pick_values.png"); plt.close()
print(S.round(1))
