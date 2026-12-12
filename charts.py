import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

INK="#1f2937"; BLUE="#2563eb"; GREEN="#16a34a"; ORANGE="#ea580c"; GREY="#6b7280"; PURPLE="#7c3aed"; BG="#ffffff"
plt.rcParams["font.family"]="DejaVu Sans"

def box(ax,x,y,w,h,text,fc,ec,fs=15,tc=INK,weight="bold"):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.02,rounding_size=0.15",fc=fc,ec=ec,lw=2.5))
    ax.text(x+w/2,y+h/2,text,ha="center",va="center",fontsize=fs,color=tc,fontweight=weight,linespacing=1.4)

def arrow(ax,p,q,color=INK,style="-|>",ls="-",rad=0.0,lw=2.5):
    ax.add_patch(FancyArrowPatch(p,q,arrowstyle=style,mutation_scale=22,color=color,lw=lw,linestyle=ls,connectionstyle=f"arc3,rad={rad}"))

# 1. Architecture
fig,ax=plt.subplots(figsize=(14,8),dpi=170); ax.set_xlim(0,14); ax.set_ylim(0,8); ax.axis("off"); fig.patch.set_facecolor(BG)
ax.text(7,7.5,"One agent, two sessions, two stores",ha="center",fontsize=22,fontweight="bold",color=INK)
box(ax,0.5,4.6,3.6,1.8,"Session 1\n\"I use metric units.\nParis code is ZX721.\"","#eff6ff",BLUE,13)
box(ax,9.9,4.6,3.6,1.8,"Session 2 (brand new)\n\"Which units do I use?\nWhat is my Paris code?\"","#eff6ff",BLUE,13)
box(ax,5.0,5.0,4.0,1.4,"gpt-6.3-astra agent\ntools: memory + history","#f3f4f6",INK,14)
box(ax,2.4,1.0,4.2,2.2,"memory store\neditable notes\npreferences.md, rev 1, 2, 3","#fff7ed",ORANGE,13)
box(ax,7.6,1.0,4.2,2.2,"history store\nsearchable messages\nfrom attached sessions","#f5f3ff",PURPLE,13)
arrow(ax,(4.1,5.5),(5.0,5.6)); arrow(ax,(9.9,5.5),(9.0,5.6))
arrow(ax,(5.4,5.0),(4.9,3.2),ORANGE); arrow(ax,(5.7,3.2),(6.2,5.0),ORANGE,ls="--")
arrow(ax,(8.2,3.2),(7.9,5.0),PURPLE,ls="--")
ax.text(0.4,3.4,"solid arrow: agent writes a note\ndashed arrow: agent reads or searches",fontsize=12,color=GREY)
ax.text(7,0.35,"The agent calls notes.write_file, notes.search, notes.read_file and history.search as tools. Nothing is replayed from the old chat.",ha="center",fontsize=11.5,color=GREY)
fig.savefig("images/01-architecture.png",bbox_inches="tight",facecolor=BG); plt.close(fig)

# 2. Latency chart
r=json.load(open("results.json"))
rows=[("No store: ask","A2_baseline_ask",GREY),("Memory: save a note","B1_mem_tell",ORANGE),("Memory: read it back","B2_mem_ask_new_session",ORANGE),
("History: find Paris code","C2_hist_ask_new_session",PURPLE),("Memory: note edited by app","D1_mem_after_edit",ORANGE),("Memory: agent updates note","E1_agent_update",ORANGE),
("Both stores: two answers","F3_both_ask_units_and_paris",BLUE),("Both stores: Tokyo (not saved)","F2_both_ask_tokyo","#dc2626")]
fig,ax=plt.subplots(figsize=(14,7.5),dpi=170); fig.patch.set_facecolor(BG)
labels=[x[0] for x in rows]; vals=[r[x[1]]["wall_secs"] for x in rows]; calls=[len(r[x[1]]["tool_calls"]) for x in rows]; cols=[x[2] for x in rows]
y=list(range(len(rows)))[::-1]
ax.barh(y,vals,color=cols,height=0.62)
for yi,v,c in zip(y,vals,calls):
    ax.text(v+0.25,yi,f"{v:.1f} s, {c} tool call{'s' if c!=1 else ''}",va="center",fontsize=13,color=INK)
ax.set_yticks(y); ax.set_yticklabels(labels,fontsize=13)
ax.set_xlim(0,max(vals)+6); ax.set_xlabel("Wall clock seconds for one turn (single run, new session each time)",fontsize=12,color=GREY)
ax.set_title("What each memory feature cost in time",fontsize=20,fontweight="bold",color=INK,pad=14)
for s in ["top","right"]: ax.spines[s].set_visible(False)
ax.tick_params(axis="x",labelsize=11)
fig.savefig("images/02-latency.png",bbox_inches="tight",facecolor=BG); plt.close(fig)

# 3. Note revision timeline
fig,ax=plt.subplots(figsize=(14,5.2),dpi=170); ax.set_xlim(0,14); ax.set_ylim(0.2,6.5); ax.axis("off"); fig.patch.set_facecolor(BG)
ax.text(7,5.9,"Life of one note: preferences.md",ha="center",fontsize=22,fontweight="bold",color=INK)
ax.plot([0.8,13.2],[3.6,3.6],color=GREY,lw=3)
pts=[(2.2,"rev 1","Agent saves it\nmetric, Celsius, Neovim",ORANGE),(5.8,"rev 2","My code edits it\nexpected_revision=1\nadds Fahrenheit for weather",BLUE),(9.0,"409","A stale write\nstill using revision 1\nis rejected",  "#dc2626"),(12.2,"rev 3","Agent rewrites it\nVS Code with Vim keys",ORANGE)]
for x,tag,txt,c in pts:
    ax.add_patch(plt.Circle((x,3.6),0.42,color=c,zorder=3))
    ax.text(x,3.6,tag,ha="center",va="center",color="white",fontsize=13,fontweight="bold",zorder=4)
    ax.text(x,2.8,txt,ha="center",va="top",fontsize=13,color=INK,linespacing=1.5)
ax.text(7,0.7,"Every write must carry the revision it read. A mismatch returns 409 instead of silently overwriting.",ha="center",fontsize=12.5,color=GREY)
fig.savefig("images/03-note-revisions.png",bbox_inches="tight",facecolor=BG); plt.close(fig)
