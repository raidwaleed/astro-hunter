export const meta = {
  name: 'wow-hunt',
  description: 'One group of 25 agents: 18 hunters on rare-object topics, 6 skeptics, 1 judge',
  phases: [
    { title: 'Hunt', detail: '18 hunters, one rare-object topic each' },
    { title: 'Refute', detail: '6 skeptics re-derive and try to kill every lead' },
    { title: 'Judge', detail: 'rank what is left and say what was missed' },
  ],
}

const G = {
  A: [
    ['dr4hosts', 'Stars in gaiadr4.gaia_exoplanet_candidates (astrometry or velocity origin) that also have TESS data: look for transits of an additional inner companion, or of the Gaia companion itself at the predicted conjunction. Known transiting systems are controls, not finds.'],
    ['ownpair', 'Our two unconfirmed candidates, TIC 276217653 and TIC 410308061 (files in swarm_tess_planets/wave6_hunt_2026_12/candidates/). Use everything new in DR4 (epoch velocities, astrometry, photometry, NSS tables, resolved pair data, ipd flags) and all TESS sectors to try to kill or strengthen each: hidden binaries, which star dims, extra transiting companions, timing variations. Say plainly if one dies.'],
    ['mono', 'Single deep, long (over 5 h) transit-like events in the 55,739 cached TESS light curves: cold giant planets or brown dwarfs that cross once. The old search needed at least two transits, so this is untouched. Reject events shared by neighbours, momentum dumps, scattered light and sector edges.'],
    ['disint', 'Transits whose depth changes strongly from one orbit to the next, or with an asymmetric egress tail (disintegrating rocky planets, dusty bodies), periods 0.2 to 3 d, in the cached TESS light curves.'],
    ['exocomet', 'Isolated asymmetric dips with a sharp ingress and a slow egress (comet-like), 0.05 to 1 percent deep, in the cached light curves and in SPOC two-minute data of bright A and F stars.'],
    ['multistar', 'Cached M/K dwarfs with eclipses at two unrelated periods, or extra eclipses out of step with the main period: triply eclipsing triples and doubly eclipsing quadruples made of low-mass stars. Compare with published quadruple and triple lists.'],
    ['bdtransit', 'Stars whose DR4 velocity orbit (rvs_two_body_orbit, nss_two_body_orbit SB1) implies a companion of 13 to 90 Jupiter masses at periods under 30 d and which show a matching transit in TESS: transiting brown dwarfs and the smallest stars.'],
    ['scallop', 'Young M dwarfs with sharp, stable, many-featured periodic light curves (complex rotators, or scallop shells) in the cached light curves, P under 2 d. Look for one with an abrupt state change between sectors, or an old one that should not do this.'],
    ['superflare', 'The most extreme flares in the cached light curves: largest relative energy, longest decay, or periodic pulsations in the decay. Check the flare is on the star (small versus large aperture) and compare with the published record holders.'],
    ['ultrashort', 'Coherent periods below 4 h in the cached light curves (planets, white dwarf plus M dwarf pairs, brown dwarf binaries): eclipses, reflection or ellipsoidal signals. Fold at twice the period. Use DR4 parallax and colour, GALEX excess and velocity scatter to say what it is.'],
    ['wdtess', 'White dwarfs (select from DR4) with TESS or DR4 epoch photometry showing deep short periodic dips or irregular dust dips: planets, planet cores or debris crossing a white dwarf. TESS dilution is severe, so confirm in Gaia, ZTF or another survey.'],
    ['circumbinary', 'Low-mass eclipsing binaries in the cached light curves (and in vari_eclipsing_binary) with additional shallow transits that arrive at quasi-periodic, shifted times: circumbinary planets.'],
    ['precess', 'Eclipses in the cached light curves that appear, vanish or change depth between early (sectors 1-39) and late (sectors 56 onward) TESS data: binaries tilted by an unseen third body. Dilution changes between apertures are the usual impostor.'],
    ['dipper', 'Old, non-young stars in the cached light curves or DR4 epoch photometry that show irregular dips over 5 percent lasting hours to days (Boyajian-star-like). Check for infrared excess and nearby contaminants.'],
    ['selflens', 'Periodic brightenings (inverted boxes) in the cached light curves: self-lensing by a white dwarf, neutron star or black hole. The last hunt found 15 flipped signals that pass every filter (false_alarms_passing.csv in wave6_hunt_2026_12): start with those, then search properly, and combine with DR4 velocity scatter.'],
    ['young', 'Match TESS transit survivors (survivors.csv in wave6_hunt_2026_12), TOIs and DR4 planet candidates to young moving groups and clusters with DR4 motions and velocities: a planet whose host turns out to be very young, or to sit in a stellar stream or the halo, and nobody has said so.'],
    ['nearest', 'Every star within 15 pc with TESS 20 s or 2 min SPOC data: shallow transits (under 1,000 ppm) near the limit, stacking all sectors to date, guided by DR4 orbits or accelerations. Known systems are controls.'],
    ['statechange', 'Cached stars whose rotation or spot pattern changes drastically between TESS years (amplitude by over 10 times, period jump, sudden switch-off), and stars showing a planet-like period in their flares or spots (star-planet interaction).'],
  ],
  B: [
    ['bhrv', 'Dormant black holes from gaiadr4.rvs_two_body_orbit and nss_two_body_orbit SB1: mass function above 3 solar masses, single-lined, with a luminous star that cannot hide such a companion. Exclude everything in bh_two_body_orbit and vari_compact_companion, and test the wrong-period and double-lined explanations with the epoch velocities.'],
    ['nsastro', 'Neutron stars or massive white dwarfs from astrometric orbits (nss_two_body_orbit, nss_masses): dark companions of 1.3 to 3 solar masses with clean fits, not in the official lists or in recent papers. Check for a hidden close pair of normal stars.'],
    ['accel', 'Stars with strong astrometric acceleration (nss_acceleration_astro and _supp) that also change velocity between APOGEE, LAMOST, GALAH, RAVE and Gaia, so that the unseen companion must be massive: long-period black holes.'],
    ['multiorb', 'gaiadr4.nss_multiple_orbits: the strangest systems. Two orbits in resonance, mutually retrograde or perpendicular, a dark inner object, planets around both, or a system that should not be stable.'],
    ['wdcompanion', 'White dwarfs in DR4 with an astrometric orbit or acceleration caused by an unseen low-mass companion: giant planets and brown dwarfs that survived the death of their star.'],
    ['bdmass', 'Brown dwarfs and very low-mass stars with DR4 orbits (gbms, nss tables): a companion that is dark and too heavy, a pair whose masses contradict its brightness, or an unusually young or old benchmark.'],
    ['neighbours', 'Stars within 20 pc (nearest_stars_dynamics, NSS tables, gaia_source versus Hipparcos and DR3): an unreported companion, new neighbour, or astrometric anomaly close to home. Compare against the 10 pc and 20 pc samples.'],
    ['hyperv', 'The fastest stars in the Galaxy with DR4 parallaxes and velocities: unbound stars with a robust total speed. Trace them back to the Galactic centre, the LMC, the disc or a cluster. Compare with published hypervelocity lists. Bad astrometry is the usual impostor.'],
    ['d6', 'Runaway remnants of thermonuclear supernovae: hot or odd-coloured objects with transverse speeds over 600 km/s, strange XP spectra (no hydrogen or helium) and good parallaxes.'],
    ['ejected', 'Stars recently thrown out of globular clusters, young clusters or the Galactic centre: traceback with DR4 of fast or oddly metal-rich stars, or of a pair thrown out in opposite directions from the same point and time.'],
    ['widepair', 'Very wide companions sharing motion and distance, with an exotic member: a brown dwarf with a white dwarf, a black hole or neutron star with a tertiary, a planetary-mass object, or a companion to a known planet host. Start from DR4 pairs that DR3 could not see.'],
    ['flyby', 'Stars that will pass, or have passed, very close to the Sun (inside 0.3 pc) using DR4 parallaxes, motions and velocities with proper errors and a simple Galactic potential. Is there one that no DR3 paper or recent DR4 paper has?'],
    ['ellipsoid', 'gaiadr4.vari_compact_companion joined to DR4 velocities (all_source_rvs, epoch velocities) and to X-ray and radio catalogues through VizieR or HEASARC: which candidates really have a massive dark companion? Look for one with an X-ray source nobody linked.'],
    ['dwd', 'Double white dwarfs in DR4 (orbits, resolved pairs, over-luminous white dwarfs): a pair heavier than the Chandrasekhar limit, or a supernova progenitor that merges within the age of the Universe.'],
    ['chem', 'Chemical oddities in ap_chem and XP spectra crossed with APOGEE, GALAH and LAMOST: the most metal-poor stars, extreme r-process or lithium-rich stars, and any on a strange orbit. Most extremes are bad spectra, so inspect the RVS or XP spectrum.'],
    ['extremeorbit', 'Orbits that push physical limits: eccentricity above 0.95, the shortest period around a giant, an orbit that grazes the star, or a star that will be swallowed soon. Verify with the epoch velocities.'],
    ['clusterdark', 'Members of open clusters whose unseen companion (NSS orbit, mass function or acceleration) is heavier than the cluster turn-off, so it must be a remnant, plus white dwarfs too massive for their cluster.'],
    ['spider', 'Black widow and redback pulsar candidates: short-period DR4 or ZTF variables inside the error ellipses of unassociated Fermi sources, with the right colour, X-ray counterpart and light-curve shape. Compare with recent candidate lists.'],
  ],
  C: [
    ['wddust', 'White dwarfs with irregular or periodic dimming in DR4 epoch photometry, confirmed in ZTF, ATLAS, ASAS-SN or TESS: disrupted asteroids or planets. Compare with the known list.'],
    ['ultracompact', 'Binaries with periods under 60 minutes: DR4 vari_short_timescale and vari_eclipsing_binary on or near the white dwarf sequence, confirmed in ZTF or TESS. A strong gravitational-wave source is the prize.'],
    ['longeclipse', 'Stars with one long, deep dimming (months to years) or a period of years, in DR4 epoch photometry with ASAS-SN or ZTF: discs or ringed companions crossing a star. Predict the next event if two are seen.'],
    ['failedsn', 'Massive stars in M31, M33, the LMC, the SMC and nearby galaxies that faded away: DR4 epoch photometry, DR2 versus DR4, archival images, and NEOWISE. A star that quietly became a black hole is the prize.'],
    ['vanished', 'Sources present in older surveys (Gaia DR2 and DR3, Pan-STARRS, SDSS, USNO-B) and missing or far fainter in DR4 or recent images, and the reverse. Moving stars, asteroids and plate flaws are the usual impostors: look at the images.'],
    ['darklens', 'gaiadr4.vari_microlensing: long events with a parallax or astrometric signal (paczynski2, paczynski3) that imply a heavy, dark lens, such as an isolated black hole. Compute the lens mass and check whether the lens could be a normal star.'],
    ['futurelens', 'Predict microlensing in 2027-2036: nearby high-motion stars, white dwarfs, brown dwarfs and known compact objects (including Gaia black holes and pulsars) passing within an Einstein radius of a background DR4 source. Give date, separation, shift and error, and compare with published predictions.'],
    ['outburst', 'Young or obscured stars with a huge, lasting brightening (FU Ori or EX Lup type): DR4 epoch photometry and science_alerts with NEOWISE and ZTF, not reported as an outburst.'],
    ['collision', 'Mature Sun-like stars with a new infrared glow in NEOWISE, with or without a later optical dimming in DR4, ASAS-SN or ZTF: the aftermath of colliding planets.'],
    ['clquasar', 'Quasars that switched off or on: DR4 light curves and vari_agn with SDSS or DESI spectra, ZTF and NEOWISE. The biggest and fastest changes not yet reported.'],
    ['smbhb', 'Quasars with a convincing periodic light curve over at least 5 cycles (pairs of supermassive black holes), testing against red noise properly with simulated damped random walks, in DR4 plus ZTF plus older surveys.'],
    ['amcvn', 'Helium-transferring binaries (AM CVn) and cataclysmic variables below the period gap in DR4: outbursts in the epoch photometry with helium lines or no hydrogen in XP spectra.'],
    ['wdpulsar', 'White dwarf pulsars and propellers (AR Sco, AE Aqr like): objects between the main sequence and white dwarfs with large rapid scatter, X-ray and radio counterparts (VLASS, RACS, LoTSS) and a red companion.'],
    ['oldnova', 'Galactic eruptions between 2014 and 2020 seen in DR4 epoch photometry (or in science_alerts) that nobody reported as a nova, or an outburst of a symbiotic or unknown type.'],
    ['nuclear', 'Flares in the centres of galaxies in DR4 or NEOWISE, never reported to TNS or in papers, which look like a star torn apart by a black hole, including repeating ones.'],
    ['merger', 'Contact binaries whose period is shrinking at an accelerating rate (as V1309 Sco did before merging), with DR4, ASAS-SN, ZTF, OGLE and TESS timing. Estimate how solid any trend is.'],
    ['rcb', 'New R Coronae Borealis, DY Persei or dust-forming carbon stars: sudden deep fades in DR4 with infrared excess and carbon-rich XP spectra.'],
    ['longperiod', 'Objects with regular pulses at minutes to hours in the optical, X-ray or radio that match no known class: cross-match published long-period radio transients and unexplained X-ray sources with DR4 for a companion or counterpart nobody noted.'],
  ],
  D: [
    ['euclidlens', 'Strong gravitational lenses in Euclid DR1 imaging and catalogues (IRSA tables euclid_dr1_*, cutouts through IRSA): massive galaxies with arcs or rings. Look at the images yourself and compare with the published Euclid and Legacy Surveys lens lists.'],
    ['quad', 'Quadruply imaged or widely separated lensed quasars: DR4 grav_lens_combination and tight groups of qso_candidates with the same XP spectrum, plus Legacy Surveys images for the lensing galaxy.'],
    ['ringgal', 'Hoag-type rings, polar rings and collision rings in Legacy Surveys DR10 or Euclid DR1 images, chosen by catalogue colours and profile shapes and then by eye.'],
    ['reddot', 'Nearby analogues of the little red dots (compact, V-shaped spectrum, broad lines) at redshift under 1 in Euclid DR1, DESI and SDSS, not in published lists.'],
    ['orc', 'Odd radio circles and other unexplained ring-shaped radio sources in RACS, EMU, VLASS, LoTSS or MeerKAT public images. Look at the images; supernova remnants and bent galaxies are the usual impostors.'],
    ['giantradio', 'Giant radio galaxies larger than 3 Mpc, or with a very odd shape, in LoTSS, RACS or VLASS, matched to hosts with redshifts. Compare with published giant lists.'],
    ['dwarfgal', 'New faint satellites of the Milky Way or star clusters: overdensities of stars sharing motion, distance and an old sequence in DR4, checked with Legacy Surveys, DELVE or DES photometry. Two were announced on 21 December, so check those first.'],
    ['stream', 'New stellar streams, or a known stream with a gap, spur or unexpected progenitor, from DR4 motions, velocities and metallicities.'],
    ['nebula', 'Uncatalogued symmetric shells or nebulae around hot stars and white dwarfs in WISE, GALEX and public H-alpha surveys: planetary nebulae, nova shells and hidden supernova remnants. A star at the exact centre is the test.'],
    ['bowshock', 'Bow shocks in WISE or Spitzer images pointing along the DR4 motion of a runaway star, especially one with a compact companion or a pulsar.'],
    ['ydwarf', 'The coldest brown dwarfs: CatWISE and unWISE motion with SPHEREx or Euclid colours, objects within 20 pc that are colder than 400 K. An earlier sweep here covered bright fast ones (swarm_brown_dwarfs), so go fainter or redder, or into the Galactic plane.'],
    ['offsetbh', 'Quasars displaced from their host galaxy or with a centre that jitters in DR4 (dual or recoiling black holes): astrometric noise, multi-peak flags and Legacy or Euclid images.'],
    ['streak', 'Thin straight streaks of young stars pointing at a compact source (a runaway supermassive black hole), or other unexplained linear features, in Euclid DR1 or Legacy Surveys images. Satellites and edge-on galaxies are the usual impostors.'],
    ['darkcomet', 'Asteroids with a non-gravitational push and no visible tail, or with orbits that hint at an interstellar or comet origin: JPL SBDB and Horizons, MPC and DR4 sso_observation residuals.'],
    ['asteroidpair', 'Pairs or clusters of asteroids that separated less than 20,000 years ago: near-identical orbits in SBDB or MPC (or DR4 proper elements), then integrate backwards to test. Compare with the published pair lists.'],
    ['activeast', 'Asteroids that brighten or grow a tail: DR4 sso_observation brightness outliers around perihelion, plus archival images from the Legacy Surveys, ZTF or DECam.'],
    ['oddrock', 'Asteroids whose DR4 reflectance spectrum does not fit where they live (a very red one in the inner belt, an olivine or metal fragment, a D-type near Earth), including possible spacecraft targets.'],
    ['irexcess', 'Ordinary old main-sequence stars with an extreme mid-infrared excess in WISE that nothing explains, using DR4 to remove binaries and young stars and unWISE, radio and Legacy images to remove background galaxies.'],
  ],
}

const S = { type: 'string' }
const N = { type: 'number' }
const LEAD = {
  type: 'object',
  properties: {
    name: S, topic: S, ra: N, dec: N, dr4_id: { type: 'string', description: 'Gaia DR4 source id as text, or empty' },
    what: { type: 'string', description: 'one sentence a non-astronomer understands' },
    numbers: { type: 'string', description: 'key measurements with errors' },
    evidence: S, null_test: S, boring_explanation: S, already_listed: S, failed_checks: S, next_observation: S,
    p_real: N, p_unreported: N, wow: { type: 'integer', minimum: 1, maximum: 10 }, files: S,
  },
  required: ['name', 'ra', 'dec', 'what', 'numbers', 'evidence', 'null_test', 'boring_explanation', 'already_listed', 'failed_checks', 'p_real', 'p_unreported', 'wow'],
}
const HUNT = {
  type: 'object',
  properties: { searched: { type: 'string', description: 'what data and how many objects' }, leads: { type: 'array', items: LEAD, maxItems: 3 }, near_misses: S, problems: S },
  required: ['searched', 'leads', 'near_misses', 'problems'],
}
const VERDICTS = {
  type: 'object',
  properties: {
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          name: S, verdict: { type: 'string', enum: ['survives', 'weakened', 'refuted', 'already_known', 'could_not_check'] },
          reproduced: { type: 'boolean', description: 'you re-derived the key number yourself from the archive' },
          why: S, prior_claims: S, checks_failed: S, p_real: N, p_unreported: N,
        },
        required: ['name', 'verdict', 'reproduced', 'why', 'prior_claims', 'checks_failed', 'p_real', 'p_unreported'],
      },
    },
  },
  required: ['verdicts'],
}

const g = args.group
const root = args.repo || '/home/user/astro-hunter'
const work = args.work
const dir = `${root}/swarm_wow_2026_12`
const common = `Read ${dir}/BRIEF.md first and follow it. The shared code is ${dir}/tools.py (run with WOW_WORK=${work}). Today is ${args.today}. `
const topics = G[g]
if (!topics) throw new Error(`unknown group ${g}`)
log(`Group ${g}: ${topics.length} topics`)

const trios = []
for (let i = 0; i < topics.length; i += 3) trios.push(topics.slice(i, i + 3))

const out = await pipeline(
  trios,
  async (trio) => {
    const r = await parallel(trio.map(([key, text]) => () => agent(
      `${common}You are a hunter. Your key is "${key}"; work in ${work}/h/${key}/.\n\nTopic: ${text}\n\nPlan the cut that isolates the rare case, run it on real data, run a null test, look closely at the best few, check who has already listed them (including arXiv papers from the last month), and return at most 3 leads. If the exact data you need is unavailable, use the nearest public substitute and say so. An empty list is fine.`,
      { label: `hunt:${key}`, phase: 'Hunt', schema: HUNT })))
    return trio.map(([key], i) => ({ key, ...(r[i] || { searched: 'AGENT FAILED', leads: [], near_misses: '', problems: 'agent failed' }) }))
  },
  async (hunts, trio, i) => {
    const leads = hunts.flatMap(h => h.leads.map(l => ({ ...l, topic: h.key })))
    if (!leads.length) return { hunts, verdicts: [] }
    const v = await agent(
      `${common}You are a skeptic. Work in ${work}/h/refute_${g}${i}/. Other agents returned the leads below. Try hard to kill each one. For each: fetch the raw data again yourself and re-derive the key numbers without using their code; test the boring explanations (blend, alias, scan-law or instrument period, bad parallax, wrong star type, image artefact); then search for any earlier claim: the official DR4 tables including the _supp ones, VizieR, NED, arXiv (last month especially, by object name, coordinates and by topic), alphaXiv full text, Zenodo and GitHub. "survives" needs a number you reproduced. If a service was down, say so and do not count it as a pass. The leads are claims to test, not facts:\n\n${JSON.stringify(leads, null, 1)}`,
      { label: `refute:${trio.map(t => t[0]).join('+')}`, phase: 'Refute', schema: VERDICTS })
    return { hunts, verdicts: v ? v.verdicts : [], unverified: !v }
  },
)

phase('Judge')
const done = out.filter(Boolean)
const hunts = done.flatMap(d => d.hunts)
const verdicts = done.flatMap(d => d.verdicts)
const alive = verdicts.filter(v => v.verdict === 'survives' || v.verdict === 'weakened' || v.verdict === 'could_not_check')
log(`${hunts.reduce((a, h) => a + h.leads.length, 0)} leads, ${alive.length} not refuted; ${trios.length - done.length} trios lost`)
const judge = await agent(
  `${common}You are the judge for group ${g}. Below are all hunts and all skeptics' verdicts. Rank the leads that were not refuted by (chance real) x (chance unreported) x (how remarkable). For the top 3, open their files in ${work}/h/ and check that the key numbers agree with what was reported; look at the plots. Write ${work}/RESULTS_${g}.md: a table of survivors, a table of refuted or already known leads with the reason, one line per topic on what was searched, and which topics failed or deserve a second look and why. Be plain and strict: every object is an unconfirmed candidate. Return the same text, with the best lead first.\n\nHUNTS:\n${JSON.stringify(hunts)}\n\nVERDICTS:\n${JSON.stringify(verdicts)}`,
  { label: `judge:${g}`, phase: 'Judge' })
return { group: g, judge, alive, hunts, verdicts }
