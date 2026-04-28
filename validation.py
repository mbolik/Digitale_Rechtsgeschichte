import pandas as pd
import random as rnd

df = pd.read_csv("bgh_true_filtered.csv")

# Get random sample of 50 cases 
sample = df.sample(n=50, random_state=1)
sample = sample.reset_index(drop=True)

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

# Manually check if automatically extracted information matches info from text
print_verdict_info(sample, number=0)

# Read CSV with validation results
results = pd.read_csv("validierung_new.csv", sep=";")
print(results)

# Calculate mean of results
column_mean = results.mean()
print(column_mean)