# Speaker text: slides 10, 13, 14, 16, 17, 18 and 37

Detailed on purpose. Cut or shorten freely. The numbers match what is on each slide in "T4 UAV Turnaround Station Team 4 - Copy.pptx".

---

## Slide 10: Technical requirements

The system requirements said *what* the station must do. The technical requirements turn them into numbers we can measure. They are about the station itself: the landing aid, the doors, the platform, the heating and the power. Each row shows the requirement, the system requirement it comes from, and what our Simulink model actually showed.

Let me go through them in groups.

**Landing (TR-01 to TR-03).** We require the UAV to touch down within half a metre of the target point. In the model it landed between 1 and 26 centimetres from the centre, so there is a lot of margin on a 5 by 5 metre deck. TR-02 is a safety rule. Below 4 metres the aircraft may only keep descending if it has a position fix better than 10 centimetres, from the IR beacon or RTK. Otherwise it must abort safely, and in the blizzard runs that is exactly what happened: the aircraft diverted instead of forcing a landing. TR-03 covers wind. We must recover the UAV in a mean wind of 12 m/s with 3 m/s gusts, and hold or divert above 15 m/s. We met this at 12 m/s, and at 18 m/s one of the two blizzard cases diverted, which is the behaviour we want above the limit.

**Time (TR-04 and TR-05).** From the call to the UAV being in the warm bay must take 5 minutes or less, even with snow and ice on the moving parts. The model gives 4.3 minutes in snow. The whole turnaround must be within 60 minutes, with a goal of 30. The Monte Carlo gives 37 minutes at the 95th percentile, so every run meets the requirement, and 58 % of runs meet the 30-minute goal.

**Cold (TR-06).** When the doors open, the bay must be back above +5 °C within 10 minutes, with outside air down to −45 °C. The lowest bay air temperature was +3 °C at −20 °C outside and −4 °C at −40 °C. In both cases the bay recovered in less than 7 minutes.

**Securing and power (TR-07 and TR-08).** The landed UAV must be clamped against the wind within 30 seconds of touchdown. The clamp does it in 10 seconds. The station must draw no more than 45 kW peak from the grid. The model peaked at 42.1 kW in snow and 43.5 kW at −40 °C.

**Communications and the aircraft (TR-09 and TR-10).** TR-09, the control link up at least 99 % of the time with a backup in under 60 seconds, is the one requirement we have **not modelled yet**, and we say that openly. TR-10 makes sure the station fits the aircraft we chose: up to 35 kg and a 3.4 m span, the Mitsubishi SE-VTOL. The model ran with a 35 kg UAV in every case.

So nine of the ten technical requirements are met in the model, and one is still open. These are model results, not physical tests, and that is the next step.

---

## Slide 13: Interface management

This slide is about how the parts of the station talk to each other and to the outside world. On the left is our design structure matrix. Our own subsystems are along the diagonal: station control, SS1 heated shelter, SS2 securing mechanism, SS3 fuel, SS4 electrical power, SS5 system check and SS6 communications and records. After them come the external parties: the UAV, the control centre, the station operator, satellites and GNSS, suppliers of grid power, fuel and medicine, and the Arctic environment itself.

Read the matrix row to column. Each filled cell is an interface, and the letter says what flows through it: **I** for information, **S** for spatial or physical contact, **M** for material, like fuel or a parcel, and **E** for energy. In total the register has **51 interfaces: 27 internal and 24 external**. Each one has an ID, two ends and a statement of what it carries, so nothing is defined only in someone's head.

Most of these interfaces are simple. On the right are the **four we watch closely**, because if one of them fails the whole turnaround fails.

1. **UAV to the landing deck and clamp.** This is where the aircraft meets the station. The IR beacon and RTK guide it onto a 5 by 5 metre deck. Then the clamp holds it and also connects power and a wired MAVLink data link. The simulation gives a touchdown error of 1 to 26 centimetres.
2. **Station control to the doors and platform.** Every command waits for feedback from the door or the platform before the next step starts. This is our airlock interlock: the inner and outer doors are never open at the same time. The simulation showed zero interlock faults.
3. **Power to every subsystem.** Heaters, door actuators, the platform drive, the fuel pump and the UPS all share one grid connection. The peak is 42.1 kW against a 45 kW limit, so this interface sets real limits on what can run at the same time.
4. **Communications to the control centre.** Orders and launch authorisation come in, and status, turnaround records and flight logs go out. There is a satellite backup, and the target is to switch to it in 60 seconds or less.

The two riskiest interfaces, the UAV to the deck and control to the doors, are exactly the ones we tested in the simulation.

---

## Slide 14: Haul mechanism video (SS2.2 platform and haul)

This video shows how the landing platform moves between the bay, the airlock and the outside apron. This is subsystem SS2.2, part of the securing mechanism.

The platform sits on **four wheels on rails with 30 metres of travel**. It is pulled by a **closed steel rope loop**, not by a motor on the platform itself. That matters in the Arctic, because nothing that can freeze or fail is out in the snow on the moving part.

The drive sits in a **heated pit** inside the station. It has three parts: a **gearmotor with a 120 to 1 ratio**, a **capstan drum 0.25 metres in diameter** that the rope wraps around, and a **spring-applied brake**. The brake is closed whenever there is no power, so if power fails the platform stays where it is and cannot roll away.

At the outer end of the rails the rope goes around an **anchored return pulley** and turns 180 degrees back towards the drive. When the drum turns one way the platform goes out, and when it turns the other way the platform comes back in.

In the simulation the platform moves at 0.3 m/s and stops within plus or minus 2 millimetres. Each move between positions takes about 37 seconds. This is the same mechanism you will see in the exchange scenarios on the next slides, as "platform commands" and "platform feedback".

---

## Slide 16: ES-1 Recovery (1/2)

This is a Capella exchange scenario. It shows step by step, in time order from top to bottom, what each part of the station does when a UAV arrives. The boxes along the top are the actors and components: the control centre, the main link terminal, the Mission Manager, which is our station controller, the door actuators, the drive gearmotor, the IR beacon, the RTK base, the load cells, the clamp and the UAV. The arrows are the messages between them, and each one uses an interface ID from our register.

It starts when the **control centre sends a turnaround order** to the station. The link terminal passes it to the Mission Manager, which leaves its idle state.

Then the doors and platform get ready, one step at a time:

- **Inner door opens**, 13.3 seconds. The command is only allowed if the outer door is closed. That is the interlock.
- **The platform moves from the bay into the airlock**, 37.1 seconds.
- **Inner door closes**, 12.5 seconds.
- **Outer door opens**, 13.3 seconds, again only if the inner door is closed.
- **The platform extends outside**, 37.1 seconds, and the Mission Manager switches on the IR beacon.

After every command the Mission Manager waits for the feedback message before it starts the next step. Then it reports its status to the control centre.

Then comes **landing**, shown as a loop that runs until touchdown or a divert. The UAV receives RTK corrections and the IR beacon signal. There are three possible outcomes:

- If the approach is stable at decision height, the UAV **touches down on the deck**. The load cells report the mass and centre of gravity to the Mission Manager. Touchdown takes about 21 seconds and the loop ends.
- If it is not stable and there have been fewer than 3 go-arounds, the UAV **goes around** and tries again.
- After **3 go-arounds or in a blizzard it diverts**, and the control centre issues a new order.

From the call to the UAV in the bay, the whole recovery takes about 4.3 minutes.

---

## Slide 17: ES-1 Recovery (2/2)

This is the second half of the recovery. It begins once the UAV is on the deck.

- **Securing the UAV**, 10 seconds. The Mission Manager commands the clamp. The clamp latches the aircraft and, in the same action, connects power and the wired MAVLink data link to the UAV. The clamp then confirms back. From now on the aircraft is held against the wind and we can talk to it by cable rather than by radio.
- **Platform retracting** into the airlock, 37.1 seconds.
- **Outer door closing**, 12.5 seconds.
- **Inner door opening**, 13.3 seconds. This is only allowed once the outer door is confirmed closed, so the interlock appears again. Cold outside air never has a direct path into the bay.
- **Platform moves from the airlock into the bay**, 37.1 seconds.
- **Inner door closing**, 12.5 seconds.

Then the Mission Manager reaches **Done** and sends a phase status through the link terminal to the control centre: the UAV is inside, secured and ready for servicing.

The pattern is the same as in part 1: command, wait for feedback, then the next step. That is why the simulation shows zero interlock faults. Together, slides 16 and 17 are exactly the sequence our Simulink Mission Manager runs.

---

## Slide 18: ES-1 Check, Load, Release

This scenario continues from the UAV in the bay to the UAV leaving again. Here the station operator is the main actor, working through the operator HMI.

**Optional de-icing.** If the UAV arrived iced, which we assume happens in about 30 % of flights, the operator starts the de-icing blower. Depending on how bad the ice is, this takes 3, 6 or 10 minutes.

**Data and inspection.** Through the clamp's wired connector the Mission Manager reads the UAV over MAVLink. The flight log goes to the turnaround record store. With the inspection this takes 4, 6 or 10 minutes.

**Battery swap.** The operator takes a charged lift battery from the charger, installs it in the UAV and puts the removed battery on charge. This takes 2, 3.5 or 5 minutes.

**Optional parcel.** If this is a medical mission, the medicine parcel is loaded into the UAV.

**Refuelling.** The operator first connects the bonding reel for static bonding. Fuel then flows from the dispenser cabinet. The Mission Manager runs the exhaust fans on the roof units at the same time, because of fuel vapour. Fuelling is only allowed once the aircraft is bonded and the emergency stop is released. This takes 1, 2 or 3 minutes.

**Readiness check.** The load cells report the mass and centre of gravity. The operator then makes the **GO / NO-GO** decision on the HMI.

Then there are two branches:

- **GO.** The Mission Manager reports to the control centre, and the **control centre sends the release order**. The station never launches on its own authority. The inner door, platform and outer door then run the release sequence, about 1.9 minutes, and the clamp opens. The UAV takes off and the take-off report goes to the control centre.
- **NO-GO**, about 5 % of cases. The UAV is held, and the status goes to the control centre. This is SR-03: we never release a UAV that is not ready.

Either way, the turnaround record goes from SS6 to the control centre. The three times on each step (shortest, most likely, longest) are the inputs to our Monte Carlo, which gives 37 minutes at the 95th percentile.

---

## Slide 37: Closing: future of the project

To close, here is where the project goes next. Our design is one station. The goal is an **end-to-end Arctic service along the Northern Sea Route**.

Look at the sketch from the coast down to the shipping lane. Along the coast there are ordinary stations and **hub stations with their own control centre**. The stations are linked to each other by a station-to-station data link and to the outside world by satellite, for communication and positioning. Because each hub has its own control centre, the network keeps working even if the link to the mainland is lost.

The UAVs fly out to the ships in the NSR lane. They carry **medicine on demand**, which is where we started, and also **spare parts, mail and samples**. Today that is the 35 kg aircraft. The next step is the **90 kg class SE-VTOL-5**. It can carry much more, but it needs a bigger deck, bay and doors, so the station design would scale up.

Every flight also does a second job. The UAV measures the **weather and the ice** along the route. That data goes to an Arctic weather and ice service that ships and ports already depend on, so the network creates value even on flights without a parcel.

Finally, the **icebreaker as a future UAV pad**. From land there is a gap of about 650 km in the Laptev Sea that we cannot reach. A landing pad on an icebreaker, or an agreement to use Kotelny Island, closes that gap and makes the route fully covered.

So we started from one question, how to turn a UAV around in the Arctic within an hour, and it grows into a network that delivers to ships and also watches the weather and ice along the whole route. Thank you, and we are happy to take your questions.
