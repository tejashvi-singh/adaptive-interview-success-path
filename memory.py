import json
import os
from datetime import datetime, timedelta

DATA_DIR = "data"
SESSION_FILE = os.path.join(DATA_DIR, "sessions.json")

def initialize_memory():
    """Ensures JSON storage is set up using dictionaries."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    if not os.path.exists(SESSION_FILE):
        _save_data({})
        
def _get_today_str():
    return datetime.now().strftime("%Y-%m-%d")

def _get_yesterday_str():
    return (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

def _load_data():
    """Robust load that handles legacy empty lists or corrupt json."""
    if not os.path.exists(SESSION_FILE):
        initialize_memory()
    try:
        with open(SESSION_FILE, 'r') as f:
            data = json.load(f)
            if not isinstance(data, dict):
                return {} # Purge old array representations
            return data
    except Exception:
        return {}

def _save_data(data):
    with open(SESSION_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def ensure_today():
    """Retrieves dict and ensures today's Date key exists to track multi-day persistence."""
    data = _load_data()
    today = _get_today_str()
    
    if today not in data:
        yesterday = _get_yesterday_str()
        streak = 1
        level = 1
        
        # Pull streak and level explicitly from yesterday if available
        if yesterday in data:
            streak = data[yesterday].get("streak", 0) + 1
            level = data[yesterday].get("level", 1)
            
        data[today] = {
            "date": today,
            "role": "Software Engineer", 
            "company": "Google",
            "readiness": 0.0,
            "streak": streak,
            "level": level,
            "total_answered": 0,
            "avg_communication_score": 0.0,
            "avg_technical_score": 0.0,
            "weak_topics": [],
            "history": []
        }
        _save_data(data)
    return data

def update_session(target_role, target_company, tech_score, comm_score, overall_score, weak_topic, qna_pair):
    """Updates today's tracking metrics based on the precise sub-scores parsed from the LLM."""
    data = ensure_today()
    today = _get_today_str()
    
    data[today]["role"] = target_role
    data[today]["company"] = target_company
    
    data[today]["history"].append({
        "tech_score": tech_score,
        "comm_score": comm_score,
        "overall_score": overall_score,
        "qa": qna_pair
    })
    
    # Recalculate Averages
    total_answers = len(data[today]["history"])
    data[today]["total_answered"] = total_answers
    
    sum_comm = sum(h["comm_score"] for h in data[today]["history"])
    sum_tech = sum(h["tech_score"] for h in data[today]["history"])
    sum_overall = sum(h["overall_score"] for h in data[today]["history"])
    
    data[today]["avg_communication_score"] = round(sum_comm / total_answers, 2)
    data[today]["avg_technical_score"] = round(sum_tech / total_answers, 2)
    
    # Weighted readiness out of 100
    readiness = ((sum_overall / total_answers) / 10) * 100
    data[today]["readiness"] = round(readiness, 1)
    
    if weak_topic and weak_topic.lower() != "none" and weak_topic not in data[today]["weak_topics"]:
        data[today]["weak_topics"].append(weak_topic)
        
    _save_data(data)

def level_up():
    """Increments the mastery level conditionally upon high score"""
    data = ensure_today()
    today = _get_today_str()
    if data[today]["level"] < 5:
        data[today]["level"] += 1
        _save_data(data)
        return data[today]["level"]
    return 5

def update_role_preferences(role, company):
    data = ensure_today()
    today = _get_today_str()
    data[today]["role"] = role
    data[today]["company"] = company
    _save_data(data)

def get_dashboard_metrics():
    """Computes final dynamic metrics, extracting multi-day Deltas."""
    data = ensure_today()
    today = _get_today_str()
    yesterday_str = _get_yesterday_str()
    
    today_data = data[today]
    yesterday_data = data.get(yesterday_str, {})
    
    readiness_today = today_data.get("readiness", 0.0)
    readiness_yesterday = yesterday_data.get("readiness", 0.0)
    
    return {
        "readiness": readiness_today,
        "delta": round(readiness_today - readiness_yesterday, 1), # Math to compare vs yesterday
        "streak": today_data["streak"],
        "level": today_data["level"],
        "total_answered": today_data["total_answered"],
        "avg_comm": today_data["avg_communication_score"],
        "avg_tech": today_data["avg_technical_score"],
        "weak_topics": today_data["weak_topics"],
        "history": today_data["history"]
    }
