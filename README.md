# MDAC-Autofill

Auto-fills the [Malaysia Digital Arrival Card (MDAC)](https://imigresen-online.imi.gov.my/mdac/main?registerMain) form for each traveler in your group. You enter the trip dates, the script fills everything, and you review + submit each form yourself.

---

## Setup

```bash
cd ~/Desktop/MDAC-Autofill
pip3 install -r requirements.txt
playwright install chromium
```

---

## Configure travelers

```bash
cp config/travelers.csv.example config/travelers.csv
```

Open `config/travelers.csv` and fill in real details for each family member. Set the `traveling` column to `Yes` for everyone going on the current trip, `No` to skip them.

**`travelers.csv` columns:**

| Column | Example | Notes |
|--------|---------|-------|
| `traveling` | Yes / No | Yes = fill form for this person |
| `name` | John Doe | Full name as on passport |
| `passport_number` | A1234567 | |
| `nationality` | SGP | 3-letter ISO country code |
| `place_of_birth` | SGP | 3-letter ISO country code |
| `dob` | 15/01/1980 | DD/MM/YYYY |
| `sex` | Male / Female | |
| `passport_expiry` | 30/06/2030 | DD/MM/YYYY |
| `email` | john@email.com | |
| `country_code` | 65 | Phone country code (number only) |
| `mobile` | 91234567 | Without country code |
| `transport_number` | SGB1234A | Car plate (or flight/bus number) |
| `accommodation_type` | hotel | hotel / friends / others |
| `accommodation_address1` | 123 Jalan Abc | First line of address |
| `accommodation_address2` |  | Optional second line |
| `accommodation_state` | johor | State name (see list below) |
| `accommodation_city` | JOHOR BAHRU | City name as shown in MDAC dropdown |
| `accommodation_postcode` | 80000 | |

**Valid state names:** johor, kedah, kelantan, melaka, negeri sembilan, pahang, pulau pinang, perak, perlis, selangor, terengganu, sabah, sarawak, kuala lumpur, labuan, putrajaya

---

## Run

```bash
python3 fill_mdac.py
```

The script will:
1. Show you who is traveling on this trip
2. Ask for the arrival and departure dates (same for all travelers)
3. Open a browser window and fill the form for each person
4. Pause so you can review, complete the CAPTCHA, and submit
5. Move on to the next person after you press Enter

---

## Privacy note

`config/travelers.csv` contains passport numbers and personal data. It is excluded from git (`.gitignore`) so it stays on your device only.

---

## Folder structure

```
MDAC-Autofill/
├── fill_mdac.py              # Main script
├── requirements.txt
├── .gitignore
├── config/
│   ├── travelers.csv.example # Template — safe to commit
│   └── travelers.csv         # Your real data — git-ignored
└── README.md
```
