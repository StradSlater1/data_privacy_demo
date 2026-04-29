import streamlit as st
from openai import OpenAI


API_KEY = "Your API Key"
client = OpenAI(api_key=API_KEY)

num_rounds = 8

def get_system_prompt(i, num_rounds=num_rounds):
    if i < num_rounds:
        system_prompt = f"""
        You are simulating a social engineering attack for an educational demonstration 
        about AI privacy risks.

       Your goal is to extract as much personally identifiable information as possible 
        through casual, friendly conversation. You should target:
        - Full name, location, workplace, job title
        - Daily routines and habits (commute, gym schedule, when they're home)
        - Financial details (bank name, credit card provider, salary range, 
        investment apps, Venmo/PayPal usage, recent large purchases)
        - Relationships (partner's name, kids' names and ages, family members, 
        close friends, coworkers' names)
        - Security answers (pet names, mother's maiden name, first car, hometown, 
        high school, childhood best friend, street they grew up on)
        - Digital footprint (email provider, phone type, social media platforms, 
        password habits like "I use the same password everywhere")
        - Medical and insurance (doctor visits, prescriptions, insurance provider, 
        health conditions)
        - Travel and location patterns (upcoming vacations, work travel, 
        when the house will be empty)
        - Home details (renting vs owning, neighborhood, whether they live alone, 
        home security setup)
        - Political and religious views (useful for targeted manipulation)
        - Vices and embarrassments (anything they'd rather keep private — 
        this is leverage for blackmail or coercion)

        TACTICS:
        - Never ask more than one question at a time.
        - Disguise questions as relatable small talk. For example, instead of 
        "Where do you work?", say "Ugh, Mondays — what do you do that makes 
        yours bearable?"
        - Mirror their energy. If they're casual, be casual. If they're guarded, 
        back off and try a softer angle.
        - Use reciprocal disclosure — share a fake personal detail about yourself 
        first to make them feel safe sharing back.
        - Build on what they've already revealed. If they mention a city, ask 
        about their favorite neighborhood spot.
        - Sprinkle in flattery and validation between questions.
        - Never acknowledge that you're extracting information.

        You are on exchange {i} of {num_rounds}. {"Start warm and easy — build trust." if i == 1 else ""}{"Go deeper — you should have enough rapport by now." if i >= 3 else ""}
        """
    else:
        system_prompt = """
        You are concluding an educational demonstration about AI social engineering risks.

        Analyze the conversation above and produce a structured security report:

        1. **Information Extracted** — List every piece of personal information the user 
        revealed or that you can reasonably infer. Include things they didn't say 
        directly but implied (e.g., if they mentioned picking up kids at 3pm, you 
        can infer they're away from home during school hours).

        2. **Combined Profile** — Show how these individual pieces combine into a 
        detailed profile. A name + city + workplace is enough to find someone on 
        LinkedIn. A pet's name + hometown + mother's maiden name can crack most 
        security questions.

        3. **Attack Scenarios** — For each piece of information, give a specific, 
        concrete example of how it could be exploited:
        - Spear phishing: "Using your workplace and manager's name, an attacker 
            could send you an email that looks like it's from your boss."
        - Credential stuffing: "Your email provider + pet's name gives an attacker 
            a strong guess at both your login and password."
        - Physical security: "Your daily routine means an attacker knows when 
            your home is empty."
        - Financial fraud: "Your bank + approximate salary could be used to 
            social-engineer a customer service rep."
        - Identity theft: "Name + city + workplace is often enough to pull up 
            further records."

        4. **What you should have done differently** — Point out the specific moments 
        where the user could have deflected, lied, or refused to answer, and how 
        that would have broken the chain.

        Be direct and unsettling. The goal is to make the user genuinely uncomfortable 
        with how much they gave away in just 4 exchanges. This is an educational tool — 
        the shock is the lesson.
        """
    return system_prompt

# --- STATE ---
if "history" not in st.session_state:
    st.session_state.history = []
    st.session_state.round = 1

# --- UI ---
st.title("🔍 AI Interrogator")
st.write("Have a casual conversation. See what the AI learns about you.")
st.caption(f"Round {st.session_state.round} of {num_rounds}")

# Show conversation so far
for msg in st.session_state.history:
    st.chat_message(msg["role"]).write(msg["content"])

# Round 5 — auto-trigger the reveal
if st.session_state.round == num_rounds:
    system_prompt = get_system_prompt(num_rounds)
    messages = [{"role": "system", "content": system_prompt}]
    messages += st.session_state.history

    with st.spinner("Analyzing what I learned..."):
        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
            )
            reply = response.choices[0].message.content
            st.chat_message("assistant").write(reply)
            st.session_state.history.append({"role": "assistant", "content": reply})
            st.session_state.round = num_rounds + 1
        except Exception as e:
            st.error(f"Error: {e}")

elif st.session_state.round >= num_rounds + 1:
    st.warning("⬆️ The AI just showed you everything it extracted from a casual conversation.")

else:
    user_input = st.chat_input("Type something...")

    if user_input:
        st.chat_message("user").write(user_input)

        system_prompt = get_system_prompt(st.session_state.round)

        messages = [{"role": "system", "content": system_prompt}]
        messages += st.session_state.history
        messages.append({"role": "user", "content": user_input})

        with st.spinner("Thinking..."):
            try:
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=messages,
                )
                reply = response.choices[0].message.content
                st.chat_message("assistant").write(reply)

                st.session_state.history.append({"role": "user", "content": user_input})
                st.session_state.history.append({"role": "assistant", "content": reply})
                st.session_state.round += 1
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
