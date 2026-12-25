export const meta = {
  name: 'wow-hunt-e',
  description: 'One group of 25 agents: 18 hunters on rare-object topics, 6 skeptics, 1 judge',
  phases: [
    { title: 'Hunt', detail: '18 hunters, one rare-object topic each' },
    { title: 'Refute', detail: '6 skeptics re-derive and try to kill every lead' },
    { title: 'Judge', detail: 'rank what is left and say what was missed' },
  ],
}

const G = {
  E: [
    ["xrayburst", "Bright, short X-ray flares or fading sources in the public Chandra, XMM-Newton (4XMM), Swift (LSXPS, 2SXPS) and eROSITA DR1 catalogues with no known counterpart type: fast X-ray transients, magnetar outbursts, shock breakouts. Flaring normal stars are the usual impostor: check for a Gaia star at the position."],
    ["ulx", "X-ray sources outside the centres of nearby galaxies that are extremely bright (over 1e40 erg/s, or over 1e41 for an intermediate-mass black hole) or that vary by over 100 times, in 4XMM, Chandra CSC and Swift. Background quasars and wrong host distances are the usual impostors."],
    ["qpe", "Repeating X-ray eruptions or regular X-ray periods from the centres of galaxies in public XMM-Newton, Chandra and NICER data. Controls: GSN 069, eRO-QPE1. Look at sources with short-term variability flags whose optical counterpart is a galaxy."],
    ["xperiod", "X-ray periods in 4XMM and Chandra catalogues or light curves for faint, unclassified sources in the Galactic plane: slow pulsars, magnetars and white dwarf accretors. Satellite orbit, dither and frame-time periods are the usual impostors."],
    ["fermitrans", "Fermi LAT sources that appeared, vanished or changed greatly between catalogue releases (3FGL, 4FGL-DR3, 4FGL-DR4, FAVA, 1FLT) and have no association, especially off the Galactic plane. Find the best radio, X-ray and optical counterpart and say what it is."],
    ["pulsarodd", "ATNF pulsar catalogue oddities: a companion mass near or above 2 solar masses with no optical counterpart, an extreme eccentricity, a pulsar whose motion, age and position disagree, or a possible association with a supernova remnant or cluster that nobody noted. Correct for Shklovskii and cluster acceleration."],
    ["radiotrans", "Radio sources that appeared or vanished between NVSS, FIRST, VLASS epochs, RACS-low, RACS-mid and RACS-high: over 5 times change at the same frequency. Look at the images. Resolution differences and side lobes are the usual impostors."],
    ["circpol", "Radio stars and circularly polarised radio sources in RACS, V-LoTSS and VLASS with no known stellar flare counterpart: ultracool dwarfs, star-planet interaction, or a new pulsar. Correct positions for proper motion before you match."],
    ["hstvar", "Hubble Source Catalog (version 3) and Hubble Catalog of Variables objects that changed hugely between visits, or that move, and that no paper explains: lensed stars, eruptions in nearby galaxies, optical transients. Look at the actual images; cosmic rays and edge effects are the usual impostors."],
    ["jwstodd", "Strange objects in public JWST catalogues and spectra (DJA, JADES, CEERS, COSMOS-Web, UNCOVER): extreme emission lines, very cold brown dwarfs seen by chance, or a redshift that contradicts the published one. Inspect the spectrum yourself and compare with published lists."],
    ["desistars", "DESI DR1 stellar spectra (MWS catalogues): the largest velocity changes between exposures of a single star, white dwarfs with odd lines (pollution by strange elements, very strong magnetic fields), and unclassifiable spectra. Look at the spectra; sky lines and cosmic rays are the usual impostors."],
    ["desigal", "DESI DR1 galaxies and quasars with impossible-looking spectra: two redshifts in one fibre (lens candidates), double-peaked or offset broad lines, extreme coronal lines, or very metal-poor dwarf galaxies near us. Compare with published DESI and SDSS lists."],
    ["keplersingle", "Kepler and K2 light curves (MAST): overlooked single or double long transits, moon-like or ring-like asymmetry in known giant planets, and dips in stars not on the KOI list. Compare with KOI, TCE, K2 candidate and citizen-science lists."],
    ["ttvodd", "Known transiting planets (NASA Exoplanet Archive, Kepler TTV tables, TESS) whose published transit times drift or wobble in a way no paper explains: orbital decay, an unseen companion, or a wrong period. Use at least two independent time sets and check the time systems (UTC versus TDB)."],
    ["planetarch", "The NASA Exoplanet Archive as a population: a confirmed planet whose published values contradict each other or physics (denser than iron, larger than its Roche lobe, a host age or radius that DR4 revises strongly) so that its nature changes. Say which published value is wrong and why."],
    ["gwcounter", "Gravitational-wave public events (GWOSC, GWTC lists and the latest O4 releases) and public GRB, neutrino and FRB lists: unreported time and position coincidences with a properly computed chance rate, or an event in a mass gap. A trials factor is required."],
    ["frbhost", "CHIME and other public fast radio burst catalogues: a repeater or a precisely located burst with a persistent radio source, an unusual host, a very near galaxy or a Galactic object in its error region that no paper notes, or a period in the burst times. Compute the chance coincidence."],
    ["snrlost", "Historical and Galactic remnants: unexplained thermal or non-thermal shells, or central compact objects with no neutron star noted, in eROSITA DR1, Chandra, XMM, RACS and LoTSS images. Compare with the Green catalogue, SNRcat and recent eROSITA and ASKAP lists."],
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
const common = `Read ${dir}/BRIEF.md first and follow it. The shared code is ${dir}/tools.py (run with WOW_WORK=${work}). Today is ${args.today}. Group B is running on the same machine and has a deadline, so the Gaia archive queue is its priority: use Gaia only for a few small lookups of single objects, never for large scans, and use at most one process at a time. A folder in the work directory that is not yours belongs to another agent: do not write in it. `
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
      `${common}You are a skeptic. Work in ${work}/h/refute_${g}${i}/. Other agents returned the leads below. Try hard to kill each one. For each: fetch the raw data again yourself and re-derive the key numbers without using their code; test the boring explanations (blend, alias, scan-law or instrument period, bad parallax, wrong star type, image artefact); then search for any earlier claim: the official DR4 tables including the _supp ones, VizieR, NED, arXiv (last month especially, by object name, coordinates and by topic), arXiv full text, Zenodo and GitHub. "survives" needs a number you reproduced. If a service was down, say so and do not count it as a pass. The leads are claims to test, not facts:\n\n${JSON.stringify(leads, null, 1)}`,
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
