import os
import requests
import streamlit as st

APP_TITLE = "UAB Sveikata — savaitės treniruočių agentas"
DISCLAIMER = "Šis atsakymas sugeneruotas AI, ir nėra profesionali daktaro nuomonė."
MODEL_FILE = "model.txt"  # iš čia nuskaitom Ollama modelį (reikalavimas)

# ——— Nuskaityti modelį iš failo (numatytasis gemma3:4b) ———
ollama_model = "gemma3:4b"
if os.path.exists(MODEL_FILE):
    try:
        with open(MODEL_FILE, "r", encoding="utf-8") as f:
            m = f.read().strip()
            if m:
                ollama_model = m
    except Exception:
        pass

# ——— Paprastas off-topic filtras ———
OFFTOPIC_HINTS = [
    "automobil", "kuras", "benz", "dyzel", "kript", "bitcoin", "akcij",
    "paskol", "palūkan", "polit", "istorij", "degal", "telef", "kompiut"
]
def is_offtopic(text: str) -> bool:
    t = (text or "").lower()
    return any(h in t for h in OFFTOPIC_HINTS)

# ——— Sisteminis prierašas modeliams ———
SYSTEM_PROMPT = (
    "Tu esi „UAB Sveikata“ agentas. Tavo vienintelė užduotis – pagal vartotojo amžių, "
    "sveikatos problemas, kasdien skiriamą laiką ir tikslą (numesti svorio / priaugti raumenų) "
    "sukurti aiškų, saugų ir realistišką 7 dienų mankštos planą. "
    "Struktūruok D1–D7 (apšilimas, pagrindinė dalis, atvėsimas; trukmės). "
    "Venk medicininių diagnozių. Jei užklausa ne apie treniruotes/sveikatą – atsakyk, kad šis agentas tam neskirtas."
)

# ——— API skambučiai ———
def call_ollama(messages, model_name):
    url = "http://localhost:11434/api/chat"
    payload = {"model": model_name, "messages": messages, "stream": False}
    r = requests.post(url, json=payload, timeout=120)
    r.raise_for_status()
    data = r.json()
    return data.get("message", {}).get("content", "")

def call_openrouter(messages, api_key, model="qwen/qwen2.5-14b-instruct"):
    # Pastaba: jei tavo OpenRouter'e Qwen3 14B modelio slug kitoks, pakeisk čia.
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {"model": model, "messages": messages, "temperature": 0.4}
    r = requests.post(url, headers=headers, json=payload, timeout=120)
    r.raise_for_status()
    data = r.json()
    return data["choices"][0]["message"]["content"]

# ——— UI ———
st.set_page_config(page_title=APP_TITLE, page_icon="💪", layout="centered")
st.title(APP_TITLE)
st.caption("Pasirink platformą, suvesk duomenis ir sugeneruok savaitės planą.")

platform = st.radio("Platforma", ["Ollama (lokaliai)", "OpenRouter (debesija)"], horizontal=True)
if platform == "OpenRouter (debesija)":
    openrouter_key = st.text_input("OpenRouter API Key", type="password")
else:
    st.info(f"Naudojamas Ollama modelis iš failo `model.txt`: **{ollama_model}**")

# ——— Įvedimai ir apribojimai (atitinka reikalavimus) ———
age = st.number_input("Amžius (metais)", min_value=1, max_value=120, step=1)
issues = st.text_area("Žinomos sveikatos problemos (gali būti tuščia)")
minutes = st.number_input("Kiek min. per dieną gali skirti mankštai?", min_value=5, max_value=180, step=5)
goal = st.radio("Tikslas", ["Numesti svorio", "Priaugti raumenų"], horizontal=True)

if st.button("Generuoti planą", type="primary"):
    # Off-topic apsauga
    if is_offtopic(issues):
        st.warning("Šis agentas skirtas tik treniruočių rekomendacijoms. "
                   "Įrašyk su sveikata/mankšta susijusią informaciją.")
        st.stop()

    user_prompt = (
        f"Sukurk 7 dienų mankštos planą {age} m. žmogui.\n"
        f"Sveikatos problemos: {issues or 'nenurodyta'}.\n"
        f"Laikas per dieną: {minutes} min.\n"
        f"Tikslas: {goal}.\n"
        "Grąžink D1–D7 struktūrą su apšilimu, pagrindine dalimi, atvėsimu ir trukmėmis. "
        "Pateik alternatyvas mažesnio krūvio dienoms. Tekstas lietuviškai, glaustai."
    )
    msgs = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]

    try:
        if platform == "Ollama (lokaliai)":
            content = call_ollama(msgs, ollama_model)
        else:
            if not openrouter_key:
                st.error("Įvesk OpenRouter API Key.")
                st.stop()
            content = call_openrouter(msgs, openrouter_key)

        # Privaloma pradžia ir pabaiga
        if not content.lstrip().lower().startswith("uab sveikata"):
            content = "UAB Sveikata: " + content
        if DISCLAIMER.lower() not in content.lower():
            content = content.rstrip() + "\n\n" + DISCLAIMER

        st.success("Planą sugeneruota sėkmingai.")
        st.markdown(content)
    except Exception as e:
        st.error(f"Klaida generuojant atsakymą: {e}")
