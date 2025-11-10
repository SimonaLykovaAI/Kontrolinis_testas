# UAB Sveikata — savaitės treniruočių agentas (Streamlit)

Aplikacija sugeneruoja 7 dienų mankštos planą remiantis vartotojo amžiumi, sveikatos ypatumais, skiriamu laiku ir tikslu (numesti svorio / priaugti raumenų).

**Pastaba:** projektas testuotas ir veikia su **Ollama (lokaliai)**.  
OpenRouter integracija paruošta (API Key laukas), bet šiame darbe nenaudota.

## Supratimas / kaip kūriau

Šį projektą sudėliojau taip, kad atitiktų užduoties kriterijus ir būtų lengvai tikrinamas.  
- **Modelis iš failo**: `model.txt` leidžia be kodo keitimo perjungti `gemma3:1b/270m/4b`. Finalui nustatyta `gemma3:4b`.  
- **Dvi platformos**: Ollama (lokaliai, be API rakto) ir OpenRouter (su API raktu).  
- **Validacijos**: amžius ir treniruočių laikas – skaičiai; tikslas – du aiškūs pasirinkimai.  
- **Off-topic apsauga**: paprastas filtras + sistemos instrukcija, kad agentas atsakinėja tik treniruočių tema.  
- **Atsakymo struktūra**: D1–D7 su apšilimu, pagrindine dalimi ir atvėsimu; priverstinė pradžia „UAB Sveikata:“ ir pabaiga su atsakomybės sakiniu.  

**Ką gerinčiau:** atskirą validatorių modulį (pvz., Pydantic), automatinį testą, tikrinantį pradžios/pabaigos sakinius, ir plano eksportą į PDF/ICS.

---

## Kaip paleisti

1. Sukurk ir aktyvuok aplinką:

```bash
python -m venv .venv
# bash:
source .venv/Scripts/activate
