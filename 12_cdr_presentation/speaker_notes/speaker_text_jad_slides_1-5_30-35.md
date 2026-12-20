# Speaker text for Jad: slides 1–5 and 30–35

Written to be read aloud. Numbers match "T4 UAV Turnaround Station Team 4 (1).pptx". Cut freely if time is short.

---

## Slide 1: Title

Good afternoon. We are Team 4, and our project is a UAV turnaround station for the Northern Sea Route.

## Slide 2: Team

I am Jad Fayad, the team leader. Macmillan Gudo is our configuration manager, so he kept the models, documents and versions consistent. Yasir Khan is our electrical engineer and also led verification and validation. And Varvara Vylusk is our mechanical lead, responsible for the shelter, the doors and the platform mechanism.

Let me start with why this project matters.

## Slide 3: Teaser video (the introduction, spoken while the video runs)

*(Start the video, then speak over it. The video is about 45 seconds; the text is about 50, so finish the last line on the final frame.)*

The Northern Sea Route is Russia's Arctic shipping lane, the shortest sea route between Europe and Asia, and traffic on it keeps growing. But a ship on this route can be days away from the nearest hospital or port. When a sailor is injured, or a pump or sensor fails in the ice, help is needed within hours. A rescue helicopter is very expensive and often cannot fly in Arctic weather or the polar night.

A drone can bring medicine or a spare part much faster and much cheaper. The hard part is on the ground. After every flight the drone has to be landed, refuelled, checked and sent out again, at down to minus 45 degrees, while the best commercial drone docks stop at about minus 35.

That is what our station does. What you are watching is one full turnaround: the drone lands on the platform, is pulled through the airlock into the warm bay, is refuelled and loaded by the operator, and flies out to drop the parcel on the ship.

## Slide 4: Who's involved (stakeholder value network)

Our customer is the UAV operator, the control centre. Our end beneficiaries are the ship crews who get the medicine, and the Arctic services that use our weather and ice data.

The operator flies the drone; our station operator turns it around on site. Pharmacies, logistics, fuel and power suppliers, and the aircraft company, Mitsubishi, supply us. Ports and towns host us. Authorities keep us safe and legal. Satellites keep everything connected and positioned.

All requests are received through the control centre, and the parcels and services we provide to the end beneficiaries are delivered through the UAV.

Two things come out of this network. First, the value loop: the ships never touch our station, but they are the reason it exists and the reason anyone pays for it, so we measure success at the ship, not only at the station. Second, the authorities are not part of any value loop. They are one-way gates: they add little value, but each of them can stop the project, so we keep them satisfied.

## Slide 5: Siting

Now, where do the stations go?

A battery-only VTOL cannot fly from the shore out to the shipping lane and come back, so we use a hybrid aircraft. At our design wind of 10 metres per second, it can reach 348 kilometres out and back, or 512 kilometres one way into a headwind. That sets the spacing between stations: roughly 300 to 500 kilometres.

On the map you can see the network. The blue line is the deep-water shipping lane. The diamonds are hubs, like Sabetta, Tiksi and Pevek, with crew, a spare aircraft and supplies. The green dots are lane stations, the ones that actually serve the ships, and the circles show their 348-kilometre reach. The white dots are relay points for refuelling only.

Every hop between stations is 512 kilometres or less. The longest one, Cape Chelyuskin to Syndassko, is right at the limit, so it is only flown with a headwind of 9.5 metres per second or less. Above 15 metres per second, relay flights simply wait.

With this layout we cover 97 % of ship-hours on the route, and 79 % of the deep-water lane. The red line is the one gap we cannot close from land: about 650 kilometres in the Laptev Sea, near Kotelny Island. That gap needs either a UAV pad on an icebreaker or an agreement to use Kotelny. Smaller ships that take the shore route through the Dmitry Laptev Strait are still 96 % covered.

So that is where the stations go. Now my colleagues will take you through the requirements and the design.

---

## Slide 30: The model in Simulink

This is the real Simulink model. On the left is the top level: the five blocks from the previous slide. Their outputs go through a one-step delay and feed back into the Mission Manager, so the controller always sees what the station actually did.

On the right is the Mission Manager chart, the brain of the station. Each state sends one command, and the next state does not start until feedback confirms it. For example, the inner door must be fully open, then the platform must stop at the airlock, then the inner door must be fully closed before the outer one is allowed to open. That ordering is our airlock interlock, and it is built into the logic, not left to the operator.

In total, fourteen phases take the station from the call to the UAV being back in the bay.

## Slide 31: Risk R1, the UAV and landing block

Our biggest risk, R1, is landing. So let me open the block that models the aircraft.

It has four parts. First, weather: it creates the wind using the Aerospace Blockset wind shear and Dryden turbulence, plus our own model of the wake behind the shelter. It also adds snow or frost on the optics.

Second, the flight controller. It uses the laser beacon when the signal is strong enough, and RTK GNSS as a fallback. Below a decision height of 4 metres it will not descend without a precise fix.

Third, forces and moments. This computes the wing, the four lift rotors and the pusher propeller. The thrust is limited by a cold battery. It also includes the landing gear and the deck clamp.

And fourth, a six-degree-of-freedom block that integrates the motion of the 35-kilogram aircraft.

## Slide 32: Risk R1, wind near the shelter

The problem here is that wind near the shelter can push the UAV off the deck. So these are the forces that act on the aircraft as it lands.

First, wind shear. The mean wind grows with height, so it changes all the way down the descent. In our snow case it is 12 metres per second.

Second, Dryden gusts. This is filtered random noise, and the gusts get shorter and sharper close to the deck.

Third, and this one is specific to us, the wake of our own shelter. The shelter is 6.25 metres tall. Behind it the air slows down, reverses and pushes downward. In snow that downdraft reaches 2.5 metres per second.

Fourth, all of that acts on the aircraft body. The wing, the four lift rotors and the pusher fight the wind, and at touchdown the landing gear and the deck clamp take over.

To give you a feel for it: in the snow run, the lift from the wing alone swings from minus 84 to plus 198 newtons, on an aircraft that weighs 343 newtons. So the rotors are at their limit about 15 % of the time.

Two honest notes. We do not model icing on the aircraft itself; we assume an Arctic-rated UAV. And while shear and Dryden are in the full mission model, the ten weather cases were run in a faster stand-alone version with a steady wind, random gusts and the same shelter wake.

## Slide 33: Risk R1, seeing the deck in snow

The second part of the landing risk is visibility. A camera alone loses the deck in snow.

In snow, light fades exponentially with distance. In our snow case visibility is 600 metres, but in the blowing layer below 2.5 metres it drops to only 60 metres, and the rotors throw up even more snow right at the end.

So instead, the aircraft carries an infrared detector that homes in on our laser beacon. It is strong: a signal-to-noise ratio of 1000 at 10 metres in clear air, and heated windows keep frost and snow off the lenses. The second source is RTK GNSS, from a base station on the station roof.

A filter combines them and always uses the best source available, in this order: the beacon first, then RTK fixed, then RTK float, then plain GNSS. You can see the accuracy of each in the table.

And there is one hard rule. Below 4 metres, the UAV only keeps descending with the beacon or RTK fixed. Otherwise it holds for 4 seconds, goes around, and after three go-arounds it diverts.

On the right you can see what it actually used in the last 10 metres. In snow, the beacon 85 % of the time, and RTK filled the gaps. Even in the blizzard it always had a good fix. It diverted there because the rotors hit their limit, not because it couldn't see.

## Slide 34: Landing video

Here is what that looks like in the simulation.

*(Play the video, about 80 seconds.)*

The UAV comes in and descends. The thin red line is the laser beacon it locks on to. It touches down on the platform and is clamped. Then the platform pulls back in: the outer door closes behind it, the inner door opens, and the UAV moves into the warm bay. You can see that the two doors are never open at the same time. That is the interlock working.

## Slide 35: Risk R1 results

So, the results for risk one. The main message is in the title: the landing error grows with wind, not with poor visibility.

In the eight cases that landed, the average distance from the deck centre in the last 4 metres was between 2 and 21 centimetres. It follows the wind: about 2 centimetres at 5 metres per second, 5 at 10, and about 20 centimetres at 18 metres per second with wind coming over the shelter.

Visibility makes no real difference. Clear night and clear day give the same result. Fog is actually the best case, because the beacon and RTK don't need the camera. To be fair, the fog case was also run with the lightest wind, so that we could see the effect of visibility on its own.

The worst moment in any case was 61 centimetres off centre. That is well inside the 5 by 5 metre deck, so no landing ended up off the deck.

There were two diverts, both in the blizzard at 18 metres per second with wind from 45 degrees. The rotors were saturated 46 % of the hover, the UAV went around three times and then diverted safely. That tells us the blizzard is outside our operating limit, and the system handles it the right way.

We show the whole final descent, not just the touchdown point, because a single touchdown depends on where the gust happens to be at that moment. Each case is one run with one gust seed, so repeating with several seeds is our next verification step.
