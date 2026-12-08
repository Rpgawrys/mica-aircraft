# Aircraft knowledge graph base data

Baseline structured data for nine fighter aircraft: the aircraft themselves, the weapons and defensive systems they carry, and the countries that operate them. Each section is one table. Rows in the assignment tables link an aircraft to a weapon, a defensive system, or an operator country.

## Aircraft

| Aircraft_Name | Manufacturer | Origin_Country | Generation | Role | First_Flight_Year | In_Service_Year | Status | Max_Speed_kmh_Nominal | Max_Speed_kmh_Min | Max_Speed_kmh_Max | Cruise_Speed_kmh | Supercruise_kmh | Supercruise_Capable | Service_Ceiling_m | Combat_Radius_km_Nominal | Combat_Radius_km_Min | Combat_Radius_km_Max | Ferry_Range_km | Empty_Weight_kg | MTOW_kg | Hardpoints | Max_Weapon_Load_kg | Internal_Weapons_Bay | RCS_m2_Nominal | RCS_m2_Min | RCS_m2_Max | Radar_Type | Radar_Model | Radar_Score | Engine_Count | Engine_Model | Thrust_per_Engine_kN | Thrust_Vectoring | Internal_Fuel_kg | Fuel_Consumption_Cruise_kg_h | Units_Produced | Unit_Cost_M_USD | Cost_per_Flight_Hour_USD | Number_of_Operators | Missile_Score | EW_Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F-22A Raptor | Lockheed Martin | USA | 5 | Air Superiority | 1997 | 2005 | Operational | 2130 | 2023.5 | 2236.5 | 1060 | 1810 | Yes | 15000 | 759 | 683.1 | 834.9 | 3330 | 19700 | 38000 | 12 | 5000 | Yes | 0.0001 | 0.000085 | 0.000115 | AESA | AN/APG-77 | 0.9 | 2 | Pratt & Whitney F119-PW-100 | 156 | Yes | 8200 | 4100 | 195 | 150 | 70000 | 1 | 0.9 | 0.95 |
| F-35A Lightning II | Lockheed Martin | USA | 5 | Multirole | 2006 | 2016 | Operational | 1960 | 1862 | 2058 | 1050 | 0 | No | 15240 | 1093 | 983.7 | 1202.3 | 2800 | 13170 | 31800 | 10 | 10000 | Yes | 0.005 | 0.00425 | 0.00575 | AESA | AN/APG-81 | 0.95 | 1 | Pratt & Whitney F135-PW-100 | 191 | No | 8278 | 2800 | 1000 | 82 | 42000 | 20 | 0.9 | 1 |
| F-16C Fighting Falcon | Lockheed Martin | USA | 4 | Multirole | 1974 | 1978 | Operational | 2120 | 2014 | 2226 | 900 | 0 | No | 15240 | 550 | 495 | 605 | 4220 | 8570 | 21772 | 9 | 7700 | No | 5 | 4.25 | 5.75 | Mechanically Scanned | AN/APG-68 | 0.25 | 1 | General Electric F110-GE-100 | 129 | No | 3175 | 2500 | 4604 | 35 | 22000 | 25 | 0.75 | 0.4 |
| Su-57 Felon | Sukhoi | Russia | 5 | Multirole | 2010 | 2020 | Operational | 2135 | 2028.25 | 2241.75 | 1100 | 1400 | Yes | 20000 | 1500 | 1350 | 1650 | 3500 | 18000 | 35000 | 12 | 7400 | Yes | 0.3 | 0.255 | 0.345 | AESA | Sh121 MIRES | 0.95 | 2 | Saturn AL-41F1 | 147 | Yes | 10300 | 3500 | 32 | 42 | 35000 | 1 | 0.9 | 0.75 |
| Su-35S Flanker-E | Sukhoi | Russia | 4++ | Air Superiority | 2008 | 2014 | Operational | 2500 | 2375 | 2625 | 980 | 0 | No | 18000 | 1600 | 1440 | 1760 | 4500 | 18400 | 34500 | 12 | 8000 | No | 3 | 2.55 | 3.45 | PESA | Irbis-E N035 | 0.5 | 2 | Saturn AL-41F1S | 142 | Yes | 11500 | 3800 | 172 | 50 | 18000 | 5 | 0.9 | 0.5 |
| J-20 Mighty Dragon | Chengdu | China | 5 | Air Superiority | 2011 | 2017 | Operational | 2100 | 1995 | 2205 | 1050 | 0 | Yes | 20000 | 1100 | 990 | 1210 | 5500 | 17000 | 37000 | 8 | 7500 | Yes | 0.01 | 0.0085 | 0.0115 | AESA | Type 1475 KLJ-5 | 0.7 | 2 | WS-15 | 180 | Yes | 11000 | 3400 | 250 | 110 | 40000 | 1 | 0.85 | 0.65 |
| JF-17 Block 3 Thunder | CAC/PAC | China/Pakistan | 4.5 | Multirole | 2003 | 2007 | Operational | 1960 | 1862 | 2058 | 880 | 0 | No | 16920 | 1352 | 1216.8 | 1487.2 | 3482 | 6586 | 12700 | 7 | 3800 | No | 3 | 2.55 | 3.45 | AESA | KLJ-7A | 0.6 | 1 | Klimov RD-93 | 84 | No | 2330 | 1800 | 175 | 32 | 8000 | 3 | 0.85 | 0.35 |
| Eurofighter Typhoon | Eurofighter | Europe | 4.5 | Multirole | 1994 | 2003 | Operational | 2495 | 2370.25 | 2619.75 | 1000 | 1530 | Yes | 19812 | 1389 | 1250.1 | 1527.9 | 3790 | 11000 | 23500 | 13 | 7500 | No | 1 | 0.85 | 1.15 | AESA | Captor-E | 0.7 | 2 | Eurojet EJ200 | 90 | No | 5000 | 2900 | 680 | 110 | 40000 | 9 | 0.9 | 0.7 |
| Dassault Rafale | Dassault | France | 4.5 | Multirole | 1986 | 2001 | Operational | 1912 | 1816.4 | 2007.6 | 980 | 0 | No | 15835 | 1850 | 1665 | 2035 | 3700 | 10300 | 24500 | 14 | 9500 | No | 1 | 0.85 | 1.15 | AESA | RBE2 AA | 0.7 | 2 | Snecma M88-2 | 75 | No | 4700 | 2400 | 234 | 95 | 35000 | 7 | 0.9 | 0.75 |

## Weapons

| Weapon_Name | Type | Guidance | Range_km | Warhead_kg | Origin_Country |
| --- | --- | --- | --- | --- | --- |
| AIM-120C-7 AMRAAM | AAM-BVR | active radar homing | 105 | 18 | USA |
| AIM-9X Sidewinder Block II | AAM-WVR | imaging infrared homing | 35 | 9.4 | USA |
| AIM-260 JATM | AAM-BVR | active radar homing, datalink-updated | 200 |  | USA |
| GBU-39 Small Diameter Bomb | BOMB | GPS/INS | 110 | 93 | USA |
| GBU-31 JDAM | BOMB | GPS/INS | 28 | 890 | USA |
| R-77-1 (RVV-SD) | AAM-BVR | active radar homing | 110 | 22.5 | Russia |
| R-73 (AA-11 Archer) | AAM-WVR | infrared homing | 30 | 7.4 | Russia |
| R-37M | AAM-BVR | active radar homing, inertial midcourse | 300 | 60 | Russia |
| Kh-38M | AGM | laser/TV/active radar seeker family | 40 | 250 | Russia |
| PL-15 | AAM-BVR | active radar homing (AESA seeker) | 200 | 20 | China |
| PL-10 | AAM-WVR | imaging infrared homing | 20 | 10 | China |
| PL-5E II | AAM-WVR | infrared homing | 18 | 9 | China |
| SD-10 (PL-12 export) | AAM-BVR | active radar homing | 100 | 20 | China |
| MBDA Meteor | AAM-BVR | active radar homing, ramjet-sustained, datalink-updated | 200 | 24 | Europe |
| MBDA MICA | AAM-BVR/WVR | active radar or imaging infrared (dual seeker family) | 80 | 12 | France |
| MBDA ASRAAM | AAM-WVR | imaging infrared homing | 25 | 10 | Europe |

## Aircraft to weapon assignments

| Aircraft_Name | Weapon_Name | Integration_Status | Qty_Typical |
| --- | --- | --- | --- |
| F-22A Raptor | AIM-120C-7 AMRAAM | Operational | 6 |
| F-22A Raptor | AIM-9X Sidewinder Block II | Operational | 2 |
| F-35A Lightning II | AIM-120C-7 AMRAAM | Operational | 4 |
| F-35A Lightning II | AIM-9X Sidewinder Block II | Operational | 2 |
| F-35A Lightning II | GBU-39 Small Diameter Bomb | Operational | 4 |
| F-35A Lightning II | GBU-31 JDAM | Operational | 2 |
| F-16C Fighting Falcon | AIM-120C-7 AMRAAM | Operational | 4 |
| F-16C Fighting Falcon | AIM-9X Sidewinder Block II | Operational | 2 |
| F-16C Fighting Falcon | GBU-31 JDAM | Operational | 2 |
| F-16C Fighting Falcon | GBU-39 Small Diameter Bomb | Operational | 4 |
| Su-57 Felon | R-77-1 (RVV-SD) | Operational | 4 |
| Su-57 Felon | R-73 (AA-11 Archer) | Operational | 2 |
| Su-57 Felon | R-37M | Operational | 2 |
| Su-57 Felon | Kh-38M | Operational | 2 |
| Su-35S Flanker-E | R-77-1 (RVV-SD) | Operational | 4 |
| Su-35S Flanker-E | R-73 (AA-11 Archer) | Operational | 2 |
| Su-35S Flanker-E | R-37M | Operational | 2 |
| J-20 Mighty Dragon | PL-15 | Operational | 4 |
| J-20 Mighty Dragon | PL-10 | Operational | 2 |
| JF-17 Block 3 Thunder | PL-5E II | Operational | 2 |
| JF-17 Block 3 Thunder | SD-10 (PL-12 export) | Operational | 4 |
| Eurofighter Typhoon | MBDA Meteor | Operational | 4 |
| Eurofighter Typhoon | MBDA ASRAAM | Operational | 2 |
| Dassault Rafale | MBDA MICA | Operational | 4 |
| Dassault Rafale | MBDA Meteor | Operational | 2 |

## Defensive systems

| System_Name | System_Type | Description |
| --- | --- | --- |
| AN/ALR-94 / AN/ALE-52 Integrated EW Suite | INTERNAL_EW_SUITE | F-22A integrated radar warning receiver and towed-decoy self-protection suite |
| AN/ALQ-239 Barracuda | INTERNAL_EW_SUITE | F-35 integrated core EW system |
| AN/ALQ-184 | EW_JAMMING_POD | Podded self-protection jammer for legacy F-16/F-15/F/A-18 fleets |
| AN/ALE-47 CMDS | CHAFF_FLARE_DISPENSER | Common US countermeasure dispensing system |
| L402 Himalayas | INTERNAL_EW_SUITE | Su-57 integrated electronic warfare suite |
| Khibiny-M (L175M) | EW_JAMMING_POD | Wingtip-mounted jamming pod fielded on Su-35S |
| APP-50 dispenser family | CHAFF_FLARE_DISPENSER | Common Russian countermeasure dispenser family |
| Type 8607 Integrated EW Suite | INTERNAL_EW_SUITE | Baseline J-20 integrated electronic warfare suite |
| J-20 Distributed Aperture EW Suite (assessed) | INTERNAL_EW_SUITE | Assessed successor to the Type 8607 suite; not yet confirmed as fielded baseline, exists only via Evidence/ev_report_j20_ew_upgrade |
| KG600 jamming pod | EW_JAMMING_POD | Externally podded jammer used on non-stealth Chinese/Pakistani fighters |
| BM/KZ dispenser series | CHAFF_FLARE_DISPENSER | Common Chinese countermeasure dispenser series |
| Praetorian DASS | INTERNAL_EW_SUITE | Eurofighter Typhoon integrated defensive aids sub-system |
| SPECTRA | INTERNAL_EW_SUITE | Dassault Rafale integrated defensive aids suite |

## Aircraft to defensive system assignments

| Aircraft_Name | System_Name |
| --- | --- |
| F-22A Raptor | AN/ALR-94 / AN/ALE-52 Integrated EW Suite |
| F-22A Raptor | AN/ALE-47 CMDS |
| F-35A Lightning II | AN/ALQ-239 Barracuda |
| F-35A Lightning II | AN/ALE-47 CMDS |
| F-16C Fighting Falcon | AN/ALQ-184 |
| F-16C Fighting Falcon | AN/ALE-47 CMDS |
| Su-57 Felon | L402 Himalayas |
| Su-57 Felon | APP-50 dispenser family |
| Su-35S Flanker-E | Khibiny-M (L175M) |
| Su-35S Flanker-E | APP-50 dispenser family |
| J-20 Mighty Dragon | Type 8607 Integrated EW Suite |
| J-20 Mighty Dragon | BM/KZ dispenser series |
| JF-17 Block 3 Thunder | KG600 jamming pod |
| JF-17 Block 3 Thunder | BM/KZ dispenser series |
| Eurofighter Typhoon | Praetorian DASS |
| Dassault Rafale | SPECTRA |

## Operator countries

| Country_Name | Region |
| --- | --- |
| Algeria | North Africa |
| Australia | Oceania |
| Austria | Europe |
| Chile | South America |
| China | East Asia |
| Croatia | Europe |
| Egypt | Middle East |
| France | Europe |
| Germany | Europe |
| Greece | Europe |
| India | South Asia |
| Indonesia | Southeast Asia |
| Iran | Middle East |
| Israel | Middle East |
| Italy | Europe |
| Japan | East Asia |
| Jordan | Middle East |
| Kuwait | Middle East |
| Myanmar | Southeast Asia |
| Netherlands | Europe |
| Nigeria | West Africa |
| Norway | Europe |
| Oman | Middle East |
| Pakistan | South Asia |
| Poland | Europe |
| Qatar | Middle East |
| Russia | Eurasia |
| Saudi Arabia | Middle East |
| South Korea | East Asia |
| Spain | Europe |
| Taiwan | East Asia |
| Turkey | Middle East |
| USA | North America |
| United Kingdom | Europe |

## Aircraft to operator assignments

| Country_Name | Aircraft_Name | Variant | Quantity_Est | Since_Year | Source |
| --- | --- | --- | --- | --- | --- |
| USA | F-22A Raptor | F-22A | 186 | 2005 | original_dataset |
| USA | F-35A Lightning II | F-35A | 450 | 2016 | original_dataset |
| United Kingdom | F-35A Lightning II | F-35A | 40 | 2018 | synthetic |
| Italy | F-35A Lightning II | F-35A | 30 | 2018 | synthetic |
| Netherlands | F-35A Lightning II | F-35A | 24 | 2019 | synthetic |
| Australia | F-35A Lightning II | F-35A | 60 | 2018 | synthetic |
| Norway | F-35A Lightning II | F-35A | 40 | 2017 | synthetic |
| Israel | F-35A Lightning II | F-35A | 33 | 2016 | synthetic |
| Japan | F-35A Lightning II | F-35A | 40 | 2019 | synthetic |
| South Korea | F-35A Lightning II | F-35A | 40 | 2019 | synthetic |
| Poland | F-35A Lightning II | F-35A | 32 | 2024 | synthetic |
| USA | F-16C Fighting Falcon | F-16C Block 50/52 | 700 | 1978 | original_dataset |
| Israel | F-16C Fighting Falcon | F-16C/D | 175 | 1987 | synthetic |
| Egypt | F-16C Fighting Falcon | F-16C/D | 220 | 1982 | synthetic |
| Turkey | F-16C Fighting Falcon | F-16C/D | 245 | 1987 | synthetic |
| Greece | F-16C Fighting Falcon | F-16C/D | 154 | 1988 | synthetic |
| Poland | F-16C Fighting Falcon | F-16C/D Block 52+ | 48 | 2006 | synthetic |
| South Korea | F-16C Fighting Falcon | KF-16C/D | 160 | 1986 | synthetic |
| Taiwan | F-16C Fighting Falcon | F-16A/B upgraded to V | 143 | 1997 | synthetic |
| Chile | F-16C Fighting Falcon | F-16C/D Block 50 | 10 | 2006 | synthetic |
| Jordan | F-16C Fighting Falcon | F-16A/B/C/D | 63 | 1997 | synthetic |
| Russia | Su-57 Felon | Su-57 | 30 | 2020 | original_dataset |
| Russia | Su-35S Flanker-E | Su-35S | 100 | 2014 | original_dataset |
| China | Su-35S Flanker-E | Su-35SK | 24 | 2018 | synthetic |
| Egypt | Su-35S Flanker-E | Su-35S | 24 | 2024 | synthetic |
| Iran | Su-35S Flanker-E | Su-35S | 24 | 2025 | synthetic |
| Algeria | Su-35S Flanker-E | Su-35S | 14 | 2019 | synthetic |
| China | J-20 Mighty Dragon | J-20 | 250 | 2017 | original_dataset |
| Pakistan | JF-17 Block 3 Thunder | JF-17 Block 3 | 150 | 2007 | original_dataset |
| Myanmar | JF-17 Block 3 Thunder | JF-17 Block 2 | 16 | 2018 | synthetic |
| Nigeria | JF-17 Block 3 Thunder | JF-17 Block 2 | 6 | 2021 | synthetic |
| United Kingdom | Eurofighter Typhoon | Typhoon | 160 | 2003 | original_dataset |
| Germany | Eurofighter Typhoon | Typhoon | 138 | 2004 | synthetic |
| Italy | Eurofighter Typhoon | Typhoon | 96 | 2004 | synthetic |
| Spain | Eurofighter Typhoon | Typhoon | 73 | 2004 | synthetic |
| Austria | Eurofighter Typhoon | Typhoon | 15 | 2007 | synthetic |
| Saudi Arabia | Eurofighter Typhoon | Typhoon | 72 | 2009 | synthetic |
| Oman | Eurofighter Typhoon | Typhoon | 12 | 2017 | synthetic |
| Kuwait | Eurofighter Typhoon | Typhoon | 28 | 2020 | synthetic |
| Qatar | Eurofighter Typhoon | Typhoon | 24 | 2022 | synthetic |
| France | Dassault Rafale | Rafale C/B | 137 | 2001 | original_dataset |
| Egypt | Dassault Rafale | Rafale EM/DM | 54 | 2015 | synthetic |
| Qatar | Dassault Rafale | Rafale QA/QB | 36 | 2015 | synthetic |
| India | Dassault Rafale | Rafale EH/DH | 36 | 2020 | synthetic |
| Greece | Dassault Rafale | Rafale DM | 24 | 2021 | synthetic |
| Croatia | Dassault Rafale | Rafale F3-R | 12 | 2024 | synthetic |
| Indonesia | Dassault Rafale | Rafale F4 | 6 | 2026 | synthetic |
