from config import client
import prompts
import re

def generate_question(role, company, level, history=""):
    """
    Passes the user's specific integer difficulty level to grab the correct adaptive prompt.
    """
    lvl = level if level in prompts.LEVEL_PROMPTS else 1
    
    prompt = prompts.LEVEL_PROMPTS[lvl].format(
        role=role, 
        company=company, 
        history=history
    )
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def generate_follow_up(previous_question, answer, weak_topics):
    prompt = prompts.FOLLOW_UP_PROMPT.format(
        previous_question=previous_question,
        answer=answer,
        weak_topics=", ".join(weak_topics) if weak_topics else "None"
    )
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def evaluate_answer(role, question, answer):
    """
    Evaluates answer and uses strict Regex to extract fractional technical/comm scores exactly from LLM.
    """
    prompt = prompts.EVALUATION_PROMPT.format(
        role=role,
        question=question,
        answer=answer
    )
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    text = response.choices[0].message.content
    
    # Safe Defaults
    result = {
        "tech_score": 5, "comm_score": 5, "overall_score": 5,
        "weak_topic": "Fundamentals",
        "strengths": "Good effort overall.",
        "weaknesses": "Could be more structured and detailed.",
        "ideal_answer": "A highly detailed, structured response covering all edge cases.",
        "raw": text
    }
    
    # Regex Extractions based on strict prompts.py template formats
    try:
        t_match = re.search(r"TECHNICAL_SCORE:\s*(\d+)", text)
        c_match = re.search(r"COMMUNICATION_SCORE:\s*(\d+)", text)
        o_match = re.search(r"OVERALL_SCORE:\s*(\d+)", text)
        wt_match = re.search(r"MAIN_WEAK_TOPIC:\s*(.+)", text)
        s_match = re.search(r"STRENGTHS:\s*(.+)", text)
        w_match = re.search(r"WEAKNESSES:\s*(.+)", text)
        i_match = re.search(r"IDEAL_ANSWER:\s*(.+)", text, re.DOTALL)
        
        if t_match: result["tech_score"] = int(t_match.group(1))
        if c_match: result["comm_score"] = int(c_match.group(1))
        if o_match: result["overall_score"] = int(o_match.group(1))
        if wt_match: result["weak_topic"] = wt_match.group(1).strip()
        if s_match: result["strengths"] = s_match.group(1).strip()
        if w_match: result["weaknesses"] = w_match.group(1).strip()
        if i_match: result["ideal_answer"] = i_match.group(1).strip()
    except Exception:
        pass # Silently fallback to defaults on bizarre hallucination
        
    return result

def convert_to_interview_english(answer):
    prompt = prompts.FLUENT_ENGLISH_PROMPT.format(answer=answer)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content