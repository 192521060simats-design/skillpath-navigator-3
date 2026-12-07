import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import date, datetime
import json

APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="SkillPath Navigator | Career Intelligence",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- Design system --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --ink:#f8f1ff; --muted:#b9a9c9; --panel:#171526; --panel2:#211b31; --line:rgba(232,190,255,.16); }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background: radial-gradient(ellipse at 8% 0%, rgba(255,104,145,.18) 0%, transparent 30%), radial-gradient(ellipse at 92% 4%, rgba(255,178,74,.14) 0%, transparent 28%), radial-gradient(ellipse at 65% 100%, rgba(91,220,164,.10) 0%, transparent 32%), #100d1b; color:var(--ink); }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#191426,#100d1b); border-right:1px solid var(--line); }
[data-testid="stSidebar"] * { color:#dce7ff; }
h1,h2,h3 { font-family:'Space Grotesk',sans-serif !important; letter-spacing:-.03em; }
h1 { font-size:2.25rem !important; }
p,li { color:#c4d0e7; }
.hero { padding:1.6rem 1.8rem; border:1px solid rgba(255,160,190,.24); border-radius:24px;
background:linear-gradient(115deg,rgba(114,36,79,.62),rgba(36,24,52,.84)),radial-gradient(circle at 85% 10%,rgba(255,166,74,.34),transparent 35%),radial-gradient(circle at 12% 95%,rgba(67,214,159,.20),transparent 34%);
box-shadow:0 18px 55px rgba(0,0,0,.22); margin-bottom:1.2rem; }
.hero-tag { display:inline-block; padding:.35rem .7rem; border-radius:99px; background:rgba(108,232,167,.12); border:1px solid rgba(108,232,167,.3); color:#82f0b6; font-size:.75rem; font-weight:700; letter-spacing:.1em; }
.hero h1 { margin:.7rem 0 .35rem; color:#fff; }
.hero p { margin:0; color:#c7d7f4; font-size:1.02rem; }
.metric { background:linear-gradient(145deg,rgba(42,28,51,.96),rgba(22,17,34,.96)); border:1px solid var(--line); border-radius:18px; padding:1.1rem 1.2rem; min-height:120px; }
.metric-label { color:#9eafd0; font-size:.82rem; font-weight:600; }
.metric-value { font-family:'Space Grotesk'; font-size:2rem; color:#fff; font-weight:700; margin:.25rem 0; }
.metric-foot { font-size:.78rem; color:#8cf0b8; }
.panel { background:rgba(17,27,49,.82); border:1px solid var(--line); border-radius:18px; padding:1.2rem 1.3rem; }
.small-muted { color:#9baac8; font-size:.85rem; }
.pill { display:inline-block; padding:.25rem .6rem; border-radius:99px; background:rgba(104,140,255,.14); color:#a9c0ff; border:1px solid rgba(104,140,255,.25); font-size:.75rem; }
div[data-testid="stButton"] button { border-radius:12px; font-weight:700; border:1px solid rgba(142,168,255,.25); }
div[data-testid="stButton"] button[kind="primary"] { background:linear-gradient(90deg,#f15b8a,#ff9d55,#63d9a4); border:0; color:white; }
div[data-testid="stMetric"] { background:rgba(20,32,56,.8); border:1px solid var(--line); padding:12px 16px; border-radius:14px; }
div[data-testid="stMetric"] label { color:#a7b8d7 !important; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] { color:#fff !important; }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
hr { border-color:var(--line); }
</style>
""", unsafe_allow_html=True)

# -------------------- Data and state --------------------
CAREERS = {
    "Data Analyst": {
        "family":"Data & AI", "description":"Turns raw data into decisions through analysis, dashboards and storytelling.",
        "skills":{"SQL":4,"Excel / Sheets":4,"Python":3,"Statistics":3,"Data Visualization":4,"Communication":3},
        "salary":"₹4–9 LPA (indicative)", "demand":"High", "icon":"📊"
    },
    "Data Scientist": {
        "family":"Data & AI", "description":"Builds statistical and machine-learning models to answer complex questions.",
        "skills":{"Python":5,"Statistics":5,"Machine Learning":4,"SQL":3,"Data Visualization":3,"Communication":3},
        "salary":"₹6–16 LPA (indicative)", "demand":"High", "icon":"🧠"
    },
    "Full Stack Developer": {
        "family":"Software Engineering", "description":"Creates end-to-end web products across frontend, backend and databases.",
        "skills":{"Python / JavaScript":4,"HTML & CSS":4,"React":4,"APIs":4,"SQL":3,"Git":3},
        "salary":"₹4–12 LPA (indicative)", "demand":"High", "icon":"💻"
    },
    "Cybersecurity Analyst": {
        "family":"Security & Cloud", "description":"Monitors systems, investigates threats and strengthens security controls.",
        "skills":{"Networking":4,"Linux":4,"Security Fundamentals":4,"Python":3,"SIEM / Logs":3,"Communication":3},
        "salary":"₹4–11 LPA (indicative)", "demand":"Growing", "icon":"🛡️"
    },
    "Cloud / DevOps Engineer": {
        "family":"Security & Cloud", "description":"Automates infrastructure, deployments, observability and reliability.",
        "skills":{"Linux":4,"Cloud Fundamentals":4,"Docker":4,"CI/CD":4,"Networking":3,"Scripting":3},
        "salary":"₹5–14 LPA (indicative)", "demand":"High", "icon":"☁️"
    },
    "UI / UX Designer": {
        "family":"Product & Design", "description":"Researches user needs and designs intuitive, accessible digital experiences.",
        "skills":{"Figma":4,"User Research":4,"Wireframing":4,"Visual Design":4,"Prototyping":4,"Communication":3},
        "salary":"₹3.5–10 LPA (indicative)", "demand":"Growing", "icon":"🎨"
    },
}
ALL_SKILLS = sorted(set(skill for career in CAREERS.values() for skill in career["skills"]))
DEFAULT_LEVELS = {s: 1 for s in ALL_SKILLS}
DEFAULT_LEVELS.update({"Communication":2,"HTML & CSS":2,"Python":2,"SQL":2})

if "levels" not in st.session_state:
    st.session_state.levels = DEFAULT_LEVELS.copy()
if "student" not in st.session_state:
    st.session_state.student = {"name":"Student","branch":"Computer Science","year":"Final Year","goal":"Data Analyst"}
if "completed" not in st.session_state:
    st.session_state.completed = []
if "portfolio" not in st.session_state:
    st.session_state.portfolio = []

def career_score(career_name):
    req = CAREERS[career_name]["skills"]
    current = st.session_state.levels
    return round(sum(min(current.get(k,1),v)/v for k,v in req.items()) / len(req) * 100)

def skill_gap(career_name):
    req = CAREERS[career_name]["skills"]
    current = st.session_state.levels
    rows=[]
    for skill, target in req.items():
        level=current.get(skill,1)
        rows.append({"Skill":skill,"Current":level,"Target":target,"Gap":max(0,target-level),"Priority": "Critical" if target-level>=3 else ("High" if target-level==2 else ("Medium" if target-level==1 else "Maintain"))})
    return pd.DataFrame(rows).sort_values(["Gap","Target"],ascending=[False,False])

def header(title, subtitle, tag="CAREER INTELLIGENCE"):
    st.markdown(f'<div class="hero"><span class="hero-tag">{tag}</span><h1>{title}</h1><p>{subtitle}</p></div>',unsafe_allow_html=True)

def metric(label,value,foot=""):
    st.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-foot">{foot}</div></div>',unsafe_allow_html=True)

def save_profile():
    profile = {"student":st.session_state.student,"levels":st.session_state.levels,"completed":st.session_state.completed,"portfolio":st.session_state.portfolio,"updated":datetime.now().isoformat(timespec="seconds")}
    st.download_button("⬇️ Export my profile (JSON)",json.dumps(profile,indent=2),file_name="skillpath_profile.json",mime="application/json")

# -------------------- Sidebar navigation --------------------
with st.sidebar:
    st.markdown("## 🧭 SkillPath")
    st.caption("NAVIGATOR • CAREER READINESS")
    page=st.radio("Workspace",["Overview","Career Explorer","Skill Assessment","Gap Analyzer","Learning Roadmap","Progress Portfolio","Readiness Report"],index=0)
    st.markdown("---")
    st.markdown("### 👤 Learner profile")
    st.session_state.student["name"]=st.text_input("Name",st.session_state.student["name"])
    st.session_state.student["branch"]=st.selectbox("Branch",["Computer Science","IT","ECE","EEE","Mechanical","Civil","Other"],index=["Computer Science","IT","ECE","EEE","Mechanical","Civil","Other"].index(st.session_state.student["branch"]) if st.session_state.student["branch"] in ["Computer Science","IT","ECE","EEE","Mechanical","Civil","Other"] else 0)
    st.session_state.student["year"]=st.selectbox("Academic year",["2nd Year","3rd Year","Final Year","Recent Graduate"],index=["2nd Year","3rd Year","Final Year","Recent Graduate"].index(st.session_state.student["year"]))
    st.session_state.student["goal"]=st.selectbox("Target career",list(CAREERS),index=list(CAREERS).index(st.session_state.student["goal"]) if st.session_state.student["goal"] in CAREERS else 0)
    st.markdown('<span class="pill">Local profile • session-based</span>',unsafe_allow_html=True)
    st.markdown("---")
    st.caption("Skill levels are self-reported. Salary and demand labels are indicative, not placement guarantees.")

goal=st.session_state.student["goal"]
score=career_score(goal)
gap_df=skill_gap(goal)
gap_count=int((gap_df["Gap"]>0).sum())
ready_count=int((gap_df["Gap"]==0).sum())

# -------------------- Pages --------------------
if page=="Overview":
    header("Navigate your next career move","A competency intelligence workspace that converts self-assessment into a focused, measurable readiness plan.","SKILLPATH NAVIGATOR • FINAL YEAR PROJECT")
    st.markdown(f"Welcome back, **{st.session_state.student['name']}**. Your current target is **{goal}**.")
    c1,c2,c3,c4=st.columns(4)
    with c1: metric("Readiness index",f"{score}%","Based on target competencies")
    with c2: metric("Skills to improve",f"{gap_count}","Non-zero competency gaps")
    with c3: metric("Skills at target",f"{ready_count}","Target level reached")
    with c4: metric("Learning tasks",f"{len(st.session_state.completed)}","Marked complete")
    st.markdown("### Your readiness snapshot")
    left,right=st.columns([1.35,1])
    with left:
        fig=go.Figure(go.Indicator(mode="gauge+number",value=score,number={"suffix":"%","font":{"color":"#ffffff","size":42}},gauge={"axis":{"range":[0,100],"tickcolor":"#aab9d4"},"bar":{"color":"#76e5cf"},"bgcolor":"rgba(20,32,56,.8)","borderwidth":0,"steps":[{"range":[0,40],"color":"#442b45"},{"range":[40,70],"color":"#3b3b62"},{"range":[70,100],"color":"#1e4c55"}]}))
        fig.update_layout(height=300,margin=dict(l=20,r=20,t=20,b=10),paper_bgcolor="rgba(0,0,0,0)",font_color="#eaf1ff")
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.markdown('<div class="panel"><h3>🎯 Recommended focus</h3><p class="small-muted">Start with the highest-gap skills for your target role.</p>',unsafe_allow_html=True)
        for _,r in gap_df.head(4).iterrows():
            st.markdown(f"**{r['Skill']}** <span class='pill'>Gap {r['Gap']}</span>",unsafe_allow_html=True)
            st.progress(float(r["Current"])/5,text=f"Current {r['Current']} / Target {r['Target']}")
        st.markdown("</div>",unsafe_allow_html=True)
    st.markdown("### Career readiness by competency")
    chart=px.bar(gap_df.sort_values("Current"),x="Current",y="Skill",orientation="h",color="Gap",range_x=[0,5],color_continuous_scale=["#5de0ad","#f7b84b","#f06b9a","#b28cff"],hover_data=["Target","Gap"])
    chart.update_layout(height=360,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#dce7ff",xaxis_title="Self-rated proficiency (1–5)",yaxis_title="",coloraxis_colorbar_title="Gap")
    st.plotly_chart(chart,use_container_width=True)
    st.info("Use Skill Assessment to update your levels, then revisit Gap Analyzer and Learning Roadmap.")

elif page=="Career Explorer":
    header("Explore career pathways","Compare role expectations and choose a direction that matches your interests and current competencies.","PATHWAY DISCOVERY")
    selected=st.selectbox("Explore a role",list(CAREERS),index=list(CAREERS).index(goal))
    info=CAREERS[selected]
    a,b,c=st.columns(3)
    with a: metric("Readiness match",f"{career_score(selected)}%","Your profile vs role skills")
    with b: metric("Demand signal",info["demand"],"Qualitative market indicator")
    with c: metric("Indicative salary",info["salary"],"Varies by location and experience")
    st.markdown(f'<div class="panel"><h2>{info["icon"]} {selected}</h2><p>{info["description"]}</p><span class="pill">{info["family"]}</span></div>',unsafe_allow_html=True)
    st.markdown("### Competency profile")
    df=pd.DataFrame([{"Skill":k,"Target level":v,"Your level":st.session_state.levels.get(k,1)} for k,v in info["skills"].items()])
    fig=px.scatter(df,x="Your level",y="Skill",size="Target level",color="Target level",range_x=[0,5.5],size_max=24,color_continuous_scale=["#f06b9a","#ffb454","#65dcae","#b28cff"],hover_data=["Target level"])
    fig.update_layout(height=350,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#dce7ff")
    st.plotly_chart(fig,use_container_width=True)
    if st.button("Set this as my target career",type="primary"):
        st.session_state.student["goal"]=selected
        st.success(f"Target career updated to {selected}. Use the sidebar or refresh the page to see your new readiness profile.")

elif page=="Skill Assessment":
    header("Skill Assessment Lab","Rate your competency with evidence in mind. Use project work, coursework or practical tasks—not guesswork.","COMPETENCY DIAGNOSTICS")
    st.write(f"Target role: **{goal}**. Adjust each skill level from 1 (beginner) to 5 (confident, independently applied).")
    with st.form("assessment_form"):
        edited={}
        for skill in ALL_SKILLS:
            col1,col2=st.columns([1,2])
            with col1: st.markdown(f"**{skill}**")
            with col2: edited[skill]=st.slider(skill,1,5,st.session_state.levels.get(skill,1),key=f"level_{skill}",label_visibility="collapsed")
        submitted=st.form_submit_button("Save competency assessment",type="primary")
    if submitted:
        st.session_state.levels.update(edited)
        st.success("Assessment saved for this session.")
        st.rerun()
    st.markdown("### Assessment scale")
    st.table(pd.DataFrame({"Level":[1,2,3,4,5],"Meaning":["Awareness","Beginner practice","Can complete guided tasks","Independent application","Can explain, build and improve"]}))

elif page=="Gap Analyzer":
    header("Competency Gap Analyzer","See the distance between your current level and the target role's expected proficiency.","GAP ANALYTICS")
    st.markdown(f"### Target: {goal}")
    g1,g2,g3=st.columns(3)
    with g1: metric("Readiness",f"{score}%","Normalized role competency score")
    with g2: metric("Total gap points",int(gap_df["Gap"].sum()),"Sum of target minus current")
    with g3: metric("Priority gaps",int((gap_df["Gap"]>=2).sum()),"Gap of 2 or more levels")
    plot=px.bar(gap_df,x="Skill",y="Gap",color="Priority",text="Gap",color_discrete_map={"Critical":"#ff5d7d","High":"#ffad55","Medium":"#b28cff","Maintain":"#5bdca8"})
    plot.update_layout(height=370,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#dce7ff",xaxis_title="",yaxis_title="Proficiency gap (levels)")
    st.plotly_chart(plot,use_container_width=True)
    st.dataframe(gap_df,use_container_width=True,hide_index=True)
    st.download_button("Download gap analysis CSV",gap_df.to_csv(index=False),file_name="skill_gap_analysis.csv",mime="text/csv")

elif page=="Learning Roadmap":
    header("Personalized Learning Roadmap","A sequenced 8-week sprint plan prioritizing the largest competency gaps.","ACTION PLANNER")
    st.write("Roadmap is generated from your current gaps. Mark tasks complete to track progress.")
    roadmap=[]
    top=gap_df[gap_df["Gap"]>0].sort_values("Gap",ascending=False)
    if top.empty:
        st.success("Your assessed skills meet the target levels. Add portfolio projects to demonstrate evidence.")
    else:
        for i,(_,r) in enumerate(top.iterrows()):
            week=min(8,1+i//2)
            task=f"Week {week}: {r['Skill']} — practice to level {r['Target']}"
            roadmap.append({"Week":week,"Skill":r["Skill"],"Task":task,"Gap":int(r["Gap"])})
        for item in roadmap:
            with st.container(border=True):
                checked=item["Task"] in st.session_state.completed
                c1,c2=st.columns([4,1])
                with c1:
                    st.markdown(f"**Week {item['Week']} · {item['Skill']}**")
                    st.caption(f"Gap: {item['Gap']} level(s) • Suggested output: a small demonstrable artifact")
                    st.write(item["Task"])
                with c2:
                    if st.checkbox("Complete",value=checked,key="task_"+item["Task"]):
                        if item["Task"] not in st.session_state.completed: st.session_state.completed.append(item["Task"])
                    elif item["Task"] in st.session_state.completed:
                        st.session_state.completed.remove(item["Task"])
        st.progress(len(st.session_state.completed)/max(1,len(roadmap)),text=f"{len(st.session_state.completed)} of {len(roadmap)} roadmap tasks completed")

elif page=="Progress Portfolio":
    header("Progress & Evidence Portfolio","Record tangible proof of learning: projects, certificates, labs and presentations.","EVIDENCE TRACKER")
    with st.form("portfolio_form",clear_on_submit=True):
        title=st.text_input("Artifact title",placeholder="e.g. SQL sales analytics dashboard")
        category=st.selectbox("Evidence type",["Project","Certification","Internship","Hackathon","Lab / Coursework","Presentation"])
        skills=st.multiselect("Skills demonstrated",ALL_SKILLS)
        url=st.text_input("Artifact URL (optional)",placeholder="https://...")
        notes=st.text_area("Outcome / what you contributed",placeholder="Briefly describe the problem, your contribution and result.")
        add=st.form_submit_button("Add evidence",type="primary")
    if add:
        if not title.strip(): st.error("Enter an artifact title.")
        else:
            st.session_state.portfolio.append({"title":title.strip(),"type":category,"skills":skills,"url":url.strip(),"notes":notes.strip(),"date":date.today().isoformat()})
            st.success("Evidence added.")
    if st.session_state.portfolio:
        for i,item in enumerate(st.session_state.portfolio):
            with st.container(border=True):
                st.markdown(f"**{item['title']}** · <span class='pill'>{item['type']}</span>",unsafe_allow_html=True)
                st.caption(f"Added {item['date']} • Skills: {', '.join(item['skills']) or 'Not specified'}")
                if item["notes"]: st.write(item["notes"])
                if item["url"].startswith("http"): st.link_button("Open artifact",item["url"])
                if st.button("Remove",key=f"remove_{i}"): st.session_state.portfolio.pop(i); st.rerun()
    else: st.info("Your evidence portfolio is empty. Add your first artifact above.")

elif page=="Readiness Report":
    header("Career Readiness Report","A concise, exportable snapshot of your target role, competency profile and evidence progress.","REPORT & EXPORT")
    st.markdown(f"### {st.session_state.student['name']} · {st.session_state.student['branch']} · {st.session_state.student['year']}")
    st.markdown(f"**Target career:** {goal}")
    st.markdown(f"**Readiness index:** {score}%")
    st.markdown(f"**Competency gaps:** {gap_count} · **At target:** {ready_count}")
    st.markdown("#### Priority development areas")
    st.dataframe(gap_df[gap_df["Gap"]>0][["Skill","Current","Target","Gap","Priority"]],use_container_width=True,hide_index=True)
    st.markdown("#### Evidence portfolio")
    if st.session_state.portfolio:
        st.dataframe(pd.DataFrame([{"Artifact":p["title"],"Type":p["type"],"Skills":", ".join(p["skills"]),"Date":p["date"]} for p in st.session_state.portfolio]),use_container_width=True,hide_index=True)
    else: st.write("No evidence artifacts recorded yet.")
    report={"student":st.session_state.student,"target_role":goal,"readiness_percent":score,"gap_count":gap_count,"skills":st.session_state.levels,"gap_analysis":gap_df.to_dict(orient="records"),"completed_tasks":st.session_state.completed,"portfolio":st.session_state.portfolio,"generated_on":date.today().isoformat()}
    st.download_button("Download readiness report (JSON)",json.dumps(report,indent=2),file_name="career_readiness_report.json",mime="application/json",type="primary")
    st.download_button("Download competency table (CSV)",gap_df.to_csv(index=False),file_name="readiness_competencies.csv",mime="text/csv")
    st.caption("This report is an educational self-assessment. It is not a validated psychometric or hiring prediction.")
