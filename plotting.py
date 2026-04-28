import re
import matplotlib.pyplot as plt
import numpy as np
import os
import pandas as pd

AUSGABE_ORDNER = "Hausarbeit Grafiken"
os.makedirs(AUSGABE_ORDNER, exist_ok=True)

# Einheitliche Zeitperioden (in chronologischer Reihenfolge)
PERIODEN      = ["1950–1996", "1997–2015", "2016–2025"]
PERIODEN_KURZ = ["1950–\n1996", "1997–\n2015", "2016–\n2025"]
# PERIODEN_KURZ: Zeilenumbruch verhindert, dass die x-Achsen-Beschriftung
# bei kleinen Teilgrafiken zu breit wird.

# Globale Ploteinstellungen (Schriftart, Schriftgröße)
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size":   10,
})

# -----------------------------------------------------------------------------
# 1. Daten einlesen und bereinigen
# -----------------------------------------------------------------------------

df = pd.read_csv("bgh_true_filtered.csv")

print(f'{len(df)} Urteile vor Filterung von "Unknown"')
df = df[(df["verdict"] != "Unknown") & (df["appeal_result"] != "Unknown")]
print(f'{len(df)} Urteile nach Filterung von "Unknown"\n')

# -----------------------------------------------------------------------------
# Abbildung 1: Urteile nach Erscheinungsjahr
# -----------------------------------------------------------------------------

# Anzahl der Urteile pro Jahr aggregieren
urteile_pro_jahr = (
    df
    .groupby("entscheidungsjahr")
    .size()
    .reset_index(name="anzahl")
)

fig, ax = plt.subplots(figsize=(7, 4))

ax.bar(
    urteile_pro_jahr["entscheidungsjahr"],
    urteile_pro_jahr["anzahl"],
    color="#446492",
    width=0.5,
)

ax.set_title("Urteile zu §177 StGB nach Jahr", fontweight="bold")
ax.set_xlabel("Jahr")
ax.set_ylabel("Anzahl Urteile")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# Reformjahre als vertikale Referenzlinien einzeichnen
ax.axvline(1997, color="#B85042", linewidth=1.2, linestyle="--", label="Reform 1997")
ax.axvline(2016, color="#1D9E75", linewidth=1.2, linestyle="--", label="Reform 2016")

# Beschriftungen leicht links der jeweiligen Linie
ax.text(1996.5, ax.get_ylim()[1] * 0.92, "Reform\n1997",
        color="#B85042", fontsize=8, va="top", ha="right")
ax.text(2015.5, ax.get_ylim()[1] * 0.92, "Reform\n2016",
        color="#1D9E75", fontsize=8, va="top", ha="right")

fig.tight_layout()
fig.savefig(f"{AUSGABE_ORDNER}/Urteile_nach_Jahren.png", dpi=300)
plt.close()
print("Abbildung 1 gespeichert.\n")

# -----------------------------------------------------------------------------
# Abbildung 2: Urteilsausgang nach Zeitraum (gestapelt, prozentual)
# -----------------------------------------------------------------------------

# Prozentualer Anteil jeder Urteilskategorie pro Periode
prozente = pd.crosstab(
    df["period"],
    df["verdict"],
    normalize="index"
).reindex(PERIODEN) * 100

print(prozente.round(1))

kategorien = ["Guilty",    "Mixed",    "Not guilty"]
farben     = ["#1f78b4",  "#a6cee3",  "#b2df8a"   ]
labels     = ["Schuldig", "Gemischt", "Freispruch" ]

fig, ax = plt.subplots(figsize=(7, 4.5))
bottom = [0.0] * len(PERIODEN)

for kategorie, farbe, label in zip(kategorien, farben, labels):
    werte = prozente[kategorie].values

    ax.bar(PERIODEN, werte, bottom=bottom, color=farbe, label=label, width=0.5)

    # Prozentzahl in die Mitte jedes Teilbalkens schreiben,
    # aber nur wenn der Balken groß genug für einen lesbaren Text ist
    for i, (wert, boden) in enumerate(zip(werte, bottom)):
        if wert > 5:
            ax.text(i, boden + wert / 2, f"{wert:.0f}%",
                    ha="center", va="center",
                    color="white", fontweight="bold", fontsize=9)

    bottom = [b + w for b, w in zip(bottom, werte)]

ax.set_ylim(0, 108)
ax.set_title("Urteilsausgang nach Zeitraum (prozentual)", fontweight="bold")
ax.set_xlabel("Zeitraum")
ax.set_ylabel("Anteil (%)")
ax.legend(frameon=False, fontsize=9, bbox_to_anchor=(1, 1))
# bbox_to_anchor=(1, 1) platziert die Legende rechts außerhalb der Grafik
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
fig.savefig(f"{AUSGABE_ORDNER}/Verurteilungen_nach_Perioden.png", dpi=300)
plt.close()
print("Abbildung 2 gespeichert.\n")

# -----------------------------------------------------------------------------
# Abbildung 3: Revisionserfolg nach Revisionsführer und Periode
# -----------------------------------------------------------------------------

# Nur Zeilen mit eindeutiger Partei behalten (keine "Unknown" oder "Both")
revision_df = df[df["appealing_party"].isin(["Accused", "Prosecutor"])]

rev_kategorien = ["Granted",       "Mixed",    "Denied"    ]
rev_farben     = ["#1f78b4",       "#a6cee3",  "#b2df8a"   ]
rev_labels     = ["Stattgegeben",  "Gemischt", "Abgelehnt" ]


def zeichne_revision(ax, partei, titel):
    teilmenge = revision_df[revision_df["appealing_party"] == partei]

    # Prozentualer Anteil jedes Revisionsergebnisses pro Periode
    kreuztabelle = pd.crosstab(
        teilmenge["period"],
        teilmenge["appeal_result"],
        normalize="index"
    ).reindex(PERIODEN).fillna(0) * 100

    # Absolute Zahlen für die n= Angabe in den Balken
    absolut = pd.crosstab(
        teilmenge["period"],
        teilmenge["appeal_result"],
    ).reindex(PERIODEN).fillna(0)

    # Fehlende Kategorien mit 0 auffüllen
    # (tritt auf, wenn eine Kategorie in einer Periode gar nicht vorkommt)
    for kat in rev_kategorien:
        if kat not in kreuztabelle.columns:
            kreuztabelle[kat] = 0.0
        if kat not in absolut.columns:
            absolut[kat] = 0

    bottom = [0.0] * len(PERIODEN)

    for kategorie, farbe, label in zip(rev_kategorien, rev_farben, rev_labels):
        werte = kreuztabelle[kategorie].values

        ax.bar(PERIODEN, werte, bottom=bottom, color=farbe, label=label, width=0.5)

        for i, (wert, boden) in enumerate(zip(werte, bottom)):
            if wert > 5:
                n = int(absolut[kategorie].iloc[i])
                ax.text(i, boden + wert / 2,
                        f"{wert:.0f}%\n(n={n})",
                        ha="center", va="center",
                        color="white", fontweight="bold", fontsize=8)

        bottom = [b + w for b, w in zip(bottom, werte)]

    ax.set_ylim(0, 108)
    ax.set_title(titel, fontweight="bold")
    ax.set_xlabel("Zeitraum")
    ax.set_ylabel("Anteil (%)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


# Zwei Teilgrafiken nebeneinander: links Angeklagter, rechts Staatsanwaltschaft
fig, (ax_links, ax_rechts) = plt.subplots(nrows=1, ncols=2, figsize=(12, 5))

zeichne_revision(ax_links,  "Accused",    "Revision durch Angeklagten")
zeichne_revision(ax_rechts, "Prosecutor", "Revision durch Staatsanwaltschaft")

# Legende einmal für die gesamte Abbildung (nicht pro Teilgrafik)
handles, lbls = ax_links.get_legend_handles_labels()
fig.legend(handles, lbls, frameon=False, fontsize=9,
           loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.04))

fig.suptitle("Revisionserfolg nach Revisionsführer und Periode",
             fontsize=13, fontweight="bold")

fig.tight_layout(rect=[0, 0.06, 1, 1])
fig.savefig(f"{AUSGABE_ORDNER}/Revisionserfolg_nach_Anführer.png",
            dpi=300, bbox_inches="tight")
plt.close()
print("Abbildung 3 gespeichert.\n")

# -----------------------------------------------------------------------------
# Abbildung 4: Geschlecht von Opfer und Angeklagtem nach Zeitraum
# -----------------------------------------------------------------------------

geschlecht_kategorien = ["Male",      "Female",   "Mixed",     "Unknown"   ]
geschlecht_farben     = ["#ffa600",   "#4cb29d",  "#c4c4c4",   "#83bd4e"   ]
geschlecht_labels     = ["Männlich",  "Weiblich", "Gemischt",  "Unbekannt" ]


def zeichne_geschlecht(ax, spalte, titel):
    # Prozentualer Anteil jedes Geschlechts pro Periode
    prozente = pd.crosstab(
        df["period"],
        df[spalte],
        normalize="index"
    ).reindex(PERIODEN).fillna(0) * 100

    # Fehlende Kategorien mit 0 auffüllen
    for kat in geschlecht_kategorien:
        if kat not in prozente.columns:
            prozente[kat] = 0.0

    bottom = [0.0] * len(PERIODEN)

    for kategorie, farbe, label in zip(geschlecht_kategorien, geschlecht_farben, geschlecht_labels):
        werte = prozente[kategorie].values

        ax.bar(PERIODEN, werte, bottom=bottom, color=farbe, label=label, width=0.5)

        for i, (wert, boden) in enumerate(zip(werte, bottom)):
            if wert > 5:
                ax.text(i, boden + wert / 2, f"{wert:.0f}%",
                        ha="center", va="center",
                        color="white", fontweight="bold", fontsize=9)

        bottom = [b + w for b, w in zip(bottom, werte)]

    ax.set_ylim(0, 108)
    ax.set_title(titel, fontweight="bold")
    ax.set_xlabel("Zeitraum")
    ax.set_ylabel("Anteil (%)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


# Zwei Teilgrafiken nebeneinander
fig, (ax_links, ax_rechts) = plt.subplots(nrows=1, ncols=2, figsize=(12, 5))

zeichne_geschlecht(ax_links,  "gender_plaintiff", "Geschlecht Opfer nach Zeitraum")
zeichne_geschlecht(ax_rechts, "gender_accused",   "Geschlecht Angeklagter nach Zeitraum")

handles, lbls = ax_links.get_legend_handles_labels()
fig.legend(handles, lbls, frameon=False, fontsize=9,
           loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.04))

fig.suptitle("Geschlecht von Opfer und Angeklagtem nach Zeitraum",
             fontsize=13, fontweight="bold")

fig.tight_layout(rect=[0, 0.06, 1, 1])
fig.savefig(f"{AUSGABE_ORDNER}/Geschlecht_nach_Periode.png",
            dpi=300, bbox_inches="tight")
plt.close()
print("Abbildung 4 gespeichert.\n")

# -----------------------------------------------------------------------------
# Abbildung 5: Strafmaß (Mittelwert und Median) nach Zeitraum
# -----------------------------------------------------------------------------

    # Mittelwert und Median der Freiheitsstrafe pro Periode
stats = (
    df
    .groupby("period")["sentence_in_years"]
    .agg(["mean", "median"])
    .reindex(PERIODEN)
    .round(2)
)
print(stats)

x = np.arange(len(PERIODEN))
balkenbreite = 0.3

fig, ax = plt.subplots(figsize=(8, 5))

# Mittelwert links, Median rechts pro Periode
ax.bar(x - balkenbreite / 2, stats["mean"],
    width=balkenbreite, color="#3266AD", label="Mittelwert")
ax.bar(x + balkenbreite / 2, stats["median"],
    width=balkenbreite, color="#1D9E75", label="Median")

# Werte über die Balken schreiben
for i, (mittel, median) in enumerate(zip(stats["mean"], stats["median"])):
    ax.text(i - balkenbreite / 2, mittel + 0.05, f"{mittel:.1f}",
            ha="center", fontsize=9)
    ax.text(i + balkenbreite / 2, median + 0.05, f"{median:.1f}",
            ha="center", fontsize=9)

ax.set_xticks(x)
ax.set_xticklabels(PERIODEN)
ax.set_title("Strafmaß nach Zeitraum", fontweight="bold")
ax.set_xlabel("Zeitraum")
ax.set_ylabel("Jahre Freiheitsstrafe")
ax.legend(frameon=False)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
fig.savefig(f"{AUSGABE_ORDNER}/Strafmaß_in_Jahren.png", dpi=300)
plt.close()
print("Abbildung 5 gespeichert.\n")

# -----------------------------------------------------------------------------
# Abbildung 6: Urteilsausgang nach Geschlecht von Opfer und Täter
# -----------------------------------------------------------------------------

# Nur Zeilen mit eindeutigen Geschlechtsangaben und Urteilskategorien behalten
df_gefiltert = df[
    df["gender_plaintiff"].isin(["Female", "Male"]) &
    df["gender_accused"].isin(["Male", "Female"]) &
    df["verdict"].isin(["Guilty", "Mixed", "Not guilty"])
]

print(f"Zeilen nach Filterung: {len(df_gefiltert)}")
print()

# Kurze Übersicht der Fallzahlen – wichtig für die Interpretation
print("Fallzahlen nach Gruppe:")
print(f"  Weibliche Opfer:  {len(df_gefiltert[df_gefiltert['gender_plaintiff'] == 'Female'])}")
print(f"  Männliche Opfer:  {len(df_gefiltert[df_gefiltert['gender_plaintiff'] == 'Male'])}")
print(f"  Männliche Täter:  {len(df_gefiltert[df_gefiltert['gender_accused'] == 'Male'])}")
print(f"  Weibliche Täter:  {len(df_gefiltert[df_gefiltert['gender_accused'] == 'Female'])}")
print()

# Kategorien, Farben und Labels für die vier Teilgrafiken
urteil_kategorien = ["Guilty",    "Mixed",    "Not guilty"]
urteil_farben     = ["#3266AD",  "#73726C",  "#D85A30"   ]
urteil_labels     = ["Schuldig", "Gemischt", "Freispruch"]


def zeichne_teilgrafik(ax, spalte, gruppe_wert, titel):
    teilmenge = df_gefiltert[df_gefiltert[spalte] == gruppe_wert]

    # Prozentualer Anteil jeder Urteilskategorie pro Periode
    # normalize="index" → Prozentwerte zeilenweise (= pro Periode)
    kreuztabelle = pd.crosstab(
        teilmenge["period"],
        teilmenge["verdict"],
        normalize="index"
    ).reindex(PERIODEN).fillna(0) * 100

    # Dieselbe Tabelle als absolute Zahlen für die n= Angabe
    absolut = pd.crosstab(
        teilmenge["period"],
        teilmenge["verdict"],
    ).reindex(PERIODEN).fillna(0)

    # Fehlende Kategorien mit 0 auffüllen
    for kat in urteil_kategorien:
        if kat not in kreuztabelle.columns:
            kreuztabelle[kat] = 0.0
        if kat not in absolut.columns:
            absolut[kat] = 0

    bottom = np.zeros(len(PERIODEN))

    for kategorie, farbe, label in zip(urteil_kategorien, urteil_farben, urteil_labels):
        werte = kreuztabelle[kategorie].values

        ax.bar(PERIODEN_KURZ, werte, bottom=bottom,
               color=farbe, label=label, width=0.5)

        # Beschriftung nur wenn der Balken mindestens 7% hoch ist
        for i, (wert, boden) in enumerate(zip(werte, bottom)):
            if wert > 7:
                n = int(absolut[kategorie].iloc[i])
                ax.text(i, boden + wert / 2,
                        f"{wert:.0f}%\n(n={n})",
                        ha="center", va="center",
                        color="white", fontsize=8, fontweight="bold")

        bottom += werte

    ax.set_title(titel, fontsize=11, fontweight="bold")
    ax.set_ylim(0, 108)
    ax.set_ylabel("Anteil (%)")
    ax.set_xlabel("Zeitraum")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


# 2×2-Raster: oben Opfer, unten Täter; links weiblich, rechts männlich
fig, achsen = plt.subplots(nrows=2, ncols=2, figsize=(11, 9))

zeichne_teilgrafik(achsen[0][0], "gender_plaintiff", "Female", "Opfer: weiblich")
zeichne_teilgrafik(achsen[0][1], "gender_plaintiff", "Male",   "Opfer: männlich")
zeichne_teilgrafik(achsen[1][0], "gender_accused",   "Male",   "Täter: männlich")
zeichne_teilgrafik(achsen[1][1], "gender_accused",   "Female", "Täter: weiblich")

# Legende einmal für die gesamte Abbildung
handles, lbls = achsen[0][0].get_legend_handles_labels()
fig.legend(handles, lbls, frameon=False, fontsize=9,
           loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.02))

fig.suptitle("Urteilsausgang nach Geschlecht des Opfers und des Täters",
             fontsize=13, fontweight="bold")

# rect=[links, unten, rechts, oben] lässt unten Platz für die Legende
fig.tight_layout(rect=[0, 0.04, 1, 1])
fig.savefig(f"{AUSGABE_ORDNER}/Urteilsausgang_nach_Geschlecht_und_Periode.png",
            dpi=300, bbox_inches="tight")
plt.close()

print("Abbildung 6 gespeichert.")
print()

# -----------------------------------------------------------------------------
# Abbildung 7: Deliktsart nach Zeitraum
# -----------------------------------------------------------------------------


def klassifiziere_delikt(charges):
    if pd.isna(charges):
        return "Sonstiges/Unbekannt"
    # Vergewaltigung und Notzucht (inkl. Varianten wie "versuchter Notzucht")
    if re.search(r"Vergewaltigung|Notzucht", charges, re.IGNORECASE):
        return "Vergewaltigung/Notzucht"
    # Sexuelle Nötigung, Missbrauch, Übergriff
    if re.search(r"sexuell\w*\s+(?:Nötigung|Missbrauch|Mißbrauch|Übergriff|Nötigung)", charges, re.IGNORECASE):
        return "Sex. Nötigung/Übergriff"
    return "Sonstiges/Unbekannt"


# Neue Spalte mit klassifizierter Deliktsart erstellen
df["deliktsart"] = df["charges"].apply(klassifiziere_delikt)

# Prozentualer Anteil jeder Deliktsart pro Periode
delikt_prozente = pd.crosstab(
    df["period"],
    df["deliktsart"],
    normalize="index"
).reindex(PERIODEN).fillna(0) * 100

# Absolute Zahlen für die n= Angabe
delikt_absolut = pd.crosstab(
    df["period"],
    df["deliktsart"],
).reindex(PERIODEN).fillna(0)

print("\nDeliktsart nach Periode (%):")
print(delikt_prozente.round(1))

delikt_kategorien = ["Vergewaltigung/Notzucht", "Sex. Nötigung/Übergriff"]
delikt_farben     = ["#1f78b4",                  "#a6cee3"]
delikt_labels     = ["Vergewaltigung/Notzucht",  "Sex. Nötigung/Übergriff"]

fig, ax = plt.subplots(figsize=(7, 4.5))
bottom = [0.0] * len(PERIODEN)

for kategorie, farbe, label in zip(delikt_kategorien, delikt_farben, delikt_labels):
    # Fehlende Kategorien absichern
    if kategorie not in delikt_prozente.columns:
        delikt_prozente[kategorie] = 0.0
    if kategorie not in delikt_absolut.columns:
        delikt_absolut[kategorie] = 0

    werte = delikt_prozente[kategorie].values

    ax.bar(PERIODEN, werte, bottom=bottom, color=farbe, label=label, width=0.5)

    for i, (wert, boden) in enumerate(zip(werte, bottom)):
        if wert > 5:
            n = int(delikt_absolut[kategorie].iloc[i])
            ax.text(i, boden + wert / 2,
                    f"{wert:.0f}%\n(n={n})",
                    ha="center", va="center",
                    color="white", fontweight="bold", fontsize=8)

    bottom = [b + w for b, w in zip(bottom, werte)]

ax.set_ylim(0, 108)
ax.set_title("Deliktsart nach Zeitraum (prozentual)", fontweight="bold")
ax.set_xlabel("Zeitraum")
ax.set_ylabel("Anteil (%)")
ax.legend(frameon=False, fontsize=9, bbox_to_anchor=(1, 1))
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
fig.savefig(f"{AUSGABE_ORDNER}/Deliktsart_nach_Periode.png", dpi=300, bbox_inches="tight")
plt.close()
print("Abbildung 7 gespeichert.\n")

# -----------------------------------------------------------------------------
# Abbildung 8: Strafmaß nach Deliktsart und Zeitraum
# -----------------------------------------------------------------------------


if "sentence_in_years" not in df.columns:
    print("HINWEIS: Spalte 'sentence_in_years' fehlt!")
    print("Bitte get_sentence_in_years() aus information_retrieval.py ausführen")
    print("und bgh_extended.csv neu speichern. Abbildung 8 wird übersprungen.")
else:
    # Nur Vergewaltigung/Notzucht und Sex. Nötigung/Übergriff vergleichen
    # (Sonstiges hat zu wenig aussagekräftige Strafmaße)
    df_delikt = df[df["deliktsart"].isin(["Vergewaltigung/Notzucht", "Sex. Nötigung/Übergriff"])]

    # Mittelwert und Median pro Kombination aus Deliktsart und Periode
    stats = (
        df_delikt
        .groupby(["deliktsart", "period"])["sentence_in_years"]
        .agg(["mean", "median"])
        .reindex(pd.MultiIndex.from_product(
            [["Vergewaltigung/Notzucht", "Sex. Nötigung/Übergriff"], PERIODEN],
            names=["deliktsart", "period"]
        ))
        .round(2)
        .reset_index()
    )

    print("\nStrafmaß nach Deliktsart und Periode:")
    print(stats.to_string(index=False))

    # Vier Balken pro Periode:
    # Vergewaltigung Mittelwert | Vergewaltigung Median | Nötigung Mittelwert | Nötigung Median
    x            = np.arange(len(PERIODEN))
    balkenbreite = 0.2
    versaetze    = [-0.3, -0.1, 0.1, 0.3]
    farben_balken = ["#1f78b4", "#a6cee3", "#e07b39", "#f4b97a"]
    balken_labels = [
        "Vergewaltigung – Mittelwert",
        "Vergewaltigung – Median",
        "Sex. Nötigung – Mittelwert",
        "Sex. Nötigung – Median",
    ]

    # Werte pro Deliktsart und Kennzahl herausziehen
    verg = stats[stats["deliktsart"] == "Vergewaltigung/Notzucht"].set_index("period").reindex(PERIODEN)
    noet = stats[stats["deliktsart"] == "Sex. Nötigung/Übergriff"].set_index("period").reindex(PERIODEN)

    werte_alle = [
        verg["mean"].values,
        verg["median"].values,
        noet["mean"].values,
        noet["median"].values,
    ]

    fig, ax = plt.subplots(figsize=(9, 5))

    for versatz, farbe, label, werte in zip(versaetze, farben_balken, balken_labels, werte_alle):
        balken = ax.bar(x + versatz, werte, width=balkenbreite, color=farbe, label=label)

        # Wert über jeden Balken schreiben
        for bar, wert in zip(balken, werte):
            if not pd.isna(wert):
                ax.text(bar.get_x() + bar.get_width() / 2,
                        wert + 0.05, f"{wert:.1f}",
                        ha="center", va="bottom", fontsize=7)

    ax.set_xticks(x)
    ax.set_xticklabels(PERIODEN)
    ax.set_title("Strafmaß nach Deliktsart und Zeitraum", fontweight="bold")
    ax.set_xlabel("Zeitraum")
    ax.set_ylabel("Jahre Freiheitsstrafe")
    ax.legend(frameon=False, fontsize=8, bbox_to_anchor=(1, 1))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    fig.savefig(f"{AUSGABE_ORDNER}/Strafmaß_nach_Deliktsart.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("Abbildung 8 gespeichert.")
