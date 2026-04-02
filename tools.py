from config import client
import prompts

def get_roadmap_checklist(role):
    """
    Dream Company Roadmap UI generator dynamically mapping the 5 levels.
    """
    return {
        "Level 1: Core Basics": f"Master foundational definitions for {role}.",
        "Level 2: Project Implementation": "Explain your previous projects clearly utilizing STAR method.",
        "Level 3: Scenario Solving": "Handle pressure when asked 'What if production breaks?'",
        "Level 4: Optimization & Scalability": "Deep optimization methodologies (Latency, Imbalance, Load).",
        "Level 5: Research & Depth": "Current bleeding-edge architectures and paper-level depth."
    }

def analyze_skill_gap(resume_text, jd_text):
    """Mocks a keyword gap analysis to return weak areas."""
    if not resume_text: return ["AWS", "Microservices Architecture", "System Design patterns"]
    return ["Advanced Algorithms", "Docker Deployment"]

def simplify_concept(topic):
    """Invokes LLM independently to offer absolute beginner explanations."""
    prompt = prompts.SIMPLIFY_PROMPT.format(topic=topic)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def build_spoken_answer(answer):
    """Structures plain text into structured placement-interview delivery."""
    return f"""🎙️ **Suggested Verbal Delivery Structure:**
- **Opening:** "I'd love to walk you through my approach..."
- **Concept Idea:** "{answer[:60]}..."
- **Real Example:** "For instance, I remember handling something similar..."
- **Project Usage:** "I specifically applied this logic when I worked on..."
- **Closing:** "And that definitively solved the bottleneck."
"""

def generate_daily_revision_plan(weak_topics):
    """
    Synthesizes actionable daily homework targets strictly tethered to weak topics found by LLM.
    """
    if not weak_topics:
        return [
            "LeetCode Practice: 1 Easy, 1 Medium.", 
            "Read up on your target company's engineering blog today.", 
            "Do a generic Behavioral Mock focusing on 'Tell me about yourself'."
        ]
        
    tasks = []
    # Deduplicate and limit to top 3 actually identified faults
    for topic in list(set(weak_topics))[:3]: 
        if topic.lower() != "none":
            tasks.append(f"Deep review on **{topic}**. Write down 2 STAR stories specifically about it.")
        
    # Fill remaining space
    while len(tasks) < 3:
        tasks.append("Practice overall structural communication flow (Opening -> Example -> Closing).")
        
    return tasks[:3]
