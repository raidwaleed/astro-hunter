# runawaygal notes
start 07:24. DataLab TAP works: pulling DESI DR1 zpix+photometry z<0.06 (desi_?.csv), SDSS DR17 specobj (sdss.csv).
07:36 tables: DESI 313k rows z<0.06, SDSS 157k, 2MRS 42k. Compact red (Re<0.65 kpc, g-r>0.62, -20<Mr<-15.5): 2194. CZ15 list: 69 in DESI table, 35 pass cuts (others Re/z).
iso.pkl: no 2MRS MK<-23.3 within 2 Mpc & 1000 km/s, no DESI Mr<-19.5 within 1 Mpc: 196 at z<0.05. fast.pkl: 54 on cluster sightlines with |dv|>vesc - nothing striking (all have own-z neighbours or loose cluster sigma).
Spectra by range read from DESI coadds: spec.py -> iso_sp.pkl
07:40 spectra of 196 isolated reds: 66 old (Ha EW>-0.5 abs, D4000>1.35), 106 have Ha emission (dusty/star-forming impostors). 25 have no DESI/SDSS galaxy within 1 Mpc & 1000 km/s. Next: NED environment, images, known lists.
07:46 fin.pkl: 40 old, isolated (<=1 neighbour in 1 Mpc/1000km/s). HECATE env check done (some cones returned nothing = failed check). CZ15 controls: 35/35 pass old-spectrum test.
Short list: 252.213+16.938, 183.112+31.618, 140.573-8.585, 191.736+56.533, 73.238-9.982, 36.953+29.823, 110.903+74.203
07:50 env control: 156 CZ15 cEs with hosts <1 Mpc: 0 called isolated by my test (0/156 false); 4/18 hostless ones isolated. Null: shuffled redshifts -> 389-422 of 1384 isolated vs 73 real. normal-size red 47/1500.
07:55 own PSF-convolved fits: 73.238-9.982 Re .58-.66 kpc; 36.953+29.823 .47-.58 kpc; 191.736 unstable .3-.86. Prior art to read: arXiv 2607.21818 (compact galaxies SDSS+DESI DR1; full catalogue "in prep"), 2601.02579.
07:55 Best: 252.213+16.938 z.0211 (nearest any galaxy 1.47 Mpc; nearest Mr<-20.5 3.95 Mpc; no NED redshift). 73.238-9.982 coverage only 3 gal/deg2 (weak). 36.953+29.823 n1=0, nearest 1.77 Mpc along a z=.047 structure.
Prior art: arXiv 2607.21818 has 701 compact galaxies z<.05 SDSS phot + DESI DR1 z, no public list; finds compact ones favour isolation.
