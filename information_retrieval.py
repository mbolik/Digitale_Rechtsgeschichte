import pandas as pd
import regex as re
import random as rnd

# Import CSV
bgh_filtered = pd.read_csv("bgh_all_filtered.csv", low_memory=False)

# Assign time period to verdict
def period(year):
    if 1950 <= year <= 1996:
        return "1950–1996"
    elif 1997 <= year <= 2015:
        return "1997–2015"
    elif 2016 <= year <= 2025:
        return "2016–2025"
    else:
        return None

bgh_filtered["period"] = bgh_filtered["entscheidungsjahr"].apply(period)
bgh_filtered = bgh_filtered.dropna(subset=["period"])

# Get charges from previous court
def get_charges(df):
    df["charges"] = df["text"].str.extract(r"wegen\s+(.*?)\s+(?:hat|u\.|in|zu)",flags=0)
    return df

def get_gender_of_accused(df):
    df["gender_accused"] = None
    for index, row in df.iterrows():
        male = bool(re.search(r"\b(?:der\s+Angeklagte|des\s+Angeklagten)\b", row["text"], re.IGNORECASE))
        female = bool(re.search(r"\b(?:die\s+Angeklagte)\b", row["text"], re.IGNORECASE))
        if male and female:
            df.at[index, "gender_accused"] = "Mixed"
        elif male:
            df.at[index, "gender_accused"] = "Male"
        elif female:
            df.at[index, "gender_accused"] = "Female"
        else:
            df.at[index, "gender_accused"] = "Unknown"
    return df

def get_gender_of_plaintiff(df):
    df["gender_plaintiff"] = None
    for index, row in df.iterrows():
        male = bool(re.search(r"\b(?:der\s+Nebenkläger|der\s+Geschädigte|de[r|n]\s+Zeuge)\b", row["text"], re.IGNORECASE))
        female = bool(re.search(r"\b(?:Nebenklägerin|die\s+Geschädigte|Zeugin)\b", row["text"], re.IGNORECASE))
        if male and female:
            df.at[index, "gender_plaintiff"] = "Mixed"
        elif male:
            df.at[index, "gender_plaintiff"] = "Male"
        elif female:
            df.at[index, "gender_plaintiff"] = "Female"
        else:
            df.at[index, "gender_plaintiff"] = "Unknown"
    return df

def get_verdict(df):
    df["verdict"] = None
    for index, row in df.iterrows():
        not_guilty = bool(re.search(r"\bfreigesprochen.+?\b", row["text"], re.IGNORECASE))
        guilty = bool(re.search(r"\bverurteilt.+?\b", row["text"], re.IGNORECASE))
        if not_guilty and guilty:
            df.at[index, "verdict"] = "Mixed"
        elif not_guilty:
            df.at[index, "verdict"] = "Not guilty"
        elif guilty:
            df.at[index, "verdict"] = "Guilty"
        else:
            df.at[index, "verdict"] = "Unknown"
    return df

def get_appealing_party(df):
    for index, row in df.iterrows():
        accused = bool(re.search(r"\bRevision.*?\s+(?:des|der)\s+Angeklagten", row["text"], re.IGNORECASE))
        prosecutor = bool(re.search(r"\bRevision.*?\s+(?:des|der)\s+(?:Staatsanwaltes|Staatsanwalts|Staatsanwältin|Staatsanwaltschaft)", row["text"], re.IGNORECASE))
        plaintiff = bool(re.search(r"\bRevision.*?\s+(?:des|der)\s+Nebenkläger.+?", row["text"], re.IGNORECASE))
        if (accused and prosecutor) or (prosecutor and plaintiff) or (plaintiff and accused):
            df.at[index, "appealing_party"] = "Mixed"
        elif accused:
            df.at[index, "appealing_party"] = "Accused"
        elif prosecutor:
            df.at[index, "appealing_party"] = "Prosecutor"
        elif plaintiff:
            df.at[index, "appealing_party"] = "Plaintiff"
        else:
            df.at[index, "appealing_party"] = "Unknown"
    return df

def get_appeal_result(df):
    for index, row in df.iterrows():
        appeal_granted = bool(re.search(r"\s+(?:hat\s+Erfolg|aufgehoben)", row["text"], re.IGNORECASE))
        appeal_denied = bool(re.search(r"\s+(?:verworfen|keinen\s+Erfolg)", row["text"], re.IGNORECASE))
        if appeal_granted and appeal_denied:
            df.at[index, "appeal_result"] = "Mixed"
        elif appeal_granted:
            df.at[index, "appeal_result"] = "Granted"
        elif appeal_denied:
            df.at[index, "appeal_result"] = "Denied"
        elif not appeal_granted and not appeal_denied:
            df.at[index, "appeal_result"] = "Unknown"
    return df

def get_sentencing(df):
    df["sentence"] = df["text"].str.extract(r"zur?.*?((?:Freiheitsstrafen?|Gesamtfreiheitsstrafen?|Gefängnisstrafen?|Geldstrafen?|Zuchthaus).*?)\s+verurteilt",re.IGNORECASE | re.DOTALL)
    df["sentence"] = df["sentence"].fillna("Unknown")
    df["sentence"] = (
        df["sentence"].str.replace(r"\s+", " ", regex=True).str.strip()
    )
    return df

# Convert sentence as string to float
def get_sentence_in_years(df):
    word_to_num = {
        "einem": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5,
        "sechs": 6, "sieben": 7, "acht": 8, "neun": 9, "zehn": 10,
        "elf": 11, "zwölf": 12, "dreizehn": 13, "vierzehn": 14, "fünfzehn": 15,
    }

    for index, row in df.iterrows():
        years = re.search(r"(\w+)\s+Jahr", row["sentence"])
        months = re.search(r"(\w+)\s+Monat", row["sentence"])
        years_num = 0
        months_num = 0
        if years:
            years_num = word_to_num.get(years.group(1), 0)
        if months:
            months_num = word_to_num.get(months.group(1), 0) / 12
        if years_num + months_num > 0:    
            df.at[index, "sentence_in_years"] = years_num + months_num
        else:
            df.at[index, "sentence_in_years"] = pd.NA
    return df

def print_verdict_info(df, number=None, random=False):
    if random:
        number = rnd.randrange(len(df))
    elif number is None:
        raise ValueError("Please provide either a number or set random=True")
    print(
        f"Verdict No {number}\n"
        f"Year of Decision: {df.loc[number, 'entscheidungsjahr']}\n"
        f"Charges: {df.loc[number, 'charges']}\n"
        f"Initial verdict: {df.loc[number, 'verdict']}\n"
        f"(Initial?) sentence: {df.loc[number, 'sentence']}\n"
        f"(Initial?) sentence in years: {df.loc[number, 'sentence_in_years']}\n"
        f"Gender of accused: {df.loc[number, 'gender_accused']}\n"
        f"Gender of plaintiff: {df.loc[number, 'gender_plaintiff']}\n"
        f"Appealing party: {df.loc[number, 'appealing_party']}\n"
        f"Result of appeal: {df.loc[number, 'appeal_result']}\n"
        f"Text:\n\n{df.loc[number, 'text']}"
    )

functions = [
    get_charges,
    get_gender_of_accused,
    get_gender_of_plaintiff,
    get_sentencing,
    get_sentence_in_years,
    get_verdict,
    get_appealing_party,
    get_appeal_result,
]

# Apply all information retrieval functions to df
for func in functions:
    bgh_filtered = func(bgh_filtered)

# Exclude cases not mainly related to sexual assault or rape
print(f'{len(bgh_filtered)} rulings before filtering rape cases')
bgh_only_rape = bgh_filtered[bgh_filtered["charges"].str.contains("Notzucht|Vergewaltigung|sexuell", na=False, regex=True)]
print(f'{len(bgh_only_rape)} rulings after filtering rape cases')

# Save df to CSV
bgh_only_rape.to_csv("bgh_true_filtered.csv")
print("Saved to csv!")

