# 1 · Stakeholders and needs

**Input:** the project brief, which asks for UAV ground stations along the NSR that turn around drones carrying medicine and collecting weather data.
**Output:** the stakeholders, the value they exchange (the SVN), 12 stakeholder needs and the station sites. These feed [2 · ConOps](../02_conops/) and [3 · Requirements](../03_requirements/).

## Who is involved

![Stakeholders](stakeholders.png)

- **Customer:** the UAV operator, which is the control centre. It receives every request, sends the turnaround order, authorises launches and pays the station.
- **End beneficiaries:** ship crews, who get the medicine; the Maritime Rescue Centre (Dikson, with sub-centres in Tiksi and Pevek); and the Arctic weather and ice services, which use our data.
- **Suppliers:** fuel and energy, hospitals and pharmacies, maintenance and logistics, and the aircraft maker (Mitsubishi).
- **Host sites:** the port operator, harbour master, airport, town administration, local community and the local rescue centre.
- **Authorities:** Rosaviatsiya, the radio authority, Atomflot / Glavsevmorput and fire safety.
- **UAV and communications:** the SE-VTOL, communication satellites, and GNSS and weather services.

## Stakeholder value network (SVN)

The SVN is modelled in Capella as an Operational Architecture diagram, with 23 value flows (V1 to V21) of information, goods and services, money and political value.

![OAB SVN](capella/OAB_SVN.png)

| Capella diagram | What it shows |
|---|---|
| [OEBD Stakeholders](capella/OEBD_Stakeholders.png) | Stakeholder groups and the entities in them |
| [OAB SVN](capella/OAB_SVN.png) | Stakeholder value network: activities and value flows |
| [OCB Operational Capabilities](capella/OCB_Operational_Capabilities.png) | OC-1 Deliver medicine, OC-2 Collect weather data, OC-3 Turn the UAV around, OC-4 Operate legally, OC-5 Keep supplied |

![Stakeholder network](stakeholders_net.png)

## Stakeholder needs

| ID | Stakeholder | Need | Leads to |
|---|---|---|---|
| N-01 | Ships | Get medicine quickly after a medical request | SR-01, SR-08 |
| N-02 | Arctic weather and ice services | Get weather and ice data on request along the route | SR-01, SR-08 |
| N-03 | Control centre | Have the UAV ready for the next flight within a predictable time | SR-01 |
| N-04 | Control centre | Only release a UAV that is safe to fly | SR-03 |
| N-05 | Control centre | Know the state of every turnaround and get the flight logs | SR-05 |
| N-06 | Control centre | Always reach every station, even when a link fails | SR-09 |
| N-07 | UAV | Receive fuel and a charged lift battery for the next flight plan | SR-02 |
| N-08 | Station operator | Work inside, not in −45 °C wind, polar night and snow | SR-04 |
| N-09 | Maintenance and logistics | Resupply on a planned, predictable schedule | SR-06 |
| N-10 | Host sites | No interference with port and airport, limited grid load | SR-07 |
| N-11 | Authorities | Fuel, batteries, radio and flights handled within the rules | SR-03, SR-07 |
| N-12 | Control centre | Stations available for the whole navigation season | SR-08 |

## Where the stations go (siting)

![Station map](siting/map_real.png)

| 348 km | ≤ 512 km | 97 % | 654 km |
|---|---|---|---|
| reach out and back from a station at 10 m/s wind | between neighbouring stations | of ship-hours in reach (79 % of the deep-water lane) | Laptev Sea gap left |

| Type | Stations | Why this type |
|---|---|---|
| Hub | Sabetta, Tiksi, Pevek | One per sector at a major port; holds the reserve aircraft, the main stock and two bays |
| Supply | Dudinka, Khatanga, Chokurdakh, Chersky | Has a hospital and pharmacy, so it starts a medicine relay |
| Lane | Amderma, Dikson, Cape Sterlegova, Cape Chelyuskin, Cape Schmidt | Closest to the shipping lane; stocks common medicines (about 1 h delivery instead of 10 to 16 h by relay) |
| Relay | Syndassko, Ust-Olenyok, Kazachye, Andryushkino | Fills the gaps so no hop is longer than 512 km; refuels aircraft mid-chain |

The basing choice is 7 bases plus 1 spare UAV (Sabetta, Dikson, Dudinka, Tiksi, Kazachye, Chersky and Pevek), which puts 96 % of flights within the 5 h / 7 h target. Only Dikson and Sabetta need a 1,500 l tank. The other 14 stations fit in two 200 l drums.

The `siting/` scripts (`route.py`, `lanes.py`, `st.py`, `team2.py`, `plot.py`) build the route, lanes, stations and map figures. Sources: Rosatom, 92 NSR transit voyages in 2024; port statistics for Tiksi, Pevek and Khatanga.
