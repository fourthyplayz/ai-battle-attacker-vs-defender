import numpy as np
import random
import re
import time

# --- THE HACKING CARD DECK ---
# Real cyberattack text strings that the Attacker Bot will use
ATTACKS = {
    "SQLi": ["' OR '1'='1", "admin' --", "' UNION SELECT NULL--"],
    "XSS": ["<script>alert(1)</script>", "<img> src=x onerror=alert(1)>"],
    "CmdInjection": ["; ls -la", "&& whoami", "| cat /etc/passwd"]
}

# The different masks/tricks the Attacker can use to hide the hack
MUTATIONS = ["RAW_TEXT", "UPPERCASE", "HEX_ENCODE", "SPACE_INJECT"]

class AttackerBot:
    def __init__(self):
        # The Cheat Sheet (Q-Table): 3 rows (attack types) x 4 columns (masks)
        self.q_table = np.zeros((3, 4)) 
        self.learning_rate = 0.2
        self.discount_factor = 0.8
        self.exploration_rate = 0.9  # High exploration to start (guessing randomly)

    def choose_attack_and_mask(self):
        # The AI decides whether to try a random guess or use its best learned trick
        if random.uniform(0, 1) < self.exploration_rate:
            attack_idx = random.randint(0, 2)
            mutation_idx = random.randint(0, 3)
        else:
            # Look at the cheat sheet and find the highest score
            attack_idx = np.argmax(np.max(self.q_table, axis=1))
            mutation_idx = np.argmax(self.q_table[attack_idx])
        
        # Get the actual text payload based on the choices
        attack_type = list(ATTACKS.keys())[attack_idx]
        base_text = random.choice(ATTACKS[attack_type])
        
        # Apply the physical mask to the text
        if mutation_idx == 1:    # UPPERCASE
            final_payload = base_text.upper()
        elif mutation_idx == 2:  # HEX ENCODE basic characters
            final_payload = base_text.replace("<", "%3C").replace(">", "%3E").replace("'", "%27")
        elif mutation_idx == 3:  # SPACE INJECT
            final_payload = base_text.replace(" ", "     ")
        else:
            final_payload = base_text
            
        return attack_idx, mutation_idx, final_payload

    def learn_from_result(self, attack_idx, mutation_idx, reward):
        # Update the score in the cheat sheet based on win (+10) or loss (-10)
        old_score = self.q_table[attack_idx, mutation_idx]
        self.q_table[attack_idx, mutation_idx] = old_score + self.learning_rate * (reward - old_score)
        
        # Slowly decrease random guessing as it gets smarter
        self.exploration_rate = max(0.05, self.exploration_rate - 0.005)

class DefenderBot:
    def __init__(self):
        # Internal security checklist scores for [SQLi, XSS, CmdInjection]
        self.security_checklist = np.array([0.3, 0.3, 0.3])
        self.learning_rate = 0.05

    def scan_payload(self, payload):
        risk_score = 0.0
        # Scan the text for signatures of the real hacks
        if re.search(r"('|--|UNION|OR)", payload, re.IGNORECASE):
            risk_score += self.security_checklist[0]
        if re.search(r"(<script>|onerror|image|%3C|%3E)", payload, re.IGNORECASE):
            risk_score += self.security_checklist[1]
        if re.search(r"(;|&&|\||whoami|ls)", payload, re.IGNORECASE):
            risk_score += self.security_checklist[2]
            
        # If the risk score is high enough, slam the door shut
        if risk_score > random.uniform(0.2, 0.6):
            return "BLOCKED"
        else:
            return "BYPASSED"

    def learn_from_result(self, attack_idx, outcome):
        # If a hack got past, beef up the security score for that specific attack type
        if outcome == "BYPASSED":
            self.security_checklist[attack_idx] = min(1.0, self.security_checklist[attack_idx] + self.learning_rate)
        else:
            # If successfully blocking, slightly relax to avoid freezing normal users
            self.security_checklist[attack_idx] = max(0.1, self.security_checklist[attack_idx] - 0.005)

# --- RUNNING THE BATTLE ---
attacker = AttackerBot()
defender = DefenderBot()

print("⚔️ STARTING AUTONOMOUS CYBER BATTLE ENGINE...")
print("--------------------------------------------------")
time.sleep(1)

for round_num in range(1, 101):
    # 1. Attacker generates a masked hacking payload
    att_idx, mut_idx, payload = attacker.choose_attack_and_mask()
    
    # 2. Defender scans the text payload
    outcome = defender.scan_payload(payload)
    
    # 3. Calculate rewards and update the AI brains
    if outcome == "BYPASSED":
        attacker_reward = 10  # Win for attacker
    else:
        attacker_reward = -10 # Loss for attacker
        
    attacker.learn_from_result(att_idx, mut_idx, attacker_reward)
    defender.learn_from_result(att_idx, outcome)
    
    # Print real-time updates for key milestones so we can watch them learn
    if round_num <= 3 or round_num % 25 == 0 or round_num == 100:
        print(f"Round {round_num}:")
        print(f" 💥 Attack Sent : {payload}")
        print(f" 🛡️ Shield Check: {outcome}")
        print(f" 🧠 Attacker Memory Row for this attack: {np.round(attacker.q_table[att_idx], 1)}")
        print(f" 📋 Defender Checklist Awareness Levels: {np.round(defender.security_checklist, 2)}")
        print("-" * 50)
        time.sleep(0.5)

print("🏁 Battle Complete! Both AIs have successfully optimized their tactics.")