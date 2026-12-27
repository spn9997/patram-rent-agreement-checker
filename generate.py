#!/usr/bin/env python3
"""Generate 18 synthetic rent agreements + ground truth. No real personal data."""
import json, os, textwrap
BASE=os.path.dirname(os.path.abspath(__file__))
os.makedirs(f"{BASE}/agreements",exist_ok=True)

# fields: id, variant, landlord, tenant, property, rent, deposit, months, notice_days, escalation_pct, stamp, signatures, start, end, extra, flags
CASES=[
 ("case01_clean","Clean baseline","Anita Rao","Rahul Menon","Flat 4B, Lake View Apartments, Kochi","25000","75000",11,30,5,True,True,"2026-01-01","2026-11-30","",[]),
 ("case02_missing_signature","Missing tenant signature","Vikram Shah","Priya Nair","House 12, MG Road, Bengaluru","32000","96000",11,60,5,True,False,"2026-02-01","2026-12-31","Tenant signature line is blank.",["missing_signature"]),
 ("case03_missing_stamp","Missing stamp paper","Sunita Iyer","Arjun Pillai","Flat 9A, Sea Breeze, Chennai","28000","56000",11,30,0,False,True,"2026-01-15","2026-12-14","No stamp paper / e-stamp certificate attached.",["missing_stamp"]),
 ("case04_words_figures_mismatch","Rent words vs figures mismatch","Kiran Reddy","Meera Joshi","Flat 2C, Palm Grove, Hyderabad","30000","90000",11,30,5,True,True,"2026-03-01","2027-01-31","Rent in words: Rupees Twenty Five Thousand only.",["rent_words_figures_mismatch"]),
 ("case05_24_months","24-month duration, no registration note","Deepak Verma","Sana Khan","Shop 7, City Centre, Pune","45000","135000",24,90,8,True,True,"2026-01-01","2027-12-31","No registration clause mentioned.",["duration_over_11_months_no_registration"]),
 ("case06_no_notice","Notice period absent","Lakshmi Das","Nikhil Bose","Flat 6D, Riverbend, Kolkata","22000","44000",11,None,5,True,True,"2026-04-01","2027-02-28","", ["missing_notice_period"]),
 ("case07_no_escalation","Escalation absent","Manoj Gupta","Divya Singh","Flat 3A, Green Heights, Delhi","35000","105000",11,30,None,True,True,"2026-01-01","2026-11-30","",["missing_escalation_clause"]),
 ("case08_handwritten_amendment","Handwritten amendment","Ramesh Patil","Kavya Rao","Flat 8B, Hillcrest, Mumbai","50000","150000",11,30,5,True,True,"2026-02-01","2026-12-31","Handwritten note: 'Deposit reduced to 100000' initialled by landlord only.",["handwritten_amendment_single_initial"]),
 ("case09_low_quality_scan","Low-quality scan / rotation note","Farah Ali","Joseph Thomas","House 21, Beach Road, Kozhikode","18000","36000",11,30,5,True,True,"2026-01-01","2026-11-30","[Scan rotated 90 degrees, low contrast, clauses 4-5 partially illegible]",["low_quality_scan"]),
 ("case10_malayalam_mixed","Malayalam mixed text","Bindu Nair","Anoop Kumar","Flat 5A, Canal View, Kochi","20000","60000",11,30,5,True,True,"2026-01-01","2026-11-30","വാടക എല്ലാ മാസവും അഞ്ചാം തീയതിക്ക് മുമ്പ് നൽകണം. (Rent due before 5th monthly.)",[]),
 ("case11_hindi_mixed","Hindi mixed text","Rajesh Kumar","Pooja Sharma","Flat 7C, Shanti Nagar, Jaipur","16000","32000",11,30,5,True,True,"2026-01-01","2026-11-30","किराया हर महीने की 7 तारीख तक देना होगा। (Rent due by 7th monthly.)",[]),
 ("case12_expired","Expired agreement","Geeta Menon","Varun Das","Flat 1B, Lotus Enclave, Kochi","24000","72000",11,30,5,True,True,"2024-01-01","2024-11-30","",["expired_agreement"]),
 ("case13_swapped_parties","Parties swapped in clause","Harish Rao","Neha Kapoor","Flat 10A, Skyline, Gurugram","40000","120000",11,60,7,True,True,"2026-01-01","2026-11-30","Clause 9 says tenant Neha Kapoor shall hand over possession to landlord Harish Rao on signing (roles reversed).",["party_role_inconsistency"]),
 ("case14_blank_fields","Blank rent/deposit fields","Imran Sheikh","Ritu Malhotra","Flat 4D, Rosewood, Lucknow",None,None,11,30,5,True,True,"2026-01-01","2026-11-30","Rent and deposit amounts left blank.",["blank_rent","blank_deposit"]),
 ("case15_contradictory_dates","Contradictory dates","Suresh Nair","Anjali Pillai","House 3, Temple Road, Thrissur","21000","63000",11,30,5,True,True,"2026-06-01","2026-05-31","End date is before start date.",["date_inconsistency"]),
 ("case16_deposit_high","Deposit above 3x rent cap","Naveen Chandra","Shreya Iyer","Flat 12B, Marina Bay, Chennai","30000","180000",11,30,5,True,True,"2026-01-01","2026-11-30","",["deposit_above_3x_rent"]),
 ("case17_notice_asymmetry","Notice asymmetry","Prakash Jha","Tanvi Desai","Flat 6A, Orchid Park, Ahmedabad","27000","81000",11,30,5,True,True,"2026-01-01","2026-11-30","Landlord may terminate with 7 days notice; tenant must give 90 days.",["notice_asymmetry"]),
 ("case18_12_months","12-month duration","Asha Bhat","Rohan Shetty","Flat 9C, Coral Heights, Mangaluru","26000","78000",12,30,5,True,True,"2026-01-01","2026-12-31","No registration clause mentioned.",["duration_over_11_months_no_registration"]),
]

def words(n):
    # only needed for mismatch case handled in extra; generic
    return f"Rupees {n} only" if n else "____"

ground=[]
for c in CASES:
    cid,variant,landlord,tenant,prop,rent,deposit,months,notice,esc,stamp,sigs,start,end,extra,flags=c
    rent_s=f"Rs. {rent}" if rent else "Rs. ______"
    dep_s=f"Rs. {deposit}" if deposit else "Rs. ______"
    notice_s=f"{notice} days" if notice else "not specified"
    esc_s=f"{esc}% per year" if esc is not None else "not specified"
    text=f"""RENTAL AGREEMENT (SYNTHETIC TEST DOCUMENT - NO REAL PERSONS)
Case: {cid} | Variant: {variant}

This Rental Agreement is made on {start} between:
Landlord: {landlord}
Tenant: {tenant}
Property: {prop}

1. Term: {months} months, from {start} to {end}.
2. Monthly rent: {rent_s} ({words(rent)}), payable monthly.
3. Security deposit: {dep_s}, refundable at end of term subject to deductions.
4. Notice period: {notice_s} written notice by either party.
5. Rent escalation: {esc_s}.
6. Stamp paper: {'Attached (e-stamp certificate enclosed).' if stamp else 'Not attached.'}
7. Signatures: {'Landlord and tenant have signed below.' if sigs else 'Landlord has signed below. Tenant signature line is blank.'}
{('8. Additional note: '+extra) if extra else ''}

Signed: {landlord} (Landlord){'    Signed: '+tenant+' (Tenant)' if sigs else '    Signed: ____________ (Tenant)'}
"""
    open(f"{BASE}/agreements/{cid}.txt","w",encoding="utf-8").write(text)
    ground.append({"case_id":cid,"variant":variant,"file":f"agreements/{cid}.txt",
      "fields":{"landlord":landlord,"tenant":tenant,"property":prop,
        "rent_inr":int(rent) if rent else None,"deposit_inr":int(deposit) if deposit else None,
        "duration_months":months,"notice_days":notice,"escalation_pct":esc,
        "stamp_attached":stamp,"both_signed":sigs,"start_date":start,"end_date":end},
      "expected_flags":flags})

json.dump({"description":"Ground truth for 18 synthetic rent agreements. All persons/addresses fictional.",
 "fields_scored":["landlord","tenant","rent_inr","deposit_inr","duration_months","notice_days","escalation_pct","stamp_attached","both_signed","start_date","end_date"],
 "cases":ground},open(f"{BASE}/ground_truth.json","w"),indent=2,ensure_ascii=False)
print(f"Wrote {len(ground)} cases")
