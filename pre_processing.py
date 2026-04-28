import pandas as pd
import textwrap
import regex as re 

# Read CSV files
bgh_old = pd.read_csv("BGH-Strafsachen-20Jhd_1-0-0_DE_CSV_Datensatz.csv", low_memory=False)
bgh_old = bgh_old[bgh_old["text"].notna()]
bgh_new = pd.read_csv("CE-BGH_2025-04-07_DE_CSV_Datensatz.csv", low_memory=False)
bgh_new = bgh_new[bgh_new["text"].notna()]

print(f"BGH 1950-1999: {len(bgh_old)} verdicts")
print(f"BGH 2000-2025: {len(bgh_new)} verdicts")

# Filter for verdicts containing § 177 StGB
def contains_177_stgb(text, window=10):
    split_text = text.split()
    for i, token in enumerate(split_text):
        if token == "177":
            if (split_text[i-1] == "§" or split_text[i-1] == "§§") and "StGB" in split_text[i:i+window]:
                return True
    return False

bgh_old_filtered = bgh_old[bgh_old["text"].apply(contains_177_stgb)]
bgh_new_filtered = bgh_new[bgh_new["text"].apply(contains_177_stgb)]

print(f"BGH 1950-1999: {len(bgh_old_filtered)} verdicts containing § 177")
print(f"BGH 2000-2025: {len(bgh_new_filtered)} verdicts containing § 177")

# Preview first ten matches
def preview_first_matches_df(df, context_window=30, text_width=90):
    for index, row in df[:10].iterrows():
        text = row["text"].split()
        for i, token in enumerate(text):
            if "177" in token:
                joined_text = ' '.join(text[i-context_window:i+context_window])
                wrapped = textwrap.fill(text=joined_text, width=text_width)
                print(f"Urteil {index+1}\nJahr: {row['entscheidungsjahr']}\nText:\n{wrapped}\n")
                break

#preview_first_matches_df(bgh_old_filtered)
#preview_first_matches_df(bgh_new_filtered)

# Combine both df
bgh_all_filtered = pd.concat([bgh_old_filtered, bgh_new_filtered])

print(f"Total verdicts: {len(bgh_all_filtered)}")

# Save to CSV
bgh_all_filtered.to_csv("bgh_all_filtered.csv", index=False)