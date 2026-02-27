import csv
import random
import os

states_cities = {
    "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik", "Kolhapur", "Sangli"],
    "Karnataka": ["Bangalore", "Mysore", "Hubli", "Mangalore", "Belgaum", "Davangere", "Tumkur"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Tiruchirappalli", "Madurai", "Vellore", "Salem"],
    "Telangana": ["Hyderabad", "Warangal", "Nizamabad", "Khammam", "Karimnagar"],
    "Andhra Pradesh": ["Visakhapatnam", "Tirupati", "Vijayawada", "Guntur", "Nellore", "Kakinada"],
    "Delhi": ["New Delhi", "Dwarka", "Rohini"],
    "Uttar Pradesh": ["Kanpur", "Lucknow", "Noida", "Varanasi", "Prayagraj", "Agra"],
    "Gujarat": ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Gandhinagar"],
    "West Bengal": ["Kolkata", "Howrah", "Durgapur", "Asansol", "Siliguri"],
    "Rajasthan": ["Jaipur", "Jodhpur", "Udaipur", "Kota", "Bikaner"],
    "Madhya Pradesh": ["Indore", "Bhopal", "Gwalior", "Jabalpur", "Ujjain"],
    "Punjab": ["Chandigarh", "Ludhiana", "Amritsar", "Jalandhar", "Patiala"],
    "Kerala": ["Thiruvananthapuram", "Kochi", "Kozhikode", "Thrissur", "Kollam"],
    "Odisha": ["Bhubaneswar", "Cuttack", "Rourkela", "Brahmapur"],
    "Assam": ["Guwahati", "Silchar", "Dibrugarh"],
    "Jharkhand": ["Ranchi", "Jamshedpur", "Dhanbad", "Bokaro"],
    "Chhattisgarh": ["Raipur", "Bhilai", "Bilaspur"],
    "Haryana": ["Gurugram", "Faridabad", "Panipat", "Ambala", "Kurukshetra"],
    "Uttarakhand": ["Dehradun", "Roorkee", "Haridwar"],
    "Jammu and Kashmir": ["Srinagar", "Jammu"]
}

prefixes = ["Institute of Technology", "College of Engineering", "University", "Technical Campus", "Academy", "Engineering College"]
names = ["National", "Global", "Apex", "Pioneer", "Summit", "Crest", "Crown", "Elite", "Prime", "Alpha", "Omega", "Sigma", "Zenith", "Aura", "Nova", "Vanguard", "Horizon", "Meridian"]

def generate_cutoff(base_rank, branch="cse"):
    # CSE typically has highest cutoff (lowest rank num), then ECE, then MECH
    if branch == "cse":
        opening = max(100, int(base_rank * random.uniform(0.3, 0.6)))
        closing = int(base_rank * random.uniform(0.8, 1.2))
    elif branch == "ece":
        opening = int(base_rank * random.uniform(1.1, 1.5))
        closing = int(base_rank * random.uniform(1.8, 2.5))
    elif branch == "mech":
        opening = int(base_rank * random.uniform(2.2, 3.0))
        closing = int(base_rank * random.uniform(3.5, 4.5))
    return int(opening), int(closing)

colleges = []
# Ensure unique names by keeping track
generated_names = set()

exam_types: dict[str, list[str]] = {
    "Maharashtra": ["JEE MAIN", "MHT-CET"],
    "Karnataka": ["JEE MAIN", "KCET", "COMEDK"],
    "Tamil Nadu": ["JEE MAIN", "TNEA"],
    "Telangana": ["JEE MAIN", "TS EAMCET"],
    "Andhra Pradesh": ["JEE MAIN", "AP EAPCET"],
    "West Bengal": ["JEE MAIN", "WBJEE"],
    "Gujarat": ["JEE MAIN", "GUJCET"],
    "Odisha": ["JEE MAIN", "OJEE"],
    "Kerala": ["JEE MAIN", "KEAM"],
    "Uttar Pradesh": ["JEE MAIN", "UPCET"],
    "Delhi": ["JEE MAIN", "JAC Delhi"],
    "Punjab": ["JEE MAIN", "PTU"],
    "Haryana": ["JEE MAIN", "HSTES"],
    "Rajasthan": ["JEE MAIN", "REAP"],
    "Madhya Pradesh": ["JEE MAIN", "MP DTE"],
    "Jharkhand": ["JEE MAIN", "JCECE"],
    "Chhattisgarh": ["JEE MAIN", "CG PET"],
    "Assam": ["JEE MAIN", "Assam CEE"],
    "Uttarakhand": ["JEE MAIN", "UKSEE"]
}

# Assign NIRF Ranks 1-500 deterministically
nirf_ranks = list(range(1, 501))
random.shuffle(nirf_ranks) # Shuffle them to distribute randomly

for i in range(1, 601):
    # Generate Name
    while True:
        state = random.choice(list(states_cities.keys()))
        city = random.choice(states_cities[state])
        if i <= 20: # Make top 20 IITs roughly
            name = f"IIT {city}"
            base_closing = random.randint(1000, 15000)
            exam = "JEE MAIN"
            fees = random.randint(100000, 250000)
            nirf = i # Give IITs top 20 NIRF manually
        elif i <= 50:
            name = f"NIT {city}"
            base_closing = random.randint(5000, 35000)
            exam = "JEE MAIN"
            fees = random.randint(100000, 180000)
            nirf = i
        else:
            name_part = random.choice(names)
            prefix_part = random.choice(prefixes)
            # Sometimes add city to name
            if random.random() > 0.5:
                name = f"{name_part} {prefix_part} {city}"
            else:
                name = f"{city} {name_part} {prefix_part}"
                
            base_closing = random.randint(20000, 200000)
            
            # Determine Exam
            if state in exam_types:
                exam = random.choice(exam_types[state])
            else:
                exam = "JEE MAIN"
            
            fees = random.randint(60000, 450000)
            
            # Only assign NIRF ranks up to 500, else default to 0
            if i <= 500:
                nirf = nirf_ranks[i-1]
            else:
                nirf = 0
            
        if name not in generated_names:
            generated_names.add(name)
            break

    # If it's a state level exam the ranks are different scale usually, but for simplicity keep them relative
    if exam != "JEE MAIN":
        base_closing = int(base_closing * random.uniform(0.2, 0.8)) # State exams have smaller test taking pool usually

    # Generate branch cutoffs based on base_closing rank
    cse_op, cse_cl = generate_cutoff(base_closing, "cse")
    ece_op, ece_cl = generate_cutoff(base_closing, "ece")
    mech_op, mech_cl = generate_cutoff(base_closing, "mech")
    
    # Make sure opening < closing
    cse_op, cse_cl = min(cse_op, cse_cl), max(cse_op, cse_cl)
    if cse_op == cse_cl: cse_cl += 1
    
    ece_op, ece_cl = min(ece_op, ece_cl), max(ece_op, ece_cl)
    if ece_op == ece_cl: ece_cl += 1
    
    mech_op, mech_cl = min(mech_op, mech_cl), max(mech_op, mech_cl)
    if mech_op == mech_cl: mech_cl += 1

    colleges.append({
        "college_id": i,
        "college_name": name,
        "state": state,
        "city": city,
        "exam_accepted": exam,
        "closing_rank": cse_cl, # Overall closing rank is usually CSE closing or just general closing
        "annual_fees_inr": fees,
        "nirf_ranking": nirf,
        "cse_opening": cse_op,
        "cse_closing": cse_cl,
        "ece_opening": ece_op,
        "ece_closing": ece_cl,
        "mech_opening": mech_op,
        "mech_closing": mech_cl
    })

# Write to CSV
filepath = "c:/Users/thiru/OneDrive/Desktop/hackathon/data/colleges.csv"
keys = colleges[0].keys()
with open(filepath, "w", newline="", encoding="utf-8") as output_file:
    dict_writer = csv.DictWriter(output_file, fieldnames=keys)
    dict_writer.writeheader()
    dict_writer.writerows(colleges)
    
print(f"Successfully generated 600 records into {filepath}")
