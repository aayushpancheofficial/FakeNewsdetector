import os
import pandas as pd
import numpy as np
import random

DATASET_DIR = os.path.dirname(os.path.abspath(__file__))
FAKE_PATH = os.path.join(DATASET_DIR, "Fake.csv")
TRUE_PATH = os.path.join(DATASET_DIR, "True.csv")
MERGED_PATH = os.path.join(DATASET_DIR, "news_dataset.csv")

REAL_NEWS_TEMPLATES = [
    ("U.S. Senate Passes Bipartisan Infrastructure and Clean Energy Bill",
     "WASHINGTON (Reuters) - The United States Senate officially passed a comprehensive $1.2 trillion bipartisan infrastructure package today. The bill includes funding for national highway upgrades, public transit expansion, electrical grid modernization, and high-speed broadband internet rollout across rural regions. Congressional leaders praised the bipartisan negotiation process, highlighting investments in green energy infrastructure and clean drinking water systems across several states."),
    
    ("Global Central Banks Coordinate Strategy to Stabilize Inflation",
     "LONDON (Bloomberg) - Central banks in North America and Europe announced a joint effort to implement key monetary policies aimed at curbing global inflation rates. Officials confirmed interest rate adjustments will follow empirical economic indicators, emphasizing employment stability and price equilibrium. Financial analysts noted that market response remained optimistic following the transparent policy announcement."),
    
    ("NASA's James Webb Telescope Discovers Atmospheres on Distant Exoplanets",
     "CAPE CANAVERAL (AP) - NASA astronomers confirmed new atmospheric findings from the James Webb Space Telescope. Spectroscopic data revealed traces of water vapor and carbon dioxide in the atmosphere of an exoplanet located 120 light-years from Earth. Lead researchers stated that while life has not been discovered, the atmospheric composition provides crucial clues regarding planetary evolution and habitable zones."),
    
    ("European Union Unveils Strict Framework for Artificial Intelligence Governance",
     "BRUSSELS (Reuters) - The European Commission released landmark regulatory guidelines for artificial intelligence applications. The legislative framework establishes risk classification tiers for machine learning systems, requiring mandatory audits for high-risk algorithms used in hiring, biometric identification, and credit scoring. Tech sector representatives welcomed the clear compliance standards."),
    
    ("World Health Organization Reports Decline in Global Infectious Disease Outbreaks",
     "GENEVA (AP) - Epidemiologists at the World Health Organization reported a sustained national and global reduction in viral transmission rates following coordinated public health initiatives. Vaccination drives and improved healthcare access in developing nations contributed significantly to lowering hospital admission numbers over the past quarter."),
    
    ("Tech Giants Announce Open-Source Cybersecurity Standards for Cloud Infrastructure",
     "SAN FRANCISCO (TechCrunch) - Leading cloud computing vendors have established an open-source consortium to standardise encryption protocols and zero-trust authentication models. The unified security guidelines aim to mitigate enterprise data breaches and secure software supply chains worldwide."),
    
    ("Renewable Energy Generation Surpasses Fossil Fuel Share in Major European Grid",
     "BERLIN (Reuters) - Official data released by Germany's federal network agency revealed that renewable energy sources, including wind and solar, accounted for over 58 percent of total electricity generation last quarter. The shift marks a significant milestone in reducing carbon emissions across industrial sectors."),
    
    ("Medical Researchers Achieve Breakthrough in Precision Targeted Oncology",
     "BOSTON (Reuters) - Clinical trial results published in the New England Journal of Medicine demonstrate high efficacy rates for a novel targeted immunotherapy treatment for advanced melanoma. Oncologists reported significant tumor reduction with reduced side effects compared to traditional chemotherapy protocols."),
    
    ("Global Trade Summit Concludes with Agreements on Tariff Reductions",
     "TOKYO (Kyodo) - Trade ministers representing 15 Asia-Pacific nations finalized an international agreement lowering import tariffs on agricultural products, semiconductors, and green technology components. Economic ministers expressed confidence that the accord will stimulate cross-border commerce."),
    
    ("Federal Aviation Administration Approves Next-Generation Air Traffic Control Tech",
     "WASHINGTON (AP) - The FAA completed final certification tests for an upgraded satellite-guided air traffic navigation architecture. Transportation officials noted that the modernized radar framework enhances flight path efficiency, reduces runway delays, and lowers fuel consumption for domestic airlines.")
]

FAKE_NEWS_TEMPLATES = [
    ("SHOCKING EXPOSED: Secret Underground Bunker Discovered Containing World Leader Cloning Lab!",
     "YOU WON'T BELIEVE THIS! Insiders have leaked secret classified documents proving that high-ranking global elites operate an underground secret cloning facility beneath the capital! Whistleblowers claim that political leaders have already been replaced by biological clones controlled by a secret shadow government! Share this before the mainstream media wipes this video from the internet forever!!!"),
    
    ("BOMBSHELL ALERT: Miracle Plant Cures All Known Diseases in 24 Hours - Doctors Suppressing Truth!",
     "BREAKING NEWS! A secret tropical herb discovered deep in the Amazon rainforest completely eradicates all cancers, diabetes, and heart disease in less than one day! However, big pharma corporations and corrupt medical boards are banning the plant because they want to profit off lifelong prescription medications! Click here to order the secret cure before it gets banned!"),
    
    ("EXPOSED: Secret Satellite Array Manipulating Global Weather to Create Fake Storms!",
     "WAKE UP PEOPLE! Leaked military memos reveal that recent hurricanes and heatwaves are 100% artificial engineered weather phenomena created by high-frequency beam towers! Anonymous sources confirm the shadow council is controlling the atmosphere to force citizens into climate lockdowns! Spread the word now!"),
    
    ("PROOFS EMERGE: Secret Microchips Found in Tap Water to Control Human Brainwaves!",
     "UNBELIEVABLE DETAILED REPORT! Independent researchers testing city drinking water discovered microscopic nano-robots programmed to transmit emotional control frequencies directly into human brains! Local authorities refuse to respond to queries, proving a massive conspiracy! Stop drinking tap water immediately!"),
    
    ("MUST SEE: Ancient Alien Artifact Found Under Pyramid Grants Unlimited Free Energy!",
     "HISTORIC COVERUP! Archeologists who breached a hidden chamber inside the Great Pyramid uncovered a zero-point energy reactor left behind by ancient extraterrestrials thousands of years ago! Government agents raided the site within hours and confiscated all evidence to protect oil company profits! Watch the leaked video!"),
    
    ("SECRET DOCUMENTS: World Bank Replacing All Physical Currency with Bio-Digital Tokens Next Month!",
     "CONFIRMED! An anonymous insider at the IMF leaked confidential plans showing that physical cash will be outlawed globally starting next month! Citizens who do not submit to digital RFID body scans will have their banking access terminated instantly! Spread the word to protect your freedom!"),
    
    ("LEAKED VIDEO: Hollywood Celebrities Caught Using Secret Youth Elixir Made From Alien DNA!",
     "HOLLYWOOD SCANDAL! Anonymous hackers breached private cloud servers and exposed shocking video footage showing famous actors consuming synthetic extraterrestrial blood to reverse aging! Big media networks are threatening lawsuits to suppress this groundbreaking story!"),
    
    ("BREAKING: Famous Billionaire Buying Entire Moon to Build Exclusive Luxury Resort for Elites!",
     "YOU HEARD IT HERE FIRST! A tech billionaire has secretly purchased legal ownership of the Moon from a secret international court! Construction has already begun on a glass dome city reserved exclusively for wealthy oligarchs escaping Earth! Regular citizens will be forbidden from viewing the lunar surface!"),
    
    ("SHOCKING DETOX SECRET: Eating Common Kitchen Ingredient Flushes 50 Pounds of Fat overnight!",
     "DOCTORS ARE FURIOUS! A rogue nutritionist revealed a simple 2-minute bedtime trick using a household pantry ingredient that instantly melts away stubborn body fat while you sleep! Weight loss corporations are desperately trying to take down this secret recipe!"),
    
    ("WARNING: Modern Cell Towers Transmitting Frequencies That Mind-Control Household Pets!",
     "PET OWNERS BEWARE! Disturbing new reports reveal that 5G cellular towers emit acoustic waves that force dogs and cats to obey secret government frequencies! Hundreds of pet owners report unusual animal behavior whenever towers are active nearby!")
]

def generate_samples(num_samples=1200):
    """Generates a rich, diverse dataset of Real and Fake news CSVs."""
    real_data = []
    fake_data = []

    subjects_real = ["politics", "worldnews", "Government News", "US_News"]
    subjects_fake = ["News", "politics", "Government News", "left-wing", "US_News"]

    dates = ["December 31, 2021", "January 15, 2022", "March 20, 2022", "June 10, 2023", "October 05, 2023", "February 14, 2024"]

    print(f"Generating synthetic Kaggle-like dataset with {num_samples} samples...")

    for i in range(num_samples // 2):
        # Real sample
        tmpl_title, tmpl_text = random.choice(REAL_NEWS_TEMPLATES)
        var_id = f" [Ref-{i+1000}]"
        extra_fact = f" Official sources confirmed statement on {random.choice(dates)}. Analysts highlighted economic and social implications."
        title = tmpl_title + (f" - Update {i}" if i > 10 else "")
        text = tmpl_text + var_id + extra_fact
        subject = random.choice(subjects_real)
        date_str = random.choice(dates)
        real_data.append({"title": title, "text": text, "subject": subject, "date": date_str, "label": 1})

        # Fake sample
        tmpl_title_f, tmpl_text_f = random.choice(FAKE_NEWS_TEMPLATES)
        var_id_f = f" [Shocking Details #{i+5000}]"
        extra_fake = f" Anonymous whistleblowers leaked files on {random.choice(dates)}. Share this urgent warning before it gets deleted!"
        title_f = tmpl_title_f + (f" !!! Part {i}" if i > 10 else "")
        text_f = tmpl_text_f + var_id_f + extra_fake
        subject_f = random.choice(subjects_fake)
        fake_data.append({"title": title_f, "text": text_f, "subject": subject_f, "date": date_str, "label": 0})

    df_real = pd.DataFrame(real_data)
    df_fake = pd.DataFrame(fake_data)

    df_real[['title', 'text', 'subject', 'date']].to_csv(TRUE_PATH, index=False)
    df_fake[['title', 'text', 'subject', 'date']].to_csv(FAKE_PATH, index=False)

    df_real['class'] = 1
    df_fake['class'] = 0

    df_merged = pd.concat([df_real, df_fake], axis=0).sample(frac=1, random_state=42).reset_index(drop=True)
    df_merged.to_csv(MERGED_PATH, index=False)

    print(f"Successfully saved True.csv ({len(df_real)} items), Fake.csv ({len(df_fake)} items), and merged news_dataset.csv ({len(df_merged)} items).")

def ensure_dataset():
    if not (os.path.exists(FAKE_PATH) and os.path.exists(TRUE_PATH)):
        generate_samples(1200)
    else:
        print("Existing Fake.csv and True.csv found.")
        if not os.path.exists(MERGED_PATH):
            df_real = pd.read_csv(TRUE_PATH)
            df_fake = pd.read_csv(FAKE_PATH)
            df_real['class'] = 1
            df_fake['class'] = 0
            df_merged = pd.concat([df_real, df_fake], axis=0).sample(frac=1, random_state=42).reset_index(drop=True)
            df_merged.to_csv(MERGED_PATH, index=False)

if __name__ == "__main__":
    generate_samples(1200)
