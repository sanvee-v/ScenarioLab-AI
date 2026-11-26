"""
ScenarioLab AI - Gemini Service
Integrates with Google Gemini API using the official `google-genai` SDK.
Provides fallback / demo simulations if no API key is configured.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("scenariolab.gemini")
logging.basicConfig(level=logging.INFO)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

# Check if valid key exists
HAS_VALID_KEY = bool(
    GEMINI_API_KEY and 
    GEMINI_API_KEY != "your_gemini_api_key_here" and 
    len(GEMINI_API_KEY) > 10
)

client = None
if HAS_VALID_KEY:
    try:
        from google import genai
        client = genai.Client(api_key=GEMINI_API_KEY)
        logger.info("Google GenAI client successfully initialized.")
    except Exception as e:
        logger.error(f"Failed to initialize Google GenAI client: {e}")
        client = None
        HAS_VALID_KEY = False

GEMINI_MODELS = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]


def is_configured() -> bool:
    return bool(client and HAS_VALID_KEY)


def _call_gemini_json(prompt: str) -> Optional[Dict[str, Any]]:
    """Helper to query Gemini with JSON response requirement."""
    if not is_configured():
        return None

    from google.genai import types

    for model_name in GEMINI_MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.7
                )
            )
            if response and response.text:
                return json.loads(response.text)
        except Exception as e:
            logger.warning(f"Error calling {model_name}: {e}. Trying fallback if available...")
            continue
    return None


def _call_gemini_text(system_instruction: str, contents: List[Any]) -> Optional[str]:
    """Helper to query Gemini for chat text response."""
    if not is_configured():
        return None

    from google.genai import types

    for model_name in GEMINI_MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.7,
                    max_output_tokens=600
                )
            )
            if response and response.text:
                return response.text.strip()
        except Exception as e:
            logger.warning(f"Error calling {model_name} for chat: {e}. Trying fallback...")
            continue
    return None


# ==========================================
# 1. SCENARIO GENERATION
# ==========================================

DEMO_SCENARIOS = {
    "Job Interview": [
        {
            "title": "Senior Frontend Developer Technical Interview",
            "situation": "You are interviewing for a Senior Frontend Engineer position at CloudScale Solutions, a rapidly expanding SaaS enterprise. The interviewer wants to evaluate your experience with modern JavaScript, performance optimization, and architectural decisions.",
            "character_name": "Elena Vance",
            "character_role": "VP of Engineering at CloudScale Solutions",
            "character_personality": "Insightful, analytical, and professional",
            "user_objective": "Demonstrate technical depth, clear communication, and how you solve real-world architectural challenges under pressure.",
            "initial_message": "Hello! Thank you for taking the time to speak with us today. I have reviewed your portfolio, and we're excited to dive into your experience. To kick things off, could you walk me through a complex web application architecture you built and how you approached state management and rendering performance?"
        },
        {
            "title": "Product Marketing Lead Behavioral Interview",
            "situation": "You are interviewing for the Lead Product Marketer role at an innovative AI tech startup. The hiring manager is testing your storytelling, cross-functional leadership, and product launch metrics.",
            "character_name": "Marcus Sterling",
            "character_role": "Head of Product & Growth",
            "character_personality": "Charismatic, sharp, and results-oriented",
            "user_objective": "Showcase strategic thinking, quantifiable impact, and ability to unite engineering with sales.",
            "initial_message": "Welcome! We are moving at breakneck speed here, launching three major features next quarter. Can you share an example of a product launch you led that did not go according to plan, and how you pivoted to drive adoption?"
        }
    ],
    "Customer Handling": [
        {
            "title": "Critical Enterprise SaaS System Outage",
            "situation": "A high-tier enterprise client experienced a 4-hour platform outage during their quarterly financial close. Their Chief Operating Officer is on the line, extremely frustrated because their board meeting starts in two hours and reports were delayed.",
            "character_name": "Robert Chen",
            "character_role": "Chief Operating Officer at Meridian Capital",
            "character_personality": "Furious, demanding, and pressed for time",
            "user_objective": "De-escalate the customer's anger, exhibit genuine empathy, provide transparency without making false promises, and agree on an immediate recovery action plan.",
            "initial_message": "I don't need platitudes or canned apologies. My entire finance division was blocked for four hours during our most critical quarter-end close, and my board of directors meets in less than two hours. Why should we not immediately terminate our contract with your firm?"
        },
        {
            "title": "Faulty Hardware Delivery & Billing Dispute",
            "situation": "A boutique studio ordered custom audio-visual equipment that arrived damaged, and their credit card was charged twice.",
            "character_name": "Samantha Cruz",
            "character_role": "Studio Owner & Creative Director",
            "character_personality": "Stressed, impatient, and skeptical",
            "user_objective": "Acknowledge the double issue, reassure the client of immediate corrective billing, and arrange expedited replacements.",
            "initial_message": "This is unacceptable! We opened the crates this morning for an afternoon shoot, only to find cracked monitors and broken cables. On top of that, your automated system billed our card $4,200 twice! What are you going to do right now to make this right?"
        }
    ],
    "Negotiation": [
        {
            "title": "Enterprise Software Annual Contract Renewal",
            "situation": "Your annual cybersecurity software contract with Apex Global is up for renewal. The client loves your software but is demanding a 30% price cut due to corporate budget tightening, threatening to switch to a cheaper competitor.",
            "character_name": "David Wallace",
            "character_role": "Procurement Director at Apex Global",
            "character_personality": "Tough, calculating, and focused on cost reduction",
            "user_objective": "Protect your core contract pricing margin while offering value-add services, flexible payment terms, or multi-year incentives to secure the win-win renewal.",
            "initial_message": "Look, we value your cybersecurity platform, but executive management mandated a 30% cut across all vendor budgets this year. CyberGuard has offered us a migration package at half your cost. If you can't meet us at a 30% discount, we will have no choice but to initiate transition paperwork."
        },
        {
            "title": "Partnership Revenue Share Split",
            "situation": "You are negotiating an exclusive integration agreement between your analytics platform and a popular CRM provider.",
            "character_name": "Kavita Rao",
            "character_role": "VP of Strategic Alliances",
            "character_personality": "Strategic, collaborative yet firmly protective of their market share",
            "user_objective": "Reach a fair tiered revenue-share agreement without giving away unilateral control or exclusive IP rights.",
            "initial_message": "Our ecosystem brings over 200,000 active users. Because we provide the customer access, our standard agreement requires a 60-40 revenue split in our favor and a 2-year exclusivity clause preventing you from partnering with other CRMs. How does that sound for our baseline?"
        }
    ],
    "Leadership": [
        {
            "title": "Addressing Burnout and Team Friction",
            "situation": "One of your highest-performing team leads, Alex, has grown increasingly irritable in meetings, submitted lower quality work over the past sprint, and reportedly clashed with a junior engineer.",
            "character_name": "Alex Morales",
            "character_role": "Senior Full-Stack Engineer & Tech Lead",
            "character_personality": "Overwhelmed, defensive, but deeply dedicated",
            "user_objective": "Uncover the root cause of Alex's frustration with empathy, de-escalate defensiveness, support their mental well-being, and collaborate on a sustainable workload plan.",
            "initial_message": "Thanks for setting up this 1-on-1. If this is about the sprint retro yesterday, I'm just tired of having to constantly redo the junior developers' PRs while simultaneously being blamed when sprint milestones slip. I'm drowning in meetings and ticket reviews."
        },
        {
            "title": "Navigating Resistance to Organizational Change",
            "situation": "Your department is transitioning to a continuous deployment model. A veteran engineer who built the legacy release pipelines believes the new system will compromise security and stability.",
            "character_name": "Arthur Pendelton",
            "character_role": "Principal Systems Architect",
            "character_personality": "Cautious, experienced, and skeptical of modern trends",
            "user_objective": "Listen to his legitimate reliability concerns, validate his institutional wisdom, and involve him in shaping the guardrails of the new deployment pipeline.",
            "initial_message": "We've maintained five nines of uptime for four years with our manual verification checklists. Pushing code to production multiple times a day is asking for catastrophic failure. Why are we throwing away what works for the latest silicon valley buzzwords?"
        }
    ],
    "Public Speaking": [
        {
            "title": "Keynote Q&A on Ethical Artificial Intelligence",
            "situation": "You just finished delivering a keynote presentation at a premier tech symposium on the topic 'Autonomous AI Agents in Healthcare'. A prominent attendee steps up to the audience microphone with a challenging ethical question.",
            "character_name": "Dr. Miriam O'Connor",
            "character_role": "Bioethics Chair & Author",
            "character_personality": "Inquisitive, sharp, and probing ethical boundaries",
            "user_objective": "Answer with poise, articulate nuances between technological capability and clinical oversight, and engage the audience with clear examples.",
            "initial_message": "Thank you for the inspiring talk. However, you glossed over liability. When an autonomous diagnostic model misidentifies a rare pathology and causes patient harm, who is legally and ethically culpable: the hospital, the doctor who trusted the tool, or the AI developer? How do you answer patients' families?"
        },
        {
            "title": "Investor Pitch Day Tough Questioning",
            "situation": "You have just presented your startup's pitch deck to a room of angel investors and venture capitalists. An investor raises doubts regarding your defensibility against big tech incumbents.",
            "character_name": "Victor Sterling",
            "character_role": "Managing Partner at Horizon Ventures",
            "character_personality": "Pragmatic, direct, and focused on economic moats",
            "user_objective": "Address defensibility with confidence, detailing network effects, specialized datasets, and high switching costs.",
            "initial_message": "Your current customer acquisition numbers look impressive for month six. But Google or Microsoft could clone your core feature in a weekend and bundle it free for their enterprise customers. What is your true sustainable moat?"
        }
    ]
}


def generate_scenario(
    category: str,
    difficulty: str = "Intermediate",
    personality: str = "Professional",
    custom_prompt: str = ""
) -> Dict[str, Any]:
    """Generates a dynamic scenario using Gemini API or demo fallback."""
    import random
    import uuid

    scenario_id = str(uuid.uuid4())[:8]

    if is_configured():
        prompt = f"""
You are the scenario director for ScenarioLab AI, a high-stakes real-world simulation platform.
Create an engaging, realistic roleplay simulation scenario based on the following criteria:

Category: {category}
Difficulty Level: {difficulty} (Beginner = forgiving, Intermediate = realistic friction, Advanced = high-stress & complex)
AI Character Personality: {personality}
Additional Custom Details/Context: {custom_prompt if custom_prompt else "None provided. Use your creativity to invent a high-stakes realistic scenario."}

Generate a JSON object with EXACTLY the following structure:
{{
  "title": "Short catchy title for the scenario",
  "situation": "Detailed 2-3 sentence background context explaining what is happening, where the user is, and what the stakes are.",
  "character_name": "Full name of the character played by the AI",
  "character_role": "Job title or societal role of the character",
  "character_personality": "Brief description of their demeanor, tone, and hidden motivations",
  "user_objective": "Specific tangible goals the user needs to achieve in this conversation",
  "initial_message": "The AI character's opening message to the user, completely in-character, establishing the scene and prompting the user to respond."
}}
Return ONLY valid JSON.
"""
        result = _call_gemini_json(prompt)
        if result and "title" in result and "initial_message" in result:
            result["scenario_id"] = scenario_id
            result["category"] = category
            result["difficulty"] = difficulty
            result["personality"] = personality
            result["is_demo"] = False
            return result

    # Fallback to rich Demo Scenarios
    cat_scenarios = DEMO_SCENARIOS.get(category, DEMO_SCENARIOS["Job Interview"])
    base = random.choice(cat_scenarios).copy()

    # If custom prompt was provided, weave it into the situation
    if custom_prompt.strip():
        base["situation"] += f" Specifically: {custom_prompt.strip()}."
        base["title"] += " (Custom)"

    base["scenario_id"] = scenario_id
    base["category"] = category
    base["difficulty"] = difficulty
    base["personality"] = personality
    base["is_demo"] = not is_configured()
    return base


# ==========================================
# 2. CHAT SIMULATION
# ==========================================

def chat_simulation(
    category: str,
    character_name: str,
    character_role: str,
    character_personality: str,
    user_objective: str,
    situation: str,
    messages: List[Dict[str, str]],
    user_message: str
) -> Dict[str, Any]:
    """Generates in-character AI response based on full chat history."""

    if is_configured():
        system_instruction = f"""
You are roleplaying as {character_name}, {character_role} in a real-world simulation scenario on ScenarioLab AI.
Personality & Demeanor: {character_personality}
Category: {category}
Scenario Background Context: {situation}
The user's underlying goal is: {user_objective}

ROLEPLAY GUIDELINES:
1. Stay 100% in-character as {character_name}. NEVER break character or say "As an AI...".
2. Do NOT provide meta-feedback, tips, or grades during the simulation. React solely as the character in the situation would.
3. Keep your response conversational and realistic (typically 2-4 sentences or natural dialogue length).
4. If the user makes a great argument, acknowledge it in character; if they are rude, vague, or defensive, react accordingly.
5. Ask follow-up questions, express emotions (skepticism, impatience, curiosity, respect) matching your personality.
"""
        # Format messages for Gemini
        gemini_contents = []
        for msg in messages:
            role = "user" if msg.get("role") == "user" else "model"
            gemini_contents.append({"role": role, "parts": [{"text": msg.get("content", "")}]})
        
        # Add current user message
        gemini_contents.append({"role": "user", "parts": [{"text": user_message}]})

        reply = _call_gemini_text(system_instruction, gemini_contents)
        if reply:
            return {"reply": reply, "is_demo": False}

    # Demo mode fallback responses based on conversational heuristics
    user_text_lower = user_message.lower()
    
    # Context-aware simulated responses
    if any(w in user_text_lower for w in ["sorry", "apologize", "understand your frustration", "regret"]):
        reply = f"I appreciate the apology, but what I really care about right now is a concrete solution. Talk is cheap—show me exactly what steps you're taking to fix this immediately."
    elif any(w in user_text_lower for w in ["price", "discount", "budget", "cost", "offer"]):
        reply = f"Those numbers are still higher than what my leadership will approve. What else can you bring to the table if we commit to an extended term, or where can we trim the scope?"
    elif any(w in user_text_lower for w in ["experience", "project", "team", "architecture", "lead"]):
        reply = f"That sounds like a solid foundation. But tell me: when unexpected roadblocks hit that project, what was the toughest compromise you had to make between engineering perfection and delivery deadlines?"
    elif any(w in user_text_lower for w in ["plan", "timeline", "guarantee", "steps", "action"]):
        reply = f"Okay, that timeline is starting to make sense. If we agree to this roadmap, who will be my direct point of contact ensuring every single milestone is met without delay?"
    elif len(user_message.split()) < 5:
        reply = f"Could you elaborate on that? That's rather brief considering the stakes we're discussing here."
    else:
        reply = f"I hear your point regarding that. However, looking at our current constraints and priorities, how do you propose we address the immediate risks while keeping everyone aligned?"

    return {
        "reply": f"[{character_name}]: {reply}",
        "is_demo": True
    }


# ==========================================
# 3. EVALUATION
# ==========================================

def evaluate_simulation(
    category: str,
    scenario_title: str,
    user_objective: str,
    situation: str,
    character_name: str,
    character_role: str,
    messages: List[Dict[str, str]]
) -> Dict[str, Any]:
    """Evaluates the user's simulation performance using Gemini or detailed rubric."""

    # Count user messages
    user_msgs = [m.get("content", "") for m in messages if m.get("role") == "user"]
    num_exchanges = len(user_msgs)

    if is_configured() and num_exchanges > 0:
        transcript = "\n".join([f"{m.get('role', 'speaker').upper()}: {m.get('content', '')}" for m in messages])
        
        prompt = f"""
You are the expert evaluator for ScenarioLab AI.
Evaluate the user's performance in the following roleplay simulation:

Scenario: {scenario_title}
Category: {category}
Context: {situation}
AI Character: {character_name} ({character_role})
User's Objective: {user_objective}

Simulation Transcript:
{transcript}

Analyze the user's messages deeply based on:
1. Communication (articulation, empathy, tone)
2. Clarity (conciseness, structure, avoiding jargon/rambling)
3. Problem-solving (practicality of answers, overcoming obstacles, strategy)
4. Professionalism (composure under pressure, active listening, respect)

Generate a JSON object with EXACTLY this structure:
{{
  "overall_score": 85,
  "communication_score": 88,
  "clarity_score": 82,
  "problem_solving_score": 84,
  "professionalism_score": 90,
  "strengths": [
    "First specific strength observed in the conversation",
    "Second specific strength observed",
    "Third specific strength observed"
  ],
  "weaknesses": [
    "First concrete weakness or missed opportunity",
    "Second concrete weakness or missed opportunity",
    "Third concrete weakness or missed opportunity"
  ],
  "tips": [
    "Practical actionable tip 1 to use next time",
    "Practical actionable tip 2 to use next time",
    "Practical actionable tip 3 to use next time"
  ],
  "final_feedback": "A comprehensive 2-3 sentence summary evaluating their overall performance and progress.",
  "suggested_next": "Name of a recommended next simulation category or scenario to sharpen their skills"
}}
All scores must be integers between 0 and 100 based strictly on actual conversation evidence. Return ONLY valid JSON.
"""
        eval_result = _call_gemini_json(prompt)
        if eval_result and "overall_score" in eval_result:
            eval_result["is_demo"] = False
            return eval_result

    # Dynamic algorithmic evaluation for demo mode or fallback
    total_words = sum(len(m.split()) for m in user_msgs)
    avg_words = total_words / max(1, num_exchanges)

    # Heuristic scoring
    base_score = 70
    if num_exchanges >= 4:
        base_score += 10
    elif num_exchanges >= 2:
        base_score += 5
    else:
        base_score -= 10

    if avg_words >= 25:
        base_score += 8
    elif avg_words < 10:
        base_score -= 12

    comm = min(98, max(50, base_score + 4))
    clarity = min(96, max(48, base_score - 2))
    ps = min(95, max(45, base_score + 1))
    prof = min(99, max(55, base_score + 6))
    overall = int((comm + clarity + ps + prof) / 4)

    return {
        "overall_score": overall,
        "communication_score": comm,
        "clarity_score": clarity,
        "problem_solving_score": ps,
        "professionalism_score": prof,
        "strengths": [
            f"Maintained steady composure throughout {num_exchanges} dialogue exchanges.",
            "Demonstrated proactive willingness to address the core problem directly.",
            "Used respectful, constructive language despite the challenging scenario atmosphere."
        ],
        "weaknesses": [
            "Could introduce more quantitative data or concrete timelines in answers.",
            "Tended to react defensively before validating the other party's perspective.",
            "Missed an opportunity to ask strategic clarifying questions early on."
        ],
        "tips": [
            "Use the 'Acknowledge, Pivot, Solve' framework when handling tough objections.",
            "Quantify deliverables with specific metrics (e.g., 'within 48 hours', 'by 15%').",
            "Pause and summarize the character's key priorities before presenting counter-proposals."
        ],
        "final_feedback": f"Strong engagement in this {category} exercise! You demonstrated commendable composure and tackled the problem head-on. With deeper structured storytelling and firmer follow-up commitments, your real-world outcomes will be even more compelling.",
        "suggested_next": "Negotiation – Enterprise Contract Renewal",
        "is_demo": not is_configured()
    }
