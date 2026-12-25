# Round 2: 32 new topics in four groups

Same goal and rules as `../BRIEF.md`: a rare, real object that nobody has reported, always called an
unconfirmed candidate. Groups A to E already cover the topics in `../hunt.workflow.js` and in
`hunt_e.workflow.js` on the branch `claude/wow-hunt-b`. Do not repeat those.

If a data set below is not public, needs a login or does not answer, say so and use the nearest public
substitute. Controls (known objects your method must recover) and a null test are required every time.

## Group F: things that change
- **rubinalert**: the Rubin Observatory alert stream through public brokers that need no login (ALeRCE, Fink, Lasair, ANTARES). First find out what is open. Then the strangest objects with no class: odd colour, odd speed, no host.
- **ztframp**: stars that brighten or fade steadily by over 1 mag through years of ZTF or ATLAS data and carry no class. Exclude Miras, Be stars and high proper motion.
- **ztffast**: minute-scale changes in the ZTF high-cadence fields and other public fast surveys: lone flashes, new ultrashort periods. Asteroids and satellites are the usual impostors.
- **plates**: a century of Harvard plates (DASCH): stars that changed for good, or erupted once and were never noticed. Plate defects are the usual impostor, so demand several plates.
- **brightonce**: stars of magnitude 8 to 12 with one unexplained event (a dip or a brightening of days to months) in ASAS-SN, KELT, ASAS or TESS data.
- **irtransient**: mid-infrared outbursts in the full NEOWISE data with no optical counterpart: buried supernovae, stellar mergers, stars torn apart in dusty galaxies.
- **snrise**: supernovae and other transients that happened to sit in a TESS field: an unreported early bump, shock breakout or pre-explosion outburst. Use TESScut and check the background carefully.
- **lensedsn**: supernovae or other transients within a few arcseconds of a known or likely lens galaxy, or too bright for their host's redshift: gravitationally lensed supernovae.

## Group G: stars and planets
- **brightmono**: single long transits on bright Sun-like stars (TESS magnitude under 9.5) in SPOC or QLP data that no list contains. Groups A to E only searched K and M dwarfs.
- **halohost**: transits of very metal-poor, halo or thick-disc stars: planet candidates around some of the oldest stars. Few are known.
- **subdwarf**: eclipses and transits of hot subdwarfs and other stripped stars in TESS: brown dwarf or planet-mass companions.
- **onesided**: stars whose pulsations are trapped on one side by a close companion, and other odd pulsators, in two-minute TESS data.
- **heartbeat**: heartbeat stars with record amplitude, eccentricity or period, or with a dark companion.
- **sdssv**: public SDSS-V data (latest release): stars with huge velocity changes between visits, strange emission lines or two unrelated spectra.
- **lamosttd**: LAMOST repeat spectra (low and medium resolution): large velocity swings, or lines that appear and vanish, with no Gaia orbit or paper.
- **seismic**: red giants with Kepler, K2 or TESS oscillations whose mass, age, rotation or core contradicts their chemistry: merger products, stars that swallowed a companion.

## Group H: galaxies
- **darkgas**: hydrogen clouds with no visible galaxy (ALFALFA, FASHI, WALLABY): dark galaxies. Tidal debris and wrong positions are the usual impostors, so check deep images.
- **ionecho**: huge glowing gas clouds beside galaxies whose centre has faded (like Hanny's Voorwerp), from odd colours in Legacy Surveys, HSC or SDSS images.
- **legacylens**: gravitational lenses in Legacy Surveys DR10 or HSC images outside the Euclid area that no lens list has. Prefer systems with a spectrum showing two redshifts.
- **runawaygal**: compact elliptical galaxies or other galaxies thrown out of their group or cluster, or moving far too fast for their surroundings.
- **relic**: clusters with radio relics or halos not in the literature, best with a pair of relics on opposite sides (LoTSS, RACS, EMU, NVSS with X-ray or cluster catalogues).
- **diffuse**: ultra-diffuse galaxies with something odd: far too many star clusters, a bright nucleus, or no sign of dark matter in published velocities.
- **deadgiant**: massive galaxies in DESI or SDSS with contradictory spectra: extremely compact and old at low redshift (relic galaxies), or sudden shutdown with fast outflow.
- **tripleagn**: three or more active galaxies or quasars at one redshift within 100 kpc, from DESI, SDSS and X-ray or radio data.

## Group I: the Solar System
- **coorbital**: integrate newly catalogued asteroids: unreported quasi-moons, horseshoe companions or Trojans of Earth, Venus and Mars.
- **trojan**: Trojans or temporary companions of Saturn, Uranus and Neptune, and backward-moving objects locked to a planet.
- **interstellar**: objects with orbits open or nearly open before they met the planets, in current MPC and JPL data. Barycentric orbits, not heliocentric.
- **farobject**: distant objects beyond Neptune with orbits that break the known patterns; look for unlinked earlier images that would tighten the orbit.
- **fastspin**: asteroids larger than 300 m that spin faster than a rubble pile can survive, or tumble, from TESS, ZTF, ATLAS or Gaia data.
- **wobble**: asteroids with a moon, from a periodic wobble in Gaia DR4 asteroid positions or from eclipse dips in light curves.
- **meteors**: Global Meteor Network and CNEOS fireball data: an unlisted meteor shower, or a stream that matches a known asteroid or comet for the first time.
- **splitcomet**: comets or comet and asteroid pairs that share an orbit and broke apart, from orbit catalogues with backward integration and covariances.
