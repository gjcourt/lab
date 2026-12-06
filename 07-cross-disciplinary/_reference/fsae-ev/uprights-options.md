# Uprights, hubs and wheels (13")

Research from 2026-12-05 for [design-spec.md](design-spec.md) §5 (D3: 13" wheels). Prices come from
retailer pages and a 2020 brochure; most are stale. Get current quotes before committing.

George prefers off-the-shelf parts. The question was whether there is a strong, cited argument for
custom uprights instead.

## Finding: no complete off-the-shelf 13" upright was found

The search found **hubs, bearings, tripods and wheels** off the shelf, but no bolt-on front or rear
upright for a 13" formula car with a published price, weight and brake mounting.

| Part                     | Off-the-shelf option                                                             | Price seen                                        | Status                                        |
| ------------------------ | -------------------------------------------------------------------------------- | ------------------------------------------------- | --------------------------------------------- |
| Hubs + bearings          | RCV Performance FSAE hub kit (D5116-HA: hub, studs, nut; bundle adds 2 bearings) | $685 per hub (2020 list)                          | Bolt pattern, rear drive spline not confirmed |
| Axles, tripods, CV boots | RCV FSAE axle sets (billet tripods, boots, length guide)                         | Not captured                                      | Fits the drivetrain write-up                  |
| Upright (basis)          | Pegasus Auto Racing Formula Ford upright, sold as "a basis for … FSAE cars"      | Unknown (page 404)                                | Needs a quote; likely needs modification      |
| Upright (donor)          | Sport-quad (ATV) knuckles and bearings, as one first-year FSAE team used         | Not captured                                      | Forum report only                             |
| Wheels (FSAE)            | Braid Sturace FSAE 13", centre-lock                                              | ~$587 (per wheel unclear)                         | Order by email                                |
| Wheels (budget)          | Keizer 13" (midget/sprint); Aero 13×7 steel 4-lug                                | $269 Keizer; ~$100–190 Aero (one SKU backordered) | Rim width/offset for 20.5×7 not verified      |

## Custom vs off-the-shelf: what the sources say

There is **no quantified comparison** (weight, cost, geometry penalty) in what was found; the
evidence is forum posts and one team report.

- **For off-the-shelf or donor parts:** a first-year team ran Suzuki sport-quad carriers and
  bearings and said they "could have been lighter, but they worked great for our first car". Another
  poster called OEM parts "a great idea" for a team short on money, time and knowledge
  ([fsae.com](https://fsae.com/forums/archive/index.php/t-12169.html)).
- **For custom:** the upright fixes the steering axis (kingpin inclination, caster, scrub) and the
  ball-joint positions, so an off-the-shelf part "will basically drive your suspension (and to an
  extent chassis) design"
  ([Grassroots Motorsports](https://grassrootsmotorsports.com/forum/grm/suspension-setup-debacle/67314/page1)).
  A KU team report notes the "lack of custom made uprights in the market" for this reason
  ([KU ScholarWorks](https://kuscholarworks.ku.edu/entities/publication/f79f0917-3d70-43fd-9523-37b122064013)).
  A donor part also has to be sourced, modelled in CAD and strength-checked for the new loads.

**Read:** the argument for custom is real but is about geometry freedom and weight, which matter for
lap time more than for a first car. It is not a safety argument. Neither side is strong enough to
override the off-the-shelf preference.

## Recommendation

**Off-the-shelf hubs and bearings, with the upright outsourced or adapted, not machined at home.**

1. **Hubs, bearings, tripods:** RCV FSAE kits front and rear (~$2,700 for four hubs at 2020 prices,
   plus axles). These are the parts that wear and need replacing, so buying them is what keeps the
   car easy to maintain.
2. **Uprights, in order of preference:**
   - **a. Pegasus Formula Ford uprights**, if a quote shows they accept the RCV hubs and a 13"
     wheel's brake package. Design the wishbone pickups around them.
   - **b. Outsourced fabricated uprights:** a simple design (laser-cut steel plates or a CNC
     aluminium part) made by a job shop such as SendCutSend or a local machine shop, sized for the
     RCV bearings. No home machining or skilled welding; it costs a design step.
   - **c. Sport-quad knuckles** as the cheap fallback, accepting the geometry they force.
3. **Wheels:** Keizer 13" (~$270 each) if a width and offset suit the 20.5×7 tire; Braid FSAE if the
   budget allows.

**Budget:** ~$4,000–6,500 for hubs, bearings, uprights and four wheels (uprights not yet priced).

## Next steps

- Quotes: RCV (hub kits, rear driven hub, current price), Pegasus (FF upright price, bearing and
  caliper interface), Braid (13" FSAE wheel price, per wheel).
- Confirm that a Keizer 13" width and offset fits a 20.5×7-13 tire and clears the chosen caliper.
- Decide 2a vs 2b once the Pegasus quote is in.

## Sources

- [RCV Performance FSAE brochure (2020)](https://cdn.shopify.com/s/files/1/0368/1989/files/FSAE_Brochure.pdf)
- [RCV FSAE wheel hub kit](https://reach.dog/shop/fsaepartscom/products/rcv-fsae-wheel-hub-kit)
- [RCV axle length guide](https://cdn.shopify.com/s/files/1/0368/1989/files/RCV_Determine_Axle_Length_Guide.pdf)
- [Pegasus Auto Racing: Formula Ford upright](https://pegasusautoracing.com/productdetails.asp?RecID=3144)
- [Braid Sturace FSAE wheels (MA Motorsports)](https://ma-motorsports.com/products/braid-sturace-fsae-wheels)
- [Braid Sturace FSAE wheels (PMB Performance)](https://pmbperformance.com/products/braid-sturace-fsae-wheels)
- [Hyperracing: Keizer 13"](https://www.hyperracing.com/Build-Your-Own-13-Keizer-Front-or-Rear-Wheel)
- [Speedway Motors: Aero 13×7](https://www.speedwaymotors.com/Aero-33-174530-33-Series-13x7-Wheel-Lite-4x4-5-BP-3-Inch-BS,88999.html)
- [fsae.com: Keizer wheels thread](https://www.fsae.com/forums/archive/index.php/t-8160.html)
- [fsae.com: off-the-shelf uprights thread](https://fsae.com/forums/archive/index.php/t-12169.html)
- [Grassroots Motorsports: suspension setup thread](https://grassrootsmotorsports.com/forum/grm/suspension-setup-debacle/67314/page1)
- [KU ScholarWorks: FSAE upright design report](https://kuscholarworks.ku.edu/entities/publication/f79f0917-3d70-43fd-9523-37b122064013)
