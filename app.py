import streamlit as st
import memory
import services
import tools

st.set_page_config(page_title="Premium Interview Agent", layout="wide", page_icon="📈")

# Auto-initialize time series database
memory.initialize_memory()

# Sidebar Setup (Minimal to avoid clutter)
st.sidebar.title("🎯 Target Focus")
role = st.sidebar.text_input("Target Role", value="Software Engineer")
company = st.sidebar.text_input("Target Company", value="Google/Amazon")

if st.sidebar.button("Lock Focus"):
    memory.update_role_preferences(role, company)
    st.sidebar.success("Updated!")

# Load persistent metrics immediately
metrics = memory.get_dashboard_metrics()
current_level = metrics["level"]

st.title("📈 Adaptive Interview Success Path")

# UI Architecture: 4 Clean Tabs
tab_practice, tab_dashboard, tab_roadmap, tab_tools = st.tabs([
    "🎯 Daily Practice", 
    "📊 Progress Dashboard", 
    "🗺️ Dream Roadmap", 
    "🛠️ Tool Lab"
])

# ----------------- TAB 1: DAILY PRACTICE -----------------
with tab_practice:
    st.markdown(f"### Current Mastery: **Level {current_level}**")
    st.caption("Difficulty adapts to your scores (Score >8/10 to level up).")
    
    # State tracking
    if "history" not in st.session_state: st.session_state.history = ""
    if "current_question" not in st.session_state: st.session_state.current_question = ""
    if "follow_up_mode" not in st.session_state: st.session_state.follow_up_mode = False

    t_col1, t_col2 = st.columns([1, 1])
    
    with t_col1:
        if st.button("Generate Level-Appropriate Question", use_container_width=True):
            with st.spinner(f"Adapting question for Level {current_level}..."):
                if not st.session_state.follow_up_mode:
                    q = services.generate_question(role, company, current_level, st.session_state.history)
                else:
                    q = services.generate_follow_up(st.session_state.current_question, st.session_state.last_answer, metrics['weak_topics'])
                
                st.session_state.current_question = q
                st.session_state.follow_up_mode = False
                
        if st.session_state.current_question:
            st.info(st.session_state.current_question)

    with t_col2:
        if st.session_state.current_question:
            answer = st.text_area("Your Response (Type naturally, Hinglish ok):", height=150)
            
            c1, c2 = st.columns(2)
            if c1.button("Evaluate Answer", use_container_width=True):
                if answer:
                    with st.spinner("Scoring across all parameters..."):
                        # Returns Dict of regex-extracted precise feedbacks
                        eval_data = services.evaluate_answer(role, st.session_state.current_question, answer)
                        
                        st.subheader("Granular Feedback")
                        cc1, cc2, cc3 = st.columns(3)
                        cc1.metric("Overall", f"{eval_data['overall_score']}/10")
                        cc2.metric("Technical", f"{eval_data['tech_score']}/10")
                        cc3.metric("Communication", f"{eval_data['comm_score']}/10")
                        
                        st.write(f"🟢 **Strengths:** {eval_data['strengths']}")
                        st.write(f"🔴 **Needs Work:** {eval_data['weaknesses']}")
                        st.success(f"🌟 **Ideal Answer Direction:** {eval_data['ideal_answer']}")
                        
                        # Store exact fractionated metrics inside memory.py
                        memory.update_session(
                            role, company, 
                            eval_data['tech_score'], eval_data['comm_score'], eval_data['overall_score'], 
                            eval_data['weak_topic'], 
                            f"Q: {st.session_state.current_question}\nScore: {eval_data['overall_score']}/10"
                        )
                        
                        # Trigger adaptive Level Up on high performance
                        if eval_data['overall_score'] >= 8:
                            new_lvl = memory.level_up()
                            if new_lvl > current_level:
                                st.balloons()
                                st.success(f"Brilliant! You unlocked Level {new_lvl} difficulty.")
                        
                        st.session_state.follow_up_mode = True
                        st.session_state.last_answer = answer
                        
            if c2.button("Convert to Fluent English 🇬🇧", use_container_width=True):
                if answer:
                    with st.spinner("Polishing grammar..."):
                        fluent = services.convert_to_interview_english(answer)
                        st.info(fluent)

# ----------------- TAB 2: PROGRESS DASHBOARD -----------------
with tab_dashboard:
    st.subheader("Your Consistency & Readiness")
    d_col1, d_col2, d_col3, d_col4 = st.columns(4)
    # Highlight Delta (Day to Day changes)
    d_col1.metric("Readiness %", f"{metrics['readiness']}%", f"{metrics['delta']}% vs Yesterday")
    d_col2.metric("Streak Days", f"{metrics['streak']} 🔥")
    d_col3.metric("Total Practiced", f"{metrics['total_answered']}")
    d_col4.metric("Avg Comm. Score", f"{metrics['avg_comm']}/10")
    
    st.divider()
    
    st.write("### 📝 Today's Recommended Action Plan")
    plan = tools.generate_daily_revision_plan(metrics['weak_topics'])
    for idx, p in enumerate(plan): 
        st.write(f"- [ ] {p}")
        
    if metrics['weak_topics']:
        st.error(f"**Identified Blind-Spots:** {', '.join(set(metrics['weak_topics']))}")

# ----------------- TAB 3: DREAM ROADMAP -----------------
with tab_roadmap:
    st.write("### Adaptive Mastery Milestones")
    st.write(f"The LLM will progressively test you across these stages. You are strictly on **Level {current_level}**.")
    roadmap = tools.get_roadmap_checklist(role)
    for lvl_name, desc in roadmap.items():
        lvl_num = int(lvl_name.split(":")[0][-1])
        
        # Checkbox UI Rendering Check
        icon = "✅" if current_level > lvl_num or (current_level == 5 and lvl_num == 5) else ("⏳" if current_level == lvl_num else "🔒")
        st.markdown(f"**{icon} {lvl_name}**")
        st.caption(desc)

# ----------------- TAB 4: TOOL LAB -----------------
with tab_roadmap: pass # Fallback
with tab_tools:
    st.write("### Dedicated Auxiliary Interview Tools")
    st.caption("Tackle specific weaknesses isolated from the testing loop.")
    tl1, tl2, tl3 = st.columns(3)
    
    with tl1:
        st.write("**🧠 Kid Language Explainer**")
        kid_topic = st.text_input("Hard concept (e.g. Bias-Variance)")
        if st.button("Simplify") and kid_topic: 
            st.info(tools.simplify_concept(kid_topic))
            
    with tl2:
        st.write("**🎙️ Spoken Output Structurer**")
        delivery_ans = st.text_input("Raw unorganized answer")
        if st.button("Build Structure") and delivery_ans:
            st.info(tools.build_spoken_answer(delivery_ans))
            
    with tl3:
        st.write("**📄 Resume vs JD Gap Configurator**")
        if st.button("Run Mock Check"):
            st.warning("Missing high-probability skills: " + ", ".join(tools.analyze_skill_gap("", "")))