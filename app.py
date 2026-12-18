"""MedBuddy: a beginner-friendly medical education app powered by Streamlit and Groq."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import streamlit as st
from groq import Groq


APP_TITLE = "MedBuddy"
MODEL_CANDIDATES = ["openai/gpt-oss-120b", "llama-3.3-70b-versatile"]
NOTES_FILE = Path(__file__).with_name("study_notes.json")
SUBJECTS = ["Anatomy", "Physiology", "Biochemistry", "General Medical Science"]
TOPICS = {
    "Anatomy": ["Skeletal System", "Muscular System", "Nervous System", "Cardiovascular System", "Respiratory System", "Digestive System", "Urinary System"],
    "Physiology": ["Blood and Circulation", "Respiratory Physiology", "Digestive Physiology", "Renal Physiology", "Endocrine Physiology", "Nervous System Physiology", "Muscle Physiology"],
    "Biochemistry": ["Carbohydrates", "Proteins", "Lipids", "Enzymes", "Vitamins", "Metabolism", "Nucleic Acids"],
    "General Medical Science": ["Cells and Tissues", "Immunity", "Microbiology", "Pharmacology Principles", "Medical Terminology"],
}

# Concise offline material keeps the topic library useful even without an API key.
LEARNING_CONTENT: dict[str, dict[str, dict[str, Any]]] = {
    "Anatomy": {
        "Skeletal System": {"definition": "The body’s framework of bones, cartilage, ligaments, and joints.", "structures": "Axial skeleton (skull, vertebral column, ribs) and appendicular skeleton (limbs and girdles).", "functions": "Supports the body, protects organs, enables movement with muscles, stores minerals, and houses marrow for blood cell production.", "steps": ["Bone tissue remodels in response to loading and hormones.", "Joints connect bones and allow different ranges of movement.", "Muscles pull on bones through tendons to create movement."], "revision": "Adult skeleton: commonly described as 206 bones. Osteoblasts build bone; osteoclasts resorb it. Compact bone is dense; spongy bone contains trabeculae and marrow."},
        "Muscular System": {"definition": "The body’s contractile tissues: skeletal, cardiac, and smooth muscle.", "structures": "Skeletal muscle attaches to bones; cardiac muscle forms the heart; smooth muscle lines many hollow organs.", "functions": "Movement, posture, heat production, circulation, and movement of substances through organs.", "steps": ["A motor neuron releases acetylcholine at the neuromuscular junction.", "An action potential travels along the muscle membrane and triggers calcium release.", "Calcium enables actin and myosin interaction; ATP powers cross-bridge cycling."], "revision": "Skeletal muscle is voluntary and striated; cardiac is striated and involuntary; smooth is non-striated and involuntary."},
        "Nervous System": {"definition": "A communication network made up of the central and peripheral nervous systems.", "structures": "Brain and spinal cord (CNS); cranial nerves, spinal nerves, and ganglia (PNS).", "functions": "Detects internal and external changes, processes information, and coordinates responses.", "steps": ["Receptors detect a stimulus.", "Sensory pathways carry information to the CNS for integration.", "Motor pathways deliver a response to muscles or glands."], "revision": "The somatic division mainly controls voluntary skeletal muscle; autonomic pathways regulate many involuntary functions."},
        "Cardiovascular System": {"definition": "The heart, blood, and vessels that circulate blood around the body.", "structures": "Four-chambered heart, arteries, veins, capillaries, and blood.", "functions": "Transports oxygen, nutrients, hormones, and wastes; contributes to temperature regulation.", "steps": ["Right heart sends deoxygenated blood to the lungs.", "Pulmonary gas exchange adds oxygen to blood.", "Left heart pumps oxygenated blood through systemic circulation."], "revision": "Arteries carry blood away from the heart; veins carry it toward the heart. Capillaries are the main exchange vessels."},
        "Respiratory System": {"definition": "Organs and airways that move air and support gas exchange.", "structures": "Nose, pharynx, larynx, trachea, bronchi, lungs, alveoli, and respiratory muscles.", "functions": "Ventilation, oxygen uptake, carbon dioxide removal, and contribution to acid-base balance.", "steps": ["Inspiration expands the thorax and draws air into the lungs.", "Oxygen and carbon dioxide diffuse across the alveolar-capillary membrane.", "Expiration removes carbon dioxide-rich air."], "revision": "Alveoli provide a large, thin surface for diffusion. The diaphragm is the main muscle of quiet inspiration."},
        "Digestive System": {"definition": "The gastrointestinal tract and accessory organs that process food and absorb nutrients.", "structures": "Mouth, esophagus, stomach, small and large intestines, liver, pancreas, and gallbladder.", "functions": "Digestion, absorption, water recovery, and elimination of undigested material.", "steps": ["Mechanical and chemical digestion begin in the mouth and stomach.", "Most nutrient digestion and absorption occur in the small intestine.", "The large intestine absorbs water and forms stool."], "revision": "Bile helps emulsify fats; pancreatic enzymes digest carbohydrates, proteins, and lipids."},
        "Urinary System": {"definition": "The kidneys and urinary passages that make and transport urine.", "structures": "Kidneys, ureters, urinary bladder, and urethra.", "functions": "Waste excretion, fluid and electrolyte balance, acid-base regulation, and blood pressure support.", "steps": ["Nephrons filter plasma at the glomerulus.", "Tubules reabsorb needed water and solutes and secrete selected substances.", "Urine drains through collecting ducts, ureters, bladder, and urethra."], "revision": "Each kidney contains many nephrons. The nephron is the functional unit of the kidney."},
    },
    "Physiology": {
        "Blood and Circulation": {"definition": "Blood is a circulating connective tissue that transports substances and supports defense and hemostasis.", "structures": "Plasma, red cells, white cells, platelets, heart, and vessels.", "functions": "Gas and nutrient transport, immune defense, clotting, and distribution of heat.", "steps": ["The heart generates pressure to move blood through vessels.", "Capillaries exchange gases and solutes with tissues.", "Venous return brings blood back to the heart."], "revision": "Red cells contain hemoglobin; platelets participate in clot formation. Systemic and pulmonary circuits are connected in series."},
        "Respiratory Physiology": {"definition": "The processes of ventilation, gas exchange, transport, and control of breathing.", "structures": "Ventilatory muscles, airways, alveoli, pulmonary capillaries, and respiratory centers.", "functions": "Maintain oxygen delivery and carbon dioxide removal while helping regulate pH.", "steps": ["Pressure changes move air in and out of the lungs.", "Gases diffuse down partial-pressure gradients at the alveoli.", "Blood transports oxygen mainly bound to hemoglobin and carbon dioxide in several forms."], "revision": "Ventilation is air movement; respiration also includes gas exchange and cellular use of oxygen."},
        "Digestive Physiology": {"definition": "Coordinated motility, secretion, digestion, and absorption in the gastrointestinal tract.", "structures": "Enteric nerves, smooth muscle, glands, liver, pancreas, and intestinal mucosa.", "functions": "Break food into absorbable molecules and move them into blood or lymph.", "steps": ["Motility mixes and propels contents.", "Enzymes and secretions break macromolecules into smaller units.", "Intestinal surfaces absorb nutrients, water, and electrolytes."], "revision": "Peristalsis propels contents; segmentation mainly mixes them. Most absorption occurs in the small intestine."},
        "Renal Physiology": {"definition": "Kidney processes that filter blood and adjust urine composition.", "structures": "Glomerulus, proximal tubule, loop of Henle, distal tubule, and collecting duct.", "functions": "Control extracellular fluid, electrolytes, pH, waste removal, and contribute to blood pressure regulation.", "steps": ["Filtration moves water and small solutes into the nephron.", "Reabsorption returns needed substances to blood; secretion adds selected solutes to tubular fluid.", "Excretion removes the final urine from the body."], "revision": "Excretion = filtration − reabsorption + secretion. ADH increases collecting-duct water permeability."},
        "Endocrine Physiology": {"definition": "Hormone-based signaling from endocrine cells to target tissues.", "structures": "Hypothalamus, pituitary, thyroid, parathyroids, adrenals, pancreas, gonads, and other tissues.", "functions": "Regulates growth, metabolism, reproduction, stress responses, and internal balance.", "steps": ["A stimulus triggers hormone release.", "Hormone travels in blood or local fluid and binds a specific receptor.", "Target-cell response feeds back, often reducing further release."], "revision": "Negative feedback stabilizes many hormone systems. Water-soluble and lipid-soluble hormones signal differently."},
        "Nervous System Physiology": {"definition": "Electrical and chemical signaling used to detect, integrate, and respond to information.", "structures": "Neurons, synapses, sensory receptors, CNS, and autonomic pathways.", "functions": "Rapid communication, movement, sensation, cognition, and regulation of organs.", "steps": ["Ion gradients establish a resting membrane potential.", "An action potential propagates when threshold is reached.", "Neurotransmitter release communicates with the next cell."], "revision": "Myelin speeds conduction through saltatory conduction. Synapses may be excitatory or inhibitory."},
        "Muscle Physiology": {"definition": "The mechanisms by which muscle tissue produces force and movement.", "structures": "Sarcomeres, actin, myosin, calcium stores, ATP, and motor units.", "functions": "Movement, posture, heat, pumping blood, and propulsion through hollow organs.", "steps": ["Excitation raises intracellular calcium.", "Calcium permits myosin to bind actin.", "ATP-dependent cross-bridge cycling generates force; calcium removal supports relaxation."], "revision": "A motor unit is one motor neuron and the muscle fibers it controls. ATP is needed for cycling and relaxation."},
    },
    "Biochemistry": {
        "Carbohydrates": {"definition": "Molecules built from sugar units that serve as energy sources and structural components.", "structures": "Monosaccharides, disaccharides, and polysaccharides such as glucose, sucrose, glycogen, and starch.", "functions": "Rapid energy, energy storage, cell recognition, and structural roles.", "steps": ["Digestion breaks complex carbohydrates into monosaccharides.", "Absorbed sugars enter metabolic pathways such as glycolysis.", "Excess glucose can be stored as glycogen or converted into other molecules."], "revision": "Glycolysis converts glucose to pyruvate and yields ATP and NADH. Glycogen is a branched glucose storage polymer."},
        "Proteins": {"definition": "Polymers of amino acids connected by peptide bonds.", "structures": "Primary sequence folds into secondary, tertiary, and sometimes quaternary structure.", "functions": "Enzymes, transport, structure, signaling, movement, and immune defense.", "steps": ["Amino acids are joined by peptide bonds during translation.", "The chain folds based on sequence and chemical environment.", "Shape and interactions help determine protein function."], "revision": "Denaturation can disrupt higher-level structure and function without necessarily breaking peptide bonds."},
        "Lipids": {"definition": "A diverse group of mostly water-insoluble molecules, including fats, phospholipids, and steroids.", "structures": "Triglycerides, phospholipids, cholesterol, and fatty acids.", "functions": "Long-term energy storage, membranes, insulation, and hormone precursors.", "steps": ["Dietary lipids are emulsified by bile.", "Lipases hydrolyze triglycerides into absorbable components.", "Lipids are packaged into transport particles and distributed to tissues."], "revision": "Phospholipids are amphipathic and form bilayers. Fatty acid oxidation produces acetyl-CoA and reducing equivalents."},
        "Enzymes": {"definition": "Biological catalysts that speed reactions by lowering activation energy.", "structures": "A protein or RNA catalyst with an active site; some enzymes require cofactors.", "functions": "Control and accelerate biochemical reactions without being consumed overall.", "steps": ["Substrate binds the enzyme active site.", "The enzyme stabilizes the transition state and facilitates conversion.", "Products leave; the enzyme can catalyze another cycle."], "revision": "Temperature, pH, substrate concentration, and inhibitors affect activity. Enzymes do not change reaction equilibrium."},
        "Vitamins": {"definition": "Organic micronutrients needed in small amounts for normal biological functions.", "structures": "Fat-soluble vitamins A, D, E, K and water-soluble B vitamins and vitamin C.", "functions": "Coenzyme roles, vision, bone biology, antioxidant activity, and clotting support.", "steps": ["Dietary vitamins are absorbed and transported.", "Many B vitamins become coenzymes in metabolic reactions.", "Excess or deficiency effects depend on solubility, storage, and biological role."], "revision": "Fat-soluble vitamins can be stored more readily. Vitamin K participates in activation of several clotting proteins."},
        "Metabolism": {"definition": "The network of chemical reactions that obtains energy and builds or breaks down molecules.", "structures": "Pathways include glycolysis, citric acid cycle, oxidative phosphorylation, and biosynthesis.", "functions": "ATP production, precursor supply, storage, and maintenance of cellular function.", "steps": ["Catabolic pathways break down fuels and capture energy.", "ATP and reducing equivalents transfer usable energy.", "Anabolic pathways use energy and precursors to build cellular molecules."], "revision": "NADH and FADH2 carry electrons to oxidative phosphorylation. ATP couples energy-releasing and energy-requiring processes."},
        "Nucleic Acids": {"definition": "DNA and RNA are polymers of nucleotides that store, transmit, or use genetic information.", "structures": "Nucleotide bases, sugar, and phosphate; DNA is usually double-stranded, RNA often single-stranded.", "functions": "DNA stores hereditary information; RNA supports gene expression and protein synthesis.", "steps": ["DNA can be replicated before cell division.", "Transcription makes RNA from a DNA template.", "Translation reads messenger RNA to assemble a polypeptide."], "revision": "DNA uses thymine; RNA uses uracil. Complementary pairing supports accurate information transfer."},
    },
}

DICTIONARY = {
    "anemia": ("A lower-than-expected amount of oxygen-carrying red blood cells or hemoglobin.", "Example: Iron deficiency is one possible cause of anemia."),
    "artery": ("A blood vessel that carries blood away from the heart.", "Example: The aorta is the largest artery."),
    "capillary": ("A tiny blood vessel where gases, nutrients, and wastes can exchange with tissues.", "Example: Oxygen leaves capillaries to enter many tissues."),
    "homeostasis": ("The processes that help keep the body's internal conditions within a stable range.", "Example: Sweating helps regulate body temperature."),
    "metabolism": ("All the chemical reactions that occur in a living organism.", "Example: Breaking down glucose to release usable energy is part of metabolism."),
    "neuron": ("A nerve cell specialized to receive and transmit information.", "Example: Sensory neurons carry signals from receptors toward the central nervous system."),
    "pathogen": ("A microorganism or agent capable of causing infection or disease.", "Example: Some bacteria and viruses are pathogens."),
    "homeostasis": ("The processes that keep internal conditions within a workable range.", "Example: The body adjusts sweating to help regulate temperature."),
    "enzyme": ("A biological catalyst that speeds a chemical reaction without being used up overall.", "Example: Amylase helps digest starch."),
    "synapse": ("A junction where a neuron communicates with another cell.", "Example: Neurotransmitters cross many chemical synapses."),
}


def get_api_key() -> str | None:
    """Read the key from Streamlit secrets, with an environment variable for local flexibility."""
    try:
        value = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        value = ""
    return str(value or os.getenv("GROQ_API_KEY", "")).strip() or None


def ask_groq(system_prompt: str, user_prompt: str, *, json_mode: bool = False, max_tokens: int = 1800) -> str:
    """Call Groq securely and try the preferred model before the compatible fallback."""
    api_key = get_api_key()
    if not api_key or api_key == "your_groq_api_key_here":
        raise RuntimeError("Groq is not configured yet. Add GROQ_API_KEY in Streamlit Secrets to enable AI features.")
    client = Groq(api_key=api_key)
    errors: list[str] = []
    for model in MODEL_CANDIDATES:
        try:
            kwargs: dict[str, Any] = {
                "model": model,
                "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
                "temperature": 0.35,
                "max_tokens": max_tokens,
            }
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}
            response = client.chat.completions.create(**kwargs)
            result = response.choices[0].message.content
            if not result:
                raise ValueError("The AI returned an empty response.")
            return result.strip()
        except Exception as exc:
            errors.append(f"{model}: {exc}")
    # Keep technical details out of the page; avoid ever displaying credentials.
    raise RuntimeError("The AI service could not complete this request. Check the model availability, quota, and key in Streamlit Secrets, then try again.")


def load_notes() -> list[dict[str, str]]:
    """Load locally saved notes, returning an empty list if storage is unavailable."""
    if "notes" in st.session_state:
        return st.session_state.notes
    try:
        if NOTES_FILE.exists():
            data = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
            st.session_state.notes = data if isinstance(data, list) else []
        else:
            st.session_state.notes = []
    except (OSError, json.JSONDecodeError):
        st.session_state.notes = []
        st.session_state.notes_storage_error = True
    return st.session_state.notes


def save_notes_to_disk() -> None:
    """Persist notes in the app folder when the hosting environment permits writes."""
    try:
        NOTES_FILE.write_text(json.dumps(st.session_state.notes, ensure_ascii=False, indent=2), encoding="utf-8")
        st.session_state.notes_storage_error = False
    except OSError:
        st.session_state.notes_storage_error = True


def valid_mcqs(data: Any, expected_count: int) -> list[dict[str, Any]]:
    """Validate AI quiz structure and ensure each item has four distinct options and one answer."""
    if isinstance(data, dict):
        data = data.get("questions")
    if not isinstance(data, list) or len(data) != expected_count:
        raise ValueError("The question set did not contain the requested number of questions.")
    cleaned = []
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("A question had an invalid format.")
        question = item.get("question")
        options = item.get("options")
        answer = item.get("answer")
        explanation = item.get("explanation")
        if not isinstance(question, str) or not question.strip():
            raise ValueError("A question was missing its text.")
        if not isinstance(options, dict) or any(letter not in options or not isinstance(options[letter], str) or not options[letter].strip() for letter in "ABCD"):
            raise ValueError("Each question must have four labeled options.")
        if len({options[k].strip().casefold() for k in "ABCD"}) != 4:
            raise ValueError("A question contained duplicate options.")
        answer = str(answer).strip().upper()
        if answer not in "ABCD" or len(answer) != 1:
            raise ValueError("A question must have exactly one correct option labeled A, B, C, or D.")
        if not isinstance(explanation, str) or not explanation.strip():
            raise ValueError("Each question needs an explanation.")
        cleaned.append({"question": question.strip(), "options": {k: options[k].strip() for k in "ABCD"}, "answer": answer, "explanation": explanation.strip()})
    return cleaned


def valid_flashcards(data: Any) -> list[dict[str, str]]:
    """Validate a generated flashcard list before it is shown."""
    if isinstance(data, dict):
        data = data.get("flashcards")
    if not isinstance(data, list) or not 1 <= len(data) <= 20:
        raise ValueError("The flashcard set has an invalid length.")
    result = []
    for card in data:
        if not isinstance(card, dict) or not all(isinstance(card.get(k), str) and card[k].strip() for k in ("front", "back")):
            raise ValueError("A flashcard was missing its question or answer.")
        result.append({"front": card["front"].strip(), "back": card["back"].strip()})
    return result


def init_state() -> None:
    defaults = {"buddy_messages": [], "quiz": [], "quiz_answers": {}, "quiz_index": 0, "quiz_submitted": False, "flashcards": [], "flashcard_index": 0, "show_flash_answer": False}
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_styles() -> None:
    st.markdown("""
    /* Make explanations and body text darker */
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li,
.stApp [data-testid="stChatMessage"] p {
    color: #263746 !important;
}

/* Improve readability of captions */
.stApp [data-testid="stCaptionContainer"] {
    color: #465967 !important;
}
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
      :root { --navy:#16324f; --blue:#3478a8; --teal:#168b82; --pale:#eef7fb; --ink:#263746; }
      html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--ink); }
      .stApp { background:linear-gradient(180deg,#f5fbfd 0%,#f8fbfc 240px,#fff 620px); }
      h1,h2,h3 { font-family:'Manrope',sans-serif!important;color:var(--navy)!important;letter-spacing:-.03em; }
      [data-testid="stSidebar"] { background:#f0f8fb; border-right:1px solid #dcecf1; }
      [data-testid="stSidebar"] h1 { font-size:1.3rem; }
      .hero { padding:2.2rem 2rem; border-radius:24px; background:linear-gradient(120deg,#e3f4fb,#e8f7f3); border:1px solid #d6ebed; margin:0 0 1.2rem; }
      .hero h1 {font-size:2.5rem;margin:0 0 .2rem}.eyebrow {color:#168b82;text-transform:uppercase;letter-spacing:.12em;font-size:.75rem;font-weight:700}.muted {color:#687987}
      .med-card { background:#fff;border:1px solid #e2edf1;border-radius:18px;padding:1.1rem 1.25rem;margin:.35rem 0 .75rem;box-shadow:0 6px 22px rgba(35,81,105,.045); }
      .stat {background:#fff;border:1px solid #dfedf1;border-radius:15px;padding:1rem;text-align:center}.stat b{font-size:1.45rem;color:#168b82}
      .stButton>button {border-radius:10px;border:1px solid #d3e6eb;font-weight:600;transition:.15s}
      .stButton>button[kind="primary"] {background:#168b82;border-color:#168b82;color:white}
      div[data-testid="stMetric"] {background:#fff;border:1px solid #e2edf1;border-radius:14px;padding:.8rem}
      .disclaimer {background:#f0f8fb;border-left:4px solid #56aab2;padding:.8rem 1rem;border-radius:8px;color:#435967;font-size:.86rem}
      .flash-front {padding:2.2rem 1.5rem;text-align:center;background:#f1f8fb;border:1px solid #dcecf1;border-radius:18px;min-height:145px;display:flex;flex-direction:column;justify-content:center}
      @media(max-width:700px){.hero{padding:1.4rem}.hero h1{font-size:2rem}}
    </style>
    """, unsafe_allow_html=True)


def page_header(eyebrow: str, title: str, subtitle: str = "") -> None:
    st.markdown(f'<div class="eyebrow">{eyebrow}</div><h1>{title}</h1>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<p class="muted">{subtitle}</p>', unsafe_allow_html=True)


def render_home() -> None:
    st.markdown('<div class="hero"><div class="eyebrow">Your Personal Medical Learning Companion</div><h1>Learn medicine, one clear concept at a time.</h1><p class="muted">Welcome to MedBuddy — a calm, supportive study space for exploring anatomy, physiology, biochemistry, and more.</p></div>', unsafe_allow_html=True)
    cols = st.columns(4)
    for col, (emoji, name, detail) in zip(cols, [("🧠", "Study Buddy", "Ask questions and explore concepts"), ("📝", "MCQ Quiz", "Practice and review your answers"), ("🗂️", "Flashcards", "Recall key terms and facts"), ("📒", "Study Notes", "Save your own revision notes")]):
        with col:
            st.markdown(f'<div class="med-card"><div style="font-size:1.5rem">{emoji}</div><b>{name}</b><div class="muted" style="font-size:.85rem">{detail}</div></div>', unsafe_allow_html=True)
    st.subheader("Explore the foundations")
    c1, c2, c3 = st.columns(3)
    for col, subject, desc in [(c1, "Anatomy", "Explore the structures of the human body."), (c2, "Physiology", "Understand how body systems work."), (c3, "Biochemistry", "Make molecules and metabolism easier to learn.")]:
        with col:
            st.markdown(f'<div class="med-card"><h3>{subject}</h3><p class="muted">{desc}</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="disclaimer">📘 <b>Educational use:</b> MedBuddy supports learning only. It does not provide diagnosis, prescriptions, or treatment advice and does not replace a qualified healthcare professional.</div>', unsafe_allow_html=True)


def render_buddy() -> None:
    page_header("AI MEDICAL STUDY BUDDY", "What would you like to learn today?", "Choose a subject and explanation style, then ask your question. Your chat stays in this browser session.")
    a, b = st.columns(2)
    with a:
        subject = st.selectbox("Subject", SUBJECTS, key="buddy_subject")
    with b:
        mode = st.selectbox("Explanation mode", ["Simple", "Detailed", "Exam Preparation"], key="buddy_mode")
    with st.form("buddy_form", clear_on_submit=True):
        prompt = st.text_input("Your question", placeholder="e.g., How does an action potential travel along a neuron?")
        submitted = st.form_submit_button("Ask MedBuddy", type="primary")
    if submitted and prompt.strip():
        st.session_state.buddy_messages.append({"role": "user", "content": prompt.strip()})
        with st.spinner("Preparing a clear explanation…"):
            try:
                system = f"You are MedBuddy, a supportive medical educator. Topic area: {subject}. Mode: {mode}. Give accurate educational information, define terms, use examples, explain processes step by step, and end with important revision points. Avoid diagnosis, prescriptions, and personalized treatment advice. If relevant, note uncertainty."
                reply = ask_groq(system, prompt.strip(), max_tokens=2200)
            except Exception as exc:
                # Give useful local content when a matching library topic is recognized.
                reply = fallback_explanation(subject, prompt.strip())
                if not reply:
                    reply = f"I couldn't reach the AI service right now. {friendly_error(exc)}\n\nTry a topic from the Anatomy, Physiology, or Biochemistry pages, where starter notes are available offline."
            st.session_state.buddy_messages.append({"role": "assistant", "content": reply})
    for message in st.session_state.buddy_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    if st.session_state.buddy_messages and st.button("Clear this chat"):
        st.session_state.buddy_messages = []
        st.rerun()


def friendly_error(exc: Exception) -> str:
    text = str(exc)
    if "not configured" in text:
        return "AI is not configured yet; the built-in learning material still works."
    return "Please check your connection, quota, and the app's private Groq secret."


def fallback_explanation(subject: str, prompt: str) -> str | None:
    pool = LEARNING_CONTENT.get(subject, {})
    low = prompt.casefold()
    for topic, data in pool.items():
        if topic.casefold() in low or any(word in low for word in topic.casefold().split()):
            return format_topic(topic, data)
    return None


def format_topic(topic: str, data: dict[str, Any]) -> str:
    steps = "\n".join(f"{i}. {step}" for i, step in enumerate(data["steps"], 1))
    return f"### {topic}\n\n**Definition**\n{data['definition']}\n\n**Important structures**\n{data['structures']}\n\n**Functions**\n{data['functions']}\n\n**Step by step**\n{steps}\n\n**Revision notes**\n{data['revision']}"


def render_topic_page(subject: str) -> None:
    page_header(f"{subject.upper()} LIBRARY", f"{subject} made clearer", "Select a topic for a concise explanation, key structures, functions, and revision notes.")
    topics = list(LEARNING_CONTENT[subject])
    topic = st.selectbox("Choose a topic", topics, key=f"topic_{subject}")
    data = LEARNING_CONTENT[subject][topic]
    st.markdown(f'<div class="med-card"><div class="eyebrow">{subject.upper()}</div><h2>{topic}</h2><p><b>Definition</b><br>{data["definition"]}</p><p><b>Important structures</b><br>{data["structures"]}</p><p><b>Functions</b><br>{data["functions"]}</p></div>', unsafe_allow_html=True)
    st.subheader("How it works")
    for i, step in enumerate(data["steps"], 1):
        st.markdown(f"**{i}.** {step}")
    st.info(f"**Revision notes:** {data['revision']}")
    if st.button(f"Ask AI to expand: {topic}", key=f"expand_{subject}"):
        with st.spinner("Expanding this topic…"):
            try:
                answer = ask_groq("You are a careful medical educator. Explain the topic for students with definitions, examples, important points, and numbered steps. Do not diagnose or prescribe.", f"Expand this {subject} topic: {topic}", max_tokens=1800)
                st.session_state[f"expanded_{subject}"] = answer
            except Exception as exc:
                st.warning(f"{friendly_error(exc)} Showing the built-in explanation above.")
    if st.session_state.get(f"expanded_{subject}"):
        st.markdown(st.session_state[f"expanded_{subject}"])


def render_quiz() -> None:
    page_header("ACTIVE RECALL", "MCQ Quiz Generator", "Create a practice quiz, answer one question at a time, then review the score and explanations.")
    if not st.session_state.quiz:
        c1, c2 = st.columns(2)
        with c1:
            subject = st.selectbox("Subject", SUBJECTS, key="quiz_subject")
            topic = st.selectbox("Topic", TOPICS[subject], key="quiz_topic")
        with c2:
            difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], key="quiz_difficulty")
            count = st.selectbox("Number of questions", [5, 10, 15, 20], key="quiz_count")
        if st.button("Generate quiz", type="primary"):
            with st.spinner(f"Creating {count} {difficulty.lower()} questions…"):
                try:
                    schema = '{"questions":[{"question":"...","options":{"A":"...","B":"...","C":"...","D":"..."},"answer":"A","explanation":"..."}]}'
                    raw = ask_groq("Create accurate medical education MCQs. Return only valid JSON matching the requested structure. Each item must have exactly four distinct options A-D, one correct answer letter, and a short educational explanation. Avoid diagnosis or treatment advice.", f"Make exactly {count} {difficulty} questions about {topic} in {subject}. JSON schema: {schema}", json_mode=True, max_tokens=min(12000, 500 + count * 260))
                    quiz = valid_mcqs(json.loads(raw), count)
                except Exception as exc:
                    # A compact, validated starter quiz is used offline; pad with variations for requested lengths.
                    try:
                        quiz = offline_quiz(subject, topic, count)
                        st.info("AI is unavailable, so this practice quiz uses built-in questions where available.")
                    except Exception:
                        st.error(f"Quiz generation failed validation. {friendly_error(exc)} Please try again.")
                        return
                st.session_state.quiz = quiz
                st.session_state.quiz_answers = {}
                st.session_state.quiz_index = 0
                st.session_state.quiz_submitted = False
                st.rerun()
        return
    quiz = st.session_state.quiz
    n = len(quiz)
    idx = st.session_state.quiz_index
    st.progress((idx + 1) / n, text=f"Question {idx + 1} of {n}")
    item = quiz[idx]
    st.markdown(f'<div class="med-card"><div class="eyebrow">QUESTION {idx + 1}</div><h3>{item["question"]}</h3></div>', unsafe_allow_html=True)
    selected = st.session_state.quiz_answers.get(idx)
    if not st.session_state.quiz_submitted:
        chosen = st.radio("Choose one answer", list("ABCD"), format_func=lambda letter: f"{letter}. {item['options'][letter]}", index=list("ABCD").index(selected) if selected else None, key=f"quiz_answer_{idx}", label_visibility="collapsed")
        if chosen:
            st.session_state.quiz_answers[idx] = chosen
    else:
        for letter in "ABCD":
            st.markdown(("✅ **" if letter == item["answer"] else ("🔘 **" if st.session_state.quiz_answers.get(idx) == letter else "")) + f"{letter}. {item['options'][letter]}" + ("**" if letter == item["answer"] or st.session_state.quiz_answers.get(idx) == letter else ""))
        st.info(f"**Explanation:** {item['explanation']}")
    nav1, nav2, nav3 = st.columns([1, 1, 2])
    with nav1:
        if st.button("← Previous", disabled=idx == 0):
            st.session_state.quiz_index -= 1
            st.rerun()
    with nav2:
        if idx < n - 1:
            if st.button("Next →"):
                st.session_state.quiz_index += 1
                st.rerun()
    with nav3:
        if not st.session_state.quiz_submitted:
            label = "Submit quiz" if idx == n - 1 else "Submit now"
            if st.button(label, type="primary"):
                if len(st.session_state.quiz_answers) < n:
                    st.warning("Answer every question before submitting.")
                else:
                    st.session_state.quiz_submitted = True
                    st.rerun()
        else:
            if st.button("Restart quiz", type="primary"):
                for key in ("quiz", "quiz_answers"):
                    st.session_state[key] = [] if key == "quiz" else {}
                st.session_state.quiz_index = 0
                st.session_state.quiz_submitted = False
                st.rerun()
    if st.session_state.quiz_submitted:
        score = sum(st.session_state.quiz_answers.get(i) == q["answer"] for i, q in enumerate(quiz))
        st.markdown(f"### Final score: {score} / {n} ({score / n * 100:.0f}%)")
        with st.expander("Review all correct answers and explanations", expanded=True):
            for i, q in enumerate(quiz, 1):
                st.markdown(f"**{i}. {q['question']}**  \nYour answer: {st.session_state.quiz_answers.get(i - 1)} · Correct: {q['answer']}  \n{q['explanation']}")


def offline_quiz(subject: str, topic: str, count: int) -> list[dict[str, Any]]:
    data = LEARNING_CONTENT.get(subject, {}).get(topic)
    if not data:
        # General science gets a reliable general question bank.
        data = {"definition": "The central nervous system consists of the brain and spinal cord.", "structures": "Brain and spinal cord.", "functions": "Integrates sensory information and coordinates responses.", "steps": ["A receptor detects a change.", "Sensory information reaches the central nervous system.", "Motor output carries a response to an effector."], "revision": "The CNS consists of brain and spinal cord."}
    questions = [
        {"question": f"Which statement best describes {topic}?", "options": {"A": data["definition"], "B": "A hormone that acts only in the digestive tract", "C": "A type of dietary vitamin", "D": "A structure found only in plants"}, "answer": "A", "explanation": data["definition"]},
        {"question": f"Which is an important point about {topic}?", "options": {"A": "It has no role in normal body function", "B": data["revision"], "C": "It exists only during childhood", "D": "It is unrelated to other body systems"}, "answer": "B", "explanation": data["revision"]},
        {"question": f"Which option names an important structure or component of {topic}?", "options": {"A": "A mineral found only in bone", "B": "A skin pigment", "C": data["structures"], "D": "A bacterial species"}, "answer": "C", "explanation": data["structures"]},
        {"question": f"Which sequence best summarizes a process related to {topic}?", "options": {"A": "Response → stimulus → integration", "B": "No sequence is involved", "C": "Storage → digestion → no absorption", "D": "" + " → ".join(data["steps"])}, "answer": "D", "explanation": "\n".join(f"{i+1}. {s}" for i, s in enumerate(data["steps"]))},
        {"question": f"Which is a key function of {topic}?", "options": {"A": data["functions"], "B": "Producing sunlight", "C": "Converting bones into air", "D": "Preventing all changes in the body"}, "answer": "A", "explanation": data["functions"]},
    ]
    # Rephrase safely to fill longer offline quizzes while retaining one unambiguous correct answer.
    while len(questions) < count:
        base = questions[len(questions) % 5]
        copy = dict(base)
        copy["question"] = f"Review {len(questions) + 1}: {base['question']}"
        questions.append(copy)
    return valid_mcqs(questions[:count], count)


def render_flashcards() -> None:
    page_header("QUICK REVIEW", "Medical Flashcards", "Generate question-and-answer cards and test your recall.")
    if not st.session_state.flashcards:
        c1, c2 = st.columns(2)
        with c1:
            subject = st.selectbox("Subject", SUBJECTS, key="flash_subject")
        with c2:
            topic = st.selectbox("Topic", TOPICS[subject], key="flash_topic")
        if st.button("Generate flashcards", type="primary"):
            with st.spinner("Preparing your cards…"):
                try:
                    raw = ask_groq("Create concise medical study flashcards. Return valid JSON only with a flashcards array, each item containing front and back strings. Educational content only; no personalized care advice.", f"Create 10 question-and-answer flashcards about {topic} in {subject}.", json_mode=True, max_tokens=3500)
                    cards = valid_flashcards(json.loads(raw))
                except Exception:
                    cards = offline_flashcards(subject, topic)
                    st.info("AI is unavailable, so these cards use the built-in topic notes.")
                st.session_state.flashcards = cards
                st.session_state.flashcard_index = 0
                st.session_state.show_flash_answer = False
                st.rerun()
        return
    cards = st.session_state.flashcards
    idx = st.session_state.flashcard_index
    card = cards[idx]
    st.caption(f"Card {idx + 1} of {len(cards)}")
    st.markdown(f'<div class="flash-front"><div class="eyebrow">QUESTION / TERM</div><h3>{card["front"]}</h3></div>', unsafe_allow_html=True)
    if st.session_state.show_flash_answer:
        st.success(card["back"])
    elif st.button("Show answer", type="primary"):
        st.session_state.show_flash_answer = True
        st.rerun()
    left, right, reset = st.columns([1, 1, 2])
    with left:
        if st.button("← Previous", disabled=idx == 0):
            st.session_state.flashcard_index -= 1
            st.session_state.show_flash_answer = False
            st.rerun()
    with right:
        if st.button("Next →", disabled=idx >= len(cards) - 1):
            st.session_state.flashcard_index += 1
            st.session_state.show_flash_answer = False
            st.rerun()
    with reset:
        if st.button("Choose another topic"):
            st.session_state.flashcards = []
            st.session_state.flashcard_index = 0
            st.rerun()


def offline_flashcards(subject: str, topic: str) -> list[dict[str, str]]:
    data = LEARNING_CONTENT.get(subject, {}).get(topic)
    if not data:
        return [{"front": f"What is {topic}?", "back": "A topic in general medical science. Review the AI Study Buddy for a detailed explanation when AI is available."}]
    return [
        {"front": f"Define {topic}.", "back": data["definition"]},
        {"front": f"Name important structures in {topic}.", "back": data["structures"]},
        {"front": f"What are the main functions of {topic}?", "back": data["functions"]},
        {"front": f"What is one important revision point about {topic}?", "back": data["revision"]},
        *[{"front": f"Step {i+1} in a process related to {topic}?", "back": step} for i, step in enumerate(data["steps"])],
    ]


def render_dictionary() -> None:
    page_header("PLAIN LANGUAGE", "Medical Terminology Dictionary", "Search sample terms or ask AI to explain a term in simple language.")
    term = st.text_input("Search a medical term", placeholder="Try homeostasis, neuron, or enzyme")
    samples = st.columns(5)
    for col, sample in zip(samples, list(DICTIONARY)[:5]):
        with col:
            if st.button(sample.title(), key=f"sample_{sample}"):
                st.session_state.dictionary_term = sample
    term = st.session_state.get("dictionary_term", term).strip()
    if term:
        entry = DICTIONARY.get(term.casefold())
        if entry:
            st.markdown(f'<div class="med-card"><h3>{term.title()}</h3><p>{entry[0]}</p><p class="muted"><b>Example:</b> {entry[1].removeprefix("Example: ")}</p></div>', unsafe_allow_html=True)
        else:
            st.info("This term is not in the sample dictionary. Ask MedBuddy for a simple educational explanation.")
            if st.button("Explain this term with AI", type="primary"):
                with st.spinner("Looking up a clear explanation…"):
                    try:
                        result = ask_groq("Explain medical terminology in simple, accurate educational language. Give a brief definition and a short example. Do not give diagnosis or treatment advice.", f"Explain the medical term: {term}", max_tokens=500)
                        st.session_state.dictionary_result = (term, result)
                    except Exception as exc:
                        st.warning(f"{friendly_error(exc)}")
            result = st.session_state.get("dictionary_result")
            if result and result[0].casefold() == term.casefold():
                st.markdown(f'<div class="med-card"><h3>{term.title()}</h3>{result[1]}</div>', unsafe_allow_html=True)


def render_notes() -> None:
    page_header("YOUR REVISION SPACE", "My Study Notes", "Save personal study notes in this app's local JSON file.")
    notes = load_notes()
    if st.session_state.get("notes_storage_error"):
        st.warning("The app could not access its local note file. Notes may remain only in this session.")
    with st.form("note_form", clear_on_submit=True):
        title = st.text_input("Note title", placeholder="e.g., Cardiac cycle summary")
        subject = st.selectbox("Subject", SUBJECTS, key="note_subject")
        content = st.text_area("Note content", height=150, placeholder="Write your key ideas, questions, or revision summary…")
        save = st.form_submit_button("Save note", type="primary")
    if save:
        if not title.strip() or not content.strip():
            st.error("Add both a title and note content before saving.")
        else:
            st.session_state.notes.append({"title": title.strip(), "subject": subject, "content": content.strip()})
            save_notes_to_disk()
            st.success("Your note is saved.")
            st.rerun()
    st.subheader("Saved notes")
    if not st.session_state.notes:
        st.info("No notes yet. Create your first note above and it will appear here.")
    else:
        for i, note in enumerate(st.session_state.notes):
            with st.expander(f"{note.get('title', 'Untitled')} · {note.get('subject', 'General')}"):
                st.write(note.get("content", ""))
                if st.button("Delete note", key=f"delete_note_{i}"):
                    st.session_state.notes.pop(i)
                    save_notes_to_disk()
                    st.rerun()
    st.caption("Storage note: locally, notes are kept in study_notes.json beside app.py. On Streamlit Community Cloud, the app's local filesystem can reset when the app restarts or redeploys; this simple setup is not a permanent backup. Download or copy important notes elsewhere.")


def main() -> None:
    st.set_page_config(page_title="MedBuddy | Medical Study Assistant", page_icon="🩺", layout="wide", initial_sidebar_state="expanded")
    render_styles()
    init_state()
    with st.sidebar:
        st.markdown("# 🩺 MedBuddy")
        st.caption("Your Personal Medical Learning Companion")
        page = st.radio("Navigate", ["Home", "AI Study Buddy", "Anatomy", "Physiology", "Biochemistry", "MCQ Quiz", "Flashcards", "Medical Dictionary", "My Study Notes"], label_visibility="collapsed")
        st.markdown("---")
        st.markdown('<div class="disclaimer">Educational tool only. Not medical advice.</div>', unsafe_allow_html=True)
    if page == "Home":
        render_home()
    elif page == "AI Study Buddy":
        render_buddy()
    elif page in ("Anatomy", "Physiology", "Biochemistry"):
        render_topic_page(page)
    elif page == "MCQ Quiz":
        render_quiz()
    elif page == "Flashcards":
        render_flashcards()
    elif page == "Medical Dictionary":
        render_dictionary()
    elif page == "My Study Notes":
        render_notes()
    st.markdown("<br>", unsafe_allow_html=True)
    st.caption("MedBuddy is an educational tool and does not replace professional medical advice.")


if __name__ == "__main__":
    main()
