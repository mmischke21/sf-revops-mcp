"""Snapshot of the demo dev org (open opps, accounts, unconverted leads), 2026-09-24.
Compact tuples expanded into the record shape simple-salesforce returns."""

TODAY = "2026-09-24"

# (Id suffix, Name, Account, Stage, Amount, CloseDate, NextStep)
_OPPS = [
 ("jJ","Dickenson Mobile Generators","Dickenson plc","Qualification",15000,"2026-07-28",None),
 ("jK","United Oil Office Portable Generators","United Oil & Gas Corp.","Negotiation/Review",125000,"2026-07-16",None),
 ("jN","Grand Hotels Kitchen Generator","Grand Hotels & Resorts Ltd","Id. Decision Makers",15000,"2026-06-06",None),
 ("jO","United Oil Refinery Generators","United Oil & Gas Corp.","Proposal/Price Quote",270000,"2026-08-30",None),
 ("jQ","Grand Hotels Guest Portable Generators","Grand Hotels & Resorts Ltd","Value Proposition",250000,"2026-09-14",None),
 ("jT","Pyramid Emergency Generators","Pyramid Construction Inc.","Prospecting",100000,"2026-07-24",None),
 ("jU","Express Logistics Portable Truck Generators","Express Logistics and Transport","Value Proposition",80000,"2026-06-09",None),
 ("jV","GenePoint Lab Generators","GenePoint","Id. Decision Makers",60000,"2026-09-08",None),
 ("jX","United Oil Installations","United Oil & Gas Corp.","Negotiation/Review",270000,"2026-07-12",None),
 ("je","University of AZ Installations","University of Arizona","Proposal/Price Quote",100000,"2026-06-12",None),
 ("jf","Express Logistics SLA","Express Logistics and Transport","Perception Analysis",120000,"2026-06-10",None),
 ("jm","United Oil Plant Standby Generators","United Oil & Gas Corp.","Needs Analysis",675000,"2026-08-09",None),
 ("jn","Edge Emergency Generator","Edge Communications","Id. Decision Makers",35000,"2026-09-20",None),
 ("Ic","University - Implementation Services - FY26","University of Arizona","Needs Analysis",101000,"2026-06-10","Legal redlines"),
 ("Id","Pyramid - Renewal - FY26","Pyramid Construction Inc.","Qualification",None,"2026-12-22","Legal redlines"),
 ("Ie","Dickenson - Expansion Seats - FY26","Dickenson plc","Proposal/Price Quote",213000,"2026-11-17",None),
 ("If","Express - Platform License - FY26","Express Logistics and Transport","Value Proposition",None,"2026-12-13","Pricing approval"),
 ("Ig","United - Platform License - FY26","United Oil & Gas, Singapore","Needs Analysis",296000,"2026-06-12","Send proposal"),
 ("Ii","Burlington - Data Add-on - FY26","Burlington Textiles Corp of America","Perception Analysis",169000,"2026-12-10","Send proposal"),
 ("Ij","University - Premium Support - FY26","University of Arizona","Qualification",172000,"2026-06-04","Security review"),
 ("Ik","United - Platform License - FY26","United Oil & Gas, UK","Value Proposition",1,"2026-10-24","Send proposal"),
 ("Il","GenePoint - Implementation Services - FY26","GenePoint","Value Proposition",None,"2026-12-29","Exec sponsor call"),
 ("Im","United - Implementation Services - FY26","United Oil & Gas, Singapore","Perception Analysis",132000,"2026-09-02","Send proposal"),
 ("In","Pyramid - Data Add-on - FY27","Pyramid Construction Inc.","Perception Analysis",69000,"2027-02-08","Security review"),
 ("Io","University - Data Add-on - FY26","University of Arizona","Negotiation/Review",67000,"2026-11-09",None),
 ("Ip","Burlington - Data Add-on - FY26","Burlington Textiles Corp of America","Proposal/Price Quote",100000,"2026-07-23","Schedule demo"),
 ("Iq","United - Pilot - FY26","United Oil & Gas Corp.","Qualification",63000,"2026-06-18","Schedule demo"),
 ("Ir","Burlington - Platform License - FY26","Burlington Textiles Corp of America","Prospecting",432000,"2026-09-30","Exec sponsor call"),
 ("Is","United - Renewal - FY27","United Oil & Gas, Singapore","Needs Analysis",78000,"2027-02-24","Legal redlines"),
 ("It","GenePoint - Pilot - FY26","GenePoint","Qualification",294000,"2026-06-15","Security review"),
 ("Iu","Pyramid - Expansion Seats - FY26","Pyramid Construction Inc.","Negotiation/Review",269000,"2026-10-05",None),
 ("Iv","Edge - Data Add-on - FY26","Edge Communications","Id. Decision Makers",222000,"2026-10-05","Security review"),
 ("Iz","GenePoint - Pilot - FY27","GenePoint","Proposal/Price Quote",35000,"2027-02-22","Schedule demo"),
 ("J0","United - Pilot - FY26","United Oil & Gas Corp.","Negotiation/Review",None,"2026-10-30","Send proposal"),
 ("J1","Burlington - Platform License - FY27","Burlington Textiles Corp of America","Qualification",166000,"2027-01-20","Schedule demo"),
 ("J2","Express - Expansion Seats - FY26","Express Logistics and Transport","Negotiation/Review",None,"2026-10-14","Send proposal"),
 ("J4","Grand - Implementation Services - FY26","Grand Hotels & Resorts Ltd","Prospecting",73000,"2026-10-12","Schedule demo"),
 ("J5","United - Renewal - FY26","United Oil & Gas Corp.","Qualification",185000,"2026-10-07","Pricing approval"),
 ("J6","Pyramid - Platform License - FY26","Pyramid Construction Inc.","Qualification",159000,"2026-10-08","Send proposal"),
 ("J9","GenePoint - Expansion Seats - FY26","GenePoint","Qualification",129000,"2026-09-28","Pricing approval"),
 ("JA","Edge - Renewal - FY26","Edge Communications","Needs Analysis",263000,"2026-07-11","Exec sponsor call"),
 ("JB","University - Data Add-on - FY26","University of Arizona","Prospecting",158000,"2026-11-23","Legal redlines"),
 ("JC","United - Platform License - FY26","United Oil & Gas, Singapore","Perception Analysis",78000,"2026-10-25",None),
 ("JD","United - Data Add-on - FY26","United Oil & Gas, UK","Id. Decision Makers",194000,"2026-10-22","Pricing approval"),
 ("JE","Dickenson - Platform License - FY26","Dickenson plc","Needs Analysis",70000,"2026-12-29","Security review"),
 ("JF","GenePoint - Platform License - FY26","GenePoint","Qualification",26000,"2026-12-01","Legal redlines"),
 ("JG","Express - Expansion Seats - FY26","Express Logistics and Transport","Qualification",21000,"2026-12-13","Send proposal"),
 ("JI","Dickenson - Platform License - FY26","Dickenson plc","Prospecting",None,"2026-10-28","Exec sponsor call"),
 ("JJ","Express - Expansion Seats - FY26","Express Logistics and Transport","Negotiation/Review",47000,"2026-10-02",None),
 ("JK","University - Implementation Services - FY26","University of Arizona","Value Proposition",None,"2026-11-03","Schedule demo"),
 ("JL","Pyramid - Renewal - FY27","Pyramid Construction Inc.","Value Proposition",56000,"2027-01-30","Security review"),
 ("JM","United - Pilot - FY26","United Oil & Gas, Singapore","Negotiation/Review",290000,"2026-08-18","Pricing approval"),
 ("JN","Edge - Platform License - FY26","Edge Communications","Qualification",12500000,"2026-11-08","Send proposal"),
 ("JO","Edge - Renewal - FY27","Edge Communications","Id. Decision Makers",131000,"2027-01-05","Pricing approval"),
 ("JQ","GenePoint - Expansion Seats - FY26","GenePoint","Qualification",205000,"2026-05-30","Exec sponsor call"),
 ("JR","Express - Expansion Seats - FY26","Express Logistics and Transport","Qualification",21000,"2026-12-13","Send proposal"),
]
OPPS = [
    {"Id": "006" + i, "Name": n, "Account": {"Name": a}, "StageName": s, "Amount": amt,
     "CloseDate": cd, "NextStep": ns, "IsClosed": False, "IsWon": False, "Owner": {"Name": "Michael Mischke"}}
    for i, n, a, s, amt, cd, ns in _OPPS
]

# (Id, Name, Website, Industry, BillingState)
_ACCTS = [
 ("A01","Edge Communications","http://edgecomm.com","Electronics","TX"),
 ("A02","Burlington Textiles Corp of America","www.burlington.com","Apparel","NC"),
 ("A03","Pyramid Construction Inc.","www.pyramid.com","Construction",None),
 ("A04","Dickenson plc","dickenson-consulting.com","Consulting","KS"),
 ("A05","Grand Hotels & Resorts Ltd","www.grandhotels.com","Hospitality","IL"),
 ("A06","United Oil & Gas Corp.","http://www.uos.com","Energy","NY"),
 ("A07","Express Logistics and Transport","www.expressl&t.net","Transportation","OR"),
 ("A08","University of Arizona","www.universityofarizona.com","Education","AZ"),
 ("A09","United Oil & Gas, UK","http://www.uos.com","Energy","UK"),
 ("A10","United Oil & Gas, Singapore","http://www.uos.com","Energy","Singapore"),
 ("A11","GenePoint","www.genepoint.com","Biotechnology","CA"),
 ("A12","sForce","www.sforce.com",None,"CA"),
 ("A13","Sample Account for Entitlements",None,None,None),
 ("A14","Keystone Manufacturing","keystonemfg.com",None,None),
 ("A15","Acme Robotics","acmerobotics.com","Manufacturing","North Carolina"),
 ("A16","ACME Robotics Inc.","www.acmerobotics.com","Manufacturing","North Carolina"),
 ("A17","Acme Robotics, Inc","https://acmerobotics.com",None,"North Carolina"),
 ("A18","Northwind Health","northwindhealth.io","Healthcare","North Carolina"),
 ("A19","Northwind Health Systems","northwindhealth.io","Healthcare","North Carolina"),
 ("A20","Brightline Logistics","brightlinelogistics.com","Transportation","North Carolina"),
 ("A21","Summit Ridge Software","summitridge.dev","Technology","Texas"),
 ("A22","Summit Ridge Software LLC","summitridge.dev",None,"Texas"),
 ("A23","Harbor & Pine Financial","harborpine.com","Finance","Massachusetts"),
 ("A24","Cobalt Retail Group","cobaltretail.com","Retail","Illinois"),
 ("A25","Evergreen Analytics",None,"Technology","Washington"),
 ("A26","Keystone Manufacturing","keystonemfg.com",None,None),
 ("A27","Bluewater Hospitality","bluewaterhotels.com","Hospitality","Florida"),
 ("A28","Orion Energy Partners","orionenergy.com","Energy","Texas"),
 ("A29","Tarheel Biotech","tarheelbio.com","Biotechnology","North Carolina"),
]
ACCOUNTS = [{"Id": i, "Name": n, "Website": w, "Industry": ind, "BillingState": st} for i, n, w, ind, st in _ACCTS]

# New demo leads only: (First, Last, Company, Email, Phone, Industry, LeadSource, State)
_LEADS = [
 ("Priya","Shah","Acme Robotics","priya.shah@acmerobotics.com","(919) 555-0110","Manufacturing","Web","North Carolina"),
 ("Priya","Shah","ACME Robotics Inc","pshah@acmerobotics.com",None,None,"Trade Show","North Carolina"),
 ("Marcus","Reed","Brightline Logistics","marcus.reed@brightlinelogistics.com","(704) 555-0102","Transportation","Partner Referral","North Carolina"),
 ("Elena","Novak","Summit Ridge Software","elena@summitridge.dev",None,"Technology","Web","Texas"),
 ("Fatima","Ali","Northwind Health","fatima.ali@northwindhealth.io","(919) 555-0145",None,"Web","North Carolina"),
 ("Tom","Becker","Keystone Manufacturing",None,None,None,None,None),
 ("Grace","Liu","Evergreen Analytics","grace@evergreenanalytics.com","(206) 555-0131","Technology","Web","Washington"),
 ("Diego","Martinez","Orion Energy Partners","dmartinez@orionenergy.com","(713) 555-0167","Energy","Phone Inquiry","Texas"),
 ("Hannah","Weber","Harbor & Pine Financial","hannah.weber@harborpine.com",None,"Finance","Partner Referral","Massachusetts"),
 ("Sam","Patel","Tarheel Biotech","sam.patel@tarheelbio.com","(919) 555-0156","Biotechnology","Web","North Carolina"),
 ("Test","Test","Test Company","test@test.com",None,None,None,None),
 ("Liam","O'Connor","Summit Ridge Software LLC","liam.oconnor@summitridge.dev",None,None,"Purchased List","Texas"),
 ("Aisha","Johnson","GenePoint","aisha.johnson@genepoint.com","(650) 555-0140","Biotechnology","Web","California"),
 ("Noah","Fischer","Pyramid Construction","noah.fischer@pyramidconstruction.com",None,"Construction","Other",None),
 ("Mia","Rossi","Edge Communications","mia.rossi@edgecomm.com","(512) 555-0191","Electronics","Phone Inquiry","Texas"),
 ("Ethan","Clark","Gmail Inc","ethan.clark1988@gmail.com",None,None,"Web","North Carolina"),
 ("Sofia","Hernandez","Cobalt Retail Group","sofia.hernandez@cobaltretail.com","(312) 555-0189","Retail","Trade Show","Illinois"),
 ("James","Walker","Express Logistics and Transport","jwalker@expresslt.com",None,"Transportation",None,"Oregon"),
 # two rows the Salesforce import rejected, kept here to test email validation
 ("Jonah","Kim","Cobalt Retail Group","jonah.kim@cobaltretail","(312) 555-0109","Retail","Purchased List","Illinois"),
 ("Olivia","Brooks","Bluewater Hospitality","olivia.brooks@bluewaterhotels","(305) 555-0178","Hospitality","Web","Florida"),
]
LEADS = [
    {"Id": f"L{n:02d}", "FirstName": f, "LastName": l, "Company": c, "Email": e, "Phone": p,
     "Industry": ind, "LeadSource": src, "State": st}
    for n, (f, l, c, e, p, ind, src, st) in enumerate(_LEADS, 1)
]
