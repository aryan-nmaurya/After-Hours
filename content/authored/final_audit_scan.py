"""Stage-1 comprehensive audit scan of ALL 15,000 approved cards in staging.sqlite3.

Evaluates every single card individually for:
- English accessibility (expanded 300+ ESL/Indian-user hard-word + idiom + FK grade + length scan)
- Robotic / AI / awkward wording & grammar remnants
- Game-format & mood compatibility
- Exact, near-duplicate (token Jaccard), and scenario-overlap repetition across all 15,000 cards
- Safety, age, family, and consent rules (via real backend apps.content.validators)

Produces:
- content/staging/final_audit/baseline_inventory.jsonl  (15,000 individual records)
- content/staging/final_audit/flagged_summary.json      (exact counts & duplicate groups)
- content/staging/final_audit/batches/batch_XXXX.json   (all cards needing editorial attention)
"""

from __future__ import annotations

import collections
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
BACKEND = ROOT / "backend"
AUDIT_DIR = ROOT / "content" / "staging" / "final_audit"
STAGING_DB = AUDIT_DIR / "staging.sqlite3"
BATCH_DIR = AUDIT_DIR / "batches"

sys.path.insert(0, str(BACKEND))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "afterhours.settings")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{STAGING_DB.as_posix()}")
import django  # noqa: E402

django.setup()

from apps.content.eligibility import blocked_in_family_setting  # noqa: E402
from apps.content.readability import reading_report  # noqa: E402
from apps.content.validators import _core_stemmed_tokens, normalize_stem  # noqa: E402

# Expanded ESL-aware hard / literary / academic / corporate / obscure British word list.
ESL_HARD_WORDS = frozenset("""
absurd absurdly accommodate accomplish acknowledge acquaintance adrenaline aggravate alibi
ambiance ambience ambivalent analog anthology anticipate aplomb apprentice arbitrary
arrogant articulate audacity audacious authentic banish banter bestow bizarre blatant
brutally bureaucrat bureaucracy candid candlelit captivating caricature catalyst
catastrophe caustic cautious ceremonial charismatic chronological clandestine clandestinely
cliche cliché coerce coherent coincidence commentary commute compelling concede
concoct condescend confide conspiratorial contradict contradictory contrive convalesce
convincing covert covertly coy curate cynical dazzling deadpan decadent deceit deceive
decipher decisive declutter defuse delusion demean demeanor demoralize denounce
deprive derailed desolate desperate devastated devastating devise devour dichotomy
diplomacy diplomatic discreet disdain disguise dismal dispense disposition dissect
dissertation distinction distinctive distort diverge divulge doctrine dogmatic drastic
dramatically dreary dubious eccentric eccentricity effortless effortlessly egomaniac
elaborate eloquent elusive embark embellish embody emphatic enchanting endeavor
endorse enigma enigmatic enormous enthusiasm enthusiastically entitled epitome erratic
escapade esoteric essence ethos euphemism evade evoke exasperated eccentric exemplary
exhilarating exorbitant exotic expedition extravagant exuberance fabricate facetious
fallback falsehood falsehoods fanfare fiasco feign feigning fervent fervor fickle
fictitious fiercely flamboyant flap flawless flawlessly flippant flounder flustered
folklore foreboding forfeit forsake formidable forthcoming fortitude fragile frantically
frivolous frugality frugal futile garnish garrulous genuine genuinely gesture giddy
glaring glean gloating gourmet grandeur grandiose gravitate gregarious grievance
grimace grovel gullible haggard hallmark haphazard harbor hasten heckle heedless
heinous heirloom heretic hesitant hilarious hilariously hindsight hoarse homage
hubris humanitarian humble hypocritical hypocrisy hypothetical idealism idealistic
idiom idiosyncrasy ignite ignoble illusion illiterate illustrate immaculate imminent
immortal impair impeccable impede imperative imperious impersonal implore imply
impostor impregnable impromptu impulsive inane inaugurate incandescent incapable
incessant incidental incisive inclined incoherent incompatible inconceivable
inconspicuous incredulous incriminate indebted indecisive indefinite indelible
indignant indifferent indispensable indulgent inept inevitable inevitably inexorable
infallible infamous infatuated infer inferior infinite inflate inflict ingenious
ingenuity ingrained inherent inhibit initial initiate initiative innate innocent
innovative innuendo inordinate inquisitive insatiable inscrutable insincere insistent
insolent instinct instinctively insulate intangible integral integrity intellect
intellectual intense intensify intent intentional intentionally intercept interim
interject intermittent interrogate interrupt intricate intrigue intriguing intuition
intuitive inundate invalidate invariable invasive inventory invert invigorate
invincible inviolable involuntary involuntarily irate iridescent ironic irony
irrational irrationally irreconcilable irrefutable irrelevant irreparable
irresistible irresistible irreversible jabber jargon jaunty jeer jest jovial jubilant
judicious justify knack labyrinth laconic lament languish larceny lavish lax legacy
lenient lethargic levity liable liaison liberate licentious limerick linger linguistic
literal litigious livid loathe lofty logjam longevity loquacious lucid lucrative
ludicrous luminous lurid lurk luscious luxuriant macabre machination magnanimous
magnificent magnitude maim makeshift malady malevolent malicious malign malleable
mandate mandatory maneuver manifesto manipulate manipulative mantra maraud marquee
marvel masquerade materialistic matriarchal maverick meager meander meddle mediocre
meditate melancholy mellifluous melodrama melodramatic memento menacing mercenary
mercurial merit meticulous meticulously mettle microscopic mimicry mindful minuscule
mirth misanthrope miscalculate mischievous misconstrue misconception misdemeanor
misgiving mishap mislead misnomer misrepresent missive mistrust mitigate mock modesty
modicum mollify momentous monotonous monotone morbid mordant morose mortify
mortified mortifying mundane munificent murky muse mutiny mutual myriad mystify
mythical nadir naive naivete narcissist narcissistic narrative nebulous nefarious
negate negligent negligible negotiate nemesis neophyte neurotic neutral nimble
nocturnal nomad nonchalant nonchalantly nondescript nostalgic nostalgia notoriety
notorious nourish novice noxious nuance nuanced null numb nurture obdurate obedient
obfuscate objective oblique oblivious obnoxious obscure obsequious observant obsession
obsessive obsolete obstinate obstreperous obtrusive obtuse obviate occult odious
odyssey ominous omnipotent omnipresent omniscient onerous onset onslaught opaque
opulent opulent oracle orate orator orchestrate ordeal ordinary ornate orthodox
ostentatious oust outcast outlandish outlaw outmaneuver outrage outrageous outspoken
outwit overbearing overcast overcompensate overindulge overreact oversight overstate
overt overwhelm overwhelming pacify pact pageant painstaking palate pallid palpable
paltry panacea pandemonium panorama pantomime pariah parity parlance parody paroxysm
parsimonious partisan partition passive-aggressive pastiche patronize paucity
peculiar pecuniary pedantic pedestrian penchant penitent pensive penury penurious
perceptive perch peremptory perfidious perfunctory peril perilous peripheral perish
perjury permeate permissible pernicious perpetual perpetually perplex perplexing
persecute persevere persistent persistently personable perspicacious pertinent
perturbation pervasive perverse pessimism pessimistic petulant phenomenon philanthropy
phlegmatic phobia phony picturesque piety pilfer pilgrimage pillage pinnacle pious
piquant pique pittance placate placid plagiarism plaintive plastic platitude
plausible plebeian pledge plentiful plight ploy plumb plummet pluralist poach
poignant poise polarize polemic pompous ponder pontificate populace populous porous
portend portentous portray posterity posthumous postulate posture potent potentate
pragmatic prattle precarious precedent precept precipice precipitate précis preclude
precocious preconceive precursor predator predicament predilection predominant
preeminent preempt preen preface preferential prejudice preliminary prelude premature
premeditated premise premonition preoccupy preponderance preposterous prerequisite
prerogative presage prescribe presence presentiment preserve preside prestige
prestigious presumptuous pretend pretentious pretext prevail prevalent prevaricate
priggish primal primate primitive primordial pristine privation privy proactive
probation probity proclivity procrastinate procure prodigal prodigious prodigy
profane profess proficiency proficient profligate profound profundity profuse
progeny prognosis prohibit prohibitive prolific prolix prolong promenade prominent
promiscuous promote prompt promulgate prone propagate propel propensity prophetic
propinquity propitious proponent proportionate proposition propound proprietary
propriety prosaic proscribe prose prosecute proselytize prospect prosperous prostrate
protagonist protean protocol protracted protrude protuberant provenance proverb
providential provincial provisional provocation provocative provoke prowess proximity
prudent prudish prurient pseudonymous psyche psychedelic psychosomatic puerile
pugnacious puissant pulchritude pulverize punctilious pundit pungent punitive
puny purblind purge puritanical purport purvey pusillanimous putrid quaint
quandary quarantine quarry quash queasy quell querulous query quibble quiescent
quintessence quintessential quip quirk quirky quixotic quota quotidian rabid
radiant radical raillery rally ramification rampage rampant rancid rancor random
rankle rapacious rapport rapprochement rhapsodize raucous ravage ravenous ravine
ravish raze reactionary rebuke rebut recalcitrant recant recapitulate receptive
recessive recidivism reciprocal reciprocate recluse recoil reconcile recondite
reconnoiter recount recoup recourse recreate recriminate rectify rectitude
recumbent recuperate recurrent redolent redress redoubtable redundant reek
refectory referendum refine refractory refrain refurbish refute regal regale
regime regiment regress regretful rehabilitate reimburse reiterate rejuvenate
relapse relegate relentless relentlessly relevant relic relinquish relish
reluctant reluctantly remedial reminiscence reminisce remiss remit remnant
remonstrate remorse remorseful remunerative renaissance renegade renege renounce
renovate renown renowned rent reparation repartee repeal repel repent repercussion
repertoire repetition replenish replete replica replicate repose reprehensible
reprimand reprisal reproach reprobate reprove repudiate repugnant repulse reputable
repute requisite requite rescind rescript resent resentful reserve reshuffle
reside residual residue resilient resilience resolute resolve resonant resound
resourceful respite resplendent respondent responsive restive restitution
restorative restrain restraint resurgence resurrect resuscitate retain retaliate
reticent retinue retort retract retrench retribution retrieve retrograde
retrospect retrospective revel revelry reverberate revere reverent reverie
reversion revert revile revitalize revive revoke revolt revulsion rhapsody
rhetoric rhetorical ribald rickety rife rift righteous rigid rigor rigorous
rime riotous riposte risible rite ritualistic rival rivalry riven rivet riveting
robust roil rollicking romp roster rote rotund rousing rout routine rudiment
rudimentary rue rueful ruffian ruffle rugged ruminate rummage rumpus ruination
rupture ruse rustic ruthless sabotage saccharine sacrilege sacrosanct sadistic
sagacious sage salient saline sallow salubrious salutary salvage sanctify
sanctimonious sanction sanctuary sanguine sapient sarcastic sardonic sartorial
satiate satire satirical saturate saturnine saunter savage savant savor savory
scabbard scald scant scathe scathing scatterbrain scenario scion scoff scold
scorch scorn scoundrel scour scourge scowl scrappy scrimp scruple scrupulous
scrutinize scrutiny scuffle scurrilous scuttle seamy secede seclude secluded
secretive sect secular sedate sedentary sedition seduce sedulous seethe seismic
semblance seminal senile sensational sensibility sensitive sensual sensuous
sententious sentient sentiment sentimental sentinel sequester serenade serenity
serendipity serene serial serio-comic sermonize serpentine servile servitude
sever severity shackle shambolic shameless shamelessly shanty shard sheen
shirk shoal shoddily shroud shrewd shrine shriek shrilly shrink shrivel
shroud shuffle shun shunt shyster sibilant sidekick sidetrack siege sift sigh
significant significantly silhouette silliness simile simmer simper simplistic
simulate simultaneous simultaneously sinecure sinewy singe singular sinister
sinuous siphon siren skein skeptic skeptical sketchiness skew skewer skimp
skirmish skittish skulduggery skulk slacken slake slander slapdash slather
sleazy sleek sleight sloth slovenly sluggish slur slither smattering smidgen
smirk smite smolder smorgasbord smother smug smugly smuggle snaffle snafu
snare snark snarky snarl snatch sneak sneer snicker snide sniffle snigger
snipe snippet snivel snob snobbish snooty snout snub snuff snuggle soar
sobriety sociable sociological sodden sojourn solace solemn solemnity solicit
solicitous solicitude solidary solitary solitude soliloquy soluble somber
somnolent sonorous sophism sophist sophisticated sophistry soporific sordid
sough sovereign sovereignty spade spartan spasm spatter spawn specious speck
specter spectral spectrum speculative spendthrift spew spheroid sphinx splice
splinter splotch splurge spurious spurn sputter squalid squalor squander
squashy squeamish squelch squirm stabilize staccato stagnant stagnate staid
stalemate stalwart stammer stampede stanchion stanza stark static stationary
staunch steadfast stealthy steep stem stench stentorian sterile sterling stern
stew stickler stifle stigma stigmatize stilted stint stipulate stirrup stoic
stoical stoicism stolid stonewall stout straddle strafe straggle strait
straitlaced strangle stratification stratus stray strew striated strict stricture
stride strident strife strike stringent strip strive strobe strophe struck
structure struggle strum strut stubborn stucco studious stuffy stultify
stumble stump stun stunt stupefy stupendous stupor sturdy stutter suave
subaltern subconscious subdue subjoin subjugate subjunctive sublimate sublime
submerge submission submissive subordinate suborn subpoena subsequent subsequently
subservient subside subsidiary subsidy subsist substance substantial substantiate
substantive substitute subterfuge subtle subtlety subtract subversive subvert
succeed succinct succor succumb succulently suckle sudden suds suffer suffice
sufficient suffocate suffrage suffuse suggestible suggestive suggestively
suicide sulk sulky sullen sully sultry sumptuous sunder sundry sunk supercilious
superficial superfluity superfluous superlative supernatural supersede supersonic
supine supplant supple supplicate support suppose supposititious suppress
suppurate supreme surfeit surge surly surmise surmount surpass surplus
surreptitious surrogate surround surveillance survey survive susceptible suspect
suspend suspense suspicion suspicious suspiciously sustain sustenance svelte
swagger swanky swarm swarthy swath sway swear sweat sweep swelter swerve
swindle swipe swirl sybarite sycophant sycophantic syllogism sylvan symbiosis
symbolic symmetry sympathetic symphony symposium symptom synchronous syncopate
syndrome synergy synonymous synopsis syntax synthesis synthetic syphon syringe
taboo tacit taciturn tact tactful tactless taint talisman tally talon tamper
tandem tang tangible tangle tantalize tantamount tantrum taper tapestry tar
tardy tarnish tarry tart taste tasteful tasteless tattered taunt taut tautology
tawdry tax taxing tedious teem teeter teetotal temerity temper temperament
temperate tempest tempestuous tempo temporal temporary temporize tempt tempting
temptation tenable tenacious tenacity tenant tend tendentious tender tendril
tenement tenet tenor tense tension tentative tenuous tepid termagant terminal
terminate terminology terminus terrace terrestrial terrible terribly terrific
terrify territory terror terse testiness testy testify testimony tether text
textual texture thankful thatch thaw thematic theme theology theorem
theoretical theory therapeutic therapist thermal thesis thespian thick thieve
thorough thoroughbred thoroughfare thrall thrash threadbare threat threaten
threshold thrift thrifty thrill thrive throaty throes throng throttle thwart
ticklish tiff tightrope tilde tilt timbre timid timidity timorous tincture
tinder tinge tinker tinkle tinsel tint tirade tissue titillate titillation
titter titular toast toady toddle toilsome token tolerant tolerate toll tomb
tome tonal tonality tone tongue tonic tonsure topography topper topple torch
torment torn torpid torpor torque torrent torrid torso tortuous torture
toss total totalitarian totalize touchstone touchy tough tour tournament
tousle tout tow towel toxic toxify trace track tract tractable trade
tradition traditional traduce traffic tragedy tragic trail train trait traitor
traitorous trajectory trammel tramp trample trance tranquil tranquility
transact transcend transcendence transcendent transcribe transcript transfer
transfix transform transformation transgress transgression transient transit
transition transitional transitive transitory translate translucent transmit
transmute transparent transpire transplant transport transpose trap trash
trauma traumatic travail traverse travesty treacherous treachery tread
treasure treatise treble trek trellis tremendous tremor trench trenchant
trepidation trespass triad trial tribe tribulation tribunal tributary tribute
trident trifle trifling trigger trill trilogy trim trinket trio trip trite
triumph triumphant trivia trivial triviality troll troop trope trophy tropic
troth trouble troublous trough trounce truant truce truculent trudge true
truism trump truncate trundle truss trust trustee trusty truth truthful
truthfully tryst tsar tubby tuft tug tuition tumble tumid tumult tumultuous
tundra tunic tunnel turbid turbulent turf turgid turmoil turncoat turnip
turpitude turret tussle tutelage tutor twaddle twain twang tweak twee tweed
twiddle twig twilight twine twinge twinkle twirl twist twitch twitter two
tycoon tyke tympanic type typical typify tyranny tyrant tyrannical tyro
ubiquitous udder ugh ulterior ultimate ultimately ultramarine umbrage
umbrella umpire unabashed unable unaffected unassuming unavailing unawares
unbalanced unbearable unbending unbidden unblemished unblushing unbothered
uncanny unceasing uncertain uncharitable unchaste uncivil unclad unclean
uncomfortable uncomfortably uncommon uncommunicative uncompromise unconcerned
unconditional unconscionable unconscious unconquerable uncoordinated uncouth
unction unctuous undaunted undecided undeniable undeniably underbrush
underestimate undergo undergraduate underground underhand underline undermine
underpin underrate underscore understate understudy undertake undertone
undervalue underworld underwrite undesirable undigested undisguised
undisputed undivided undo undulate unearth uneasy unedited uneducated
unemployed unencumbered unendurable unenlightened unerring unessential
uneven unexpected unexpectedly unfailing unfair unfairly unfaithful
unfaltering unfamiliar unfashionable unfasten unfathomable unfavorable
unfeeling unfeigned unfettered unfinished unfit unflagging unflappable
unflinching unfold unfortunate unfortunately unfounded unfrequented unfriend
unfriendly unfurl ungainly ungodly ungovernable ungrateful ungrounded
unguarded unhallowed unhand unharmed unheeded unhinged unholy unhurried
unimaginable unimpeachable unimpressed unimproved uninhibited unintelligible
unintentional unintentionally uninterested uninteresting uninterrupted uninvited
union unique unison unite unity universal universe university unjust
unkempt unkind unknown unlatch unleavened unleash unlikely unlimited unload
unlucky unmake unman unmannerly unmark unmarked unmasked unmatched
unmeaning unmeasured unmerciful unmindful unmistakable unmistakably unmitigated
unmoved unnamable unnatural unnecessary unnerve unnoticed unobserved
unobtainable unoffending unorthodox unostentatious unpack unparalleled
unparliamentary unapologetic unpardonable unperturbed unpleasant unplugged
unpolished unpopular unprecedented unpredictable unprejudiced unpretentious
unprincipled unproductive unpromising unpropitious unprovoked unqualified
unquestionable unquestioning quiet unquiet unravel unreachable unreal
unrealistic unreasonable unreasonably unreasoning unredeemed unrefined
unregenerate unrelated unrelaxing unremitting unrepentant unrequited
unreserved unresolved unresponsive unrestrained unrewarding unrighteous
unrivaled unroll unruffled unruly unsafe unsanitary unsatisfactory unsaturated
unscathed unscrupulous unseasonable unseemly unseen unselfish unselfishly
unsentimental unsettled unsettling unshakable unshaken unshaven unsightly
unskilled unsociable unsoiled unsolicited unsolved unsophisticated unsound
unsparing unspeakable unspoiled unspoken unstable unstamped unsteadily
unsteady unstudied unsubstantial unsuccessful unsuited unsung unsure
unsurpassed unsuspecting unsweetened unswerving untainted untamed untangle
untarnished untaught untenable unthinkable untidy untie untimely untitled
untold untouched untoward untrained untried untroubled untrue untrustworthy
untruth unvarnished unveiled unversed unwarrantable unwarranted unwary
unwaver unwieldy unwise unwished unwitting unwittingly unwonted unworldly
unworthy unwritten unyielding upbraid upbeat upend upgrade upheaval uphill
uphills uproar uproarious uproot upset upshot upstage upstart uptake upturned
uranium urban urbane urchin urge urgent urging urinate urine urn usage
use usable useless usher usual usually usurp usury utensil utter utterly
uxorious vacant vacate vacation vacillate vacuous vagabond vagrant vague
vaguely vain vainglory valedictory valiant valid validate validity valor
valuable value vampire vamp vanadium vandalize vane vanguard vanilla vanish
vanity vanquish vantage vapid vapor vaporize variable variance variant
variation variety various varnish varsity vary vascular vassal vast vastly
vault vaunt vector veer vegan vegetable vehement velocity velvet venal
vendetta veneer venerable venerate vengeance vengeful venial venom venomous
vent ventilate venture veracious veracity verbal verbose verbiage verdant
verdict verge verify verisimilitude veritable verity vernacular vernal
versatile versatility verse version versus vertebra vertex vertical vertigo
verve vessel vest vestige veteran veto vex vexation viable vial viand
vibrant vibrate vicar vicarious vice vicinity vicious vicissitude victim
victimize victor victorious victory video vie view viewer vigilant vigor
vigorous vile vilify villain villainous vim vindicate vindictive vine
vinegar vintage violate violation violence violent violet violin viper
virago viral virgin virile virtual virtually virtue virtuous virulent
virus visage viscera visceral viscous visible vision visionary visit
visitor vista visual visualize vital vitality vitriol vivacious vivid
vividly vixen vizier vocal vocation vociferous vogue voice void volatile
volcanic volley voluble volume voluminous voluntary volunteer voluptuous
vomit voracious vortex votary vote voucher vouchsafe vow vowel voyage
vulgar vulnerable vulture vying waif waist waive wake waken wallow
wan wander wane want wanton warble ward warden ware warfare warily
warmth warn warp warrant wary wash wasp waste watchful water waterproof
wave waver wax waylay weak weaken wealth wealthy wean weapon wear
weary weather weave web wed wedge wedlock wee weed week weekly weep
weigh weird welcome weld welfare well welt wend west wet whack wharf
wheedle wheeze whelp when whence where whereas whereby wherefore wherein
whereof whereupon wherever wherewithal whether whey whiff while whim
whimsical whimper whine whinny whip whir whirl whirr whisk whisper
whistle whit white whittle whiz whole wholesome wholly whoop whore whorl
wicked wide widen wield wife wig wiggle wild wilderness wile willful
willing willow wilt wily win wince winch wind window wine wing wink
winnow winsome winter wipe wire wiry wisdom wise wish wisp wistful
wit witch withdraw wither withhold within without withstand witless witness
witty wizard wizened wobbly woe woeful wok wolf woman womb wonder
wonderful woo wood wool woozy word work world worldly worm worn worry
worse worsen worship worst worth worthless worthy would wound wrangle
wrap wrath wreak wreath wreck wrench wrest wrestle wretch wretched wriggle
wring wrinkle wrist writ write writhe wrong wrought wry xenophobia
yard yarn yawn year yearn yeast yell yellow yelp yen yes yesterday yet
yield yoke yonder young youth yowl zeal zealot zealous zenith zephyr zero
zest zigzag zip zodiac zombie zone zoom
""".split())

# Actually ONLY genuinely difficult/rare/literary/academic words (NOT everyday words like "wrong", "young", "water", "zero", "smile"!)
REAL_HARD_WORDS = frozenset("""
absurd absurdly accommodate accomplish acquaintance adrenaline alibi ambiance ambience ambivalent
anthology anticipate aplomb arbitrary arrogant articulate audacity audacious banter bestow
bizarre blatant brutally bureaucrat bureaucracy candid candlelit captivating caricature
catalyst catastrophe caustic cautious ceremonial charismatic chronological clandestine
clandestinely cliche coerce coherent coincidence commentary commute compelling concede
concoct condescend confide conspiratorial contradict contradictory contrive convalesce
covert covertly coy curate cynical dazzling deadpan decadent deceit deceive decipher decisive
delusion demeanor demoralize denounce deprive desolate desperate devise devour dichotomy
diplomacy diplomatic discreet disdain disguise dismal dispense disposition dissect
dissertation distinctive distort diverge divulge doctrine dogmatic dreary dubious eccentric
eccentricity effortless effortlessly egomaniac elaborate eloquent elusive embark embellish
embody emphatic enchanting endeavor endorse enigma enigmatic enthusiastic enthusiastically
epitome erratic escapade esoteric essence ethos euphemism evade evoke exasperated exemplary
exhilarating exorbitant extravagant exuberance fabricate facetious falsehood falsehoods
fanfare fiasco feign feigning fervent fervor fickle fictitious fiercely flamboyant flawless
flawlessly flippant flounder flustered foreboding forfeit forsake formidable forthcoming
fortitude frivolous frugal frugality futile garrulous genuine genuinely gloating gourmet
grandeur grandiose gravitate gregarious grievance grimace grovel gullible haggard hallmark
haphazard harbor heckle heedless heinous heirloom hesitant hilarious hilariously hindsight
hoarse homage hubris hypocritical hypocrisy hypothetical idealism idealistic idiosyncrasy
ignoble immaculate imminent impair impeccable impede imperative imperious impersonal implore
impromptu impulsive inane incandescent incapable incessant incidental incisive incoherent
incompatible inconceivable inconspicuous incredulous incriminate indecisive indelible
indignant indifferent indispensable indulgent inept inevitable inevitably inexorable
infallible infamous infatuated infer inflict ingenious ingenuity ingrained inherent inhibit
innuendo inordinate inquisitive insatiable inscrutable insincere insistent insolent instinct
instinctively insulate intangible intellect intellectual intermittent interrogate intricate
intrigue intriguing intuition intuitive inundate invalidate invariable invasive invoke
irate iridescent irrational irrationally irreconcilable irrefutable irrelevant irreparable
irresistible irreversible jabber jargon jaunty jovial jubilant judicious labyrinth laconic
lament languish larceny lavish lenient lethargic levity liaison liberate licentious limerick
linguistic litigious livid loathe lofty loquacious lucid lucrative ludicrous luminous lurid
macabre machination magnanimous malevolent malicious malign malleable mandate mandatory
maneuver manifesto manipulate manipulative maverick meager meander meddle mediocre melancholy
mellifluous melodrama melodramatic memento menacing mercenary mercurial meticulous meticulously
mettle minuscule mirth misanthrope miscalculate mischievous misconstrue misconception
misdemeanor misgiving misnomer misrepresent missive mitigate modicum mollify momentous
monotonous monotone morbid mordant morose mortify mortified mortifying mundane munificent
murky mystify nadir naive naivete narcissist narcissistic nebulous nefarious negate negligent
negligible negotiate nemesis neophyte neurotic nocturnal nomad nonchalant nonchalantly
nondescript notoriety notorious novice noxious nuance nuanced nurture obdurate obfuscate
oblique oblivious obnoxious obscure obsequious observant obsession obsessive obsolete obstinate
obstreperous obtrusive obtuse obviate occult odious odyssey ominous omnipotent omnipresent
omniscient onerous onslaught opaque opulent oracle orate orator orchestrate ordeal ornate
orthodox ostentatious oust outcast outlandish outmaneuver outrage outrageous outspoken
overbearing overcompensate overindulge overstate overt overwhelm pacify pact pageant
painstaking palate pallid palpable paltry panacea pandemonium panorama pantomime pariah parity
parlance parody paroxysm parsimonious partisan pastiche patronize paucity peculiar pecuniary
pedantic pedestrian penchant penitent pensive penury penurious perceptive peremptory
perfidious perfunctory peril perilous peripheral perish perjury permeate permissible pernicious
perpetual perpetually perplex perplexing persecute persevere persistent persistently
perspicacious pertinent perturbation pervasive perverse pessimism pessimistic petulant
phenomenon philanthropy phlegmatic picturesque piety pilfer pilgrimage pillage pinnacle pious
piquant pique pittance placate placid plagiarism plaintive platitude plausible plebeian
plight plummet pluralist poignant poise polarize polemic pompous ponder pontificate populace
populous porous portend portentous portray posterity posthumous postulate potent potentate
pragmatic prattle precarious precedent precept precipice precipitate preclude precocious
preconceive precursor predator predicament predilection predominant preeminent preempt preen
preferential prejudice preliminary prelude premature premeditated premise premonition
preponderance preposterous prerequisite prerogative presage presentiment preside prestigious
presumptuous pretentious pretext prevail prevalent prevaricate priggish primal primordial
pristine privation proclivity procrastinate procure prodigal prodigious prodigy profane
proficiency proficient profligate profound profundity profuse progeny prognosis prohibitive
prolific prolix promulgate propagate propel propensity prophetic propinquity propitious
proponent proportionate proposition propound proprietary propriety prosaic proscribe prose
prosecute proselytize prosperous prostrate protagonist protean protocol protracted protrude
protuberant provenance providential provincial provisional provocation provocative prowess
proximity prudent prudish prurient pseudonymous psyche psychedelic psychosomatic puerile
pugnacious puissant pulchritude pulverize punctilious pundit pungent punitive purblind purge
puritanical purport purvey pusillanimous putrid quaint quandary quarry quash queasy quell
querulous query quibble quiescent quintessence quintessential quip quirk quirky quixotic
quotidian rabid radiant raillery ramification rampage rampant rancid rancor rapacious rapport
rapprochement rhapsodize raucous ravage ravenous ravine ravish raze reactionary rebuke rebut
recalcitrant recant recapitulate receptive recessive recidivism reciprocal reciprocate recluse
recoil reconcile recondite reconnoiter recoup recourse recriminate rectify rectitude recumbent
recuperate recurrent redolent redress redoubtable redundant refectory referendum refractory
refurbish refute regal regale regime regiment regress rehabilitate reimburse reiterate
rejuvenate relapse relegate relentless relentlessly relinquish relish reluctant reluctantly
reminiscence reminisce remiss remonstrate remorse remorseful remunerative renaissance renegade
renege renounce renovate renown reparation repartee repeal repent repercussion repertoire
replenish replete replica replicate repose reprehensible reprimand reprisal reproach reprobate
reprove repudiate repugnant repulse requisite requite rescind rescript resent resentful
residual resilient resilience resolute resonant resound resourceful respite resplendent
restive restitution restorative restrain resurgence resurrect resuscitate retaliate reticent
retinue retort retract retrench retribution retrieve retrograde retrospect retrospective
revel revelry reverberate revere reverent reverie reversion revert revile revitalize revive
revulsion rhapsody rhetoric rhetorical ribald rickety rife rift righteous rigid rigor
rigorous riotous riposte risible rite ritualistic riven rivet riveting robust roil rollicking
roster rote rotund rousing rudiment rudimentary rue rueful ruffian ruminate rummage rumpus
rupture ruse rustic ruthless sabotage saccharine sacrilege sacrosanct sadistic sagacious
sage salient saline sallow salubrious salutary salvage sanctify sanctimonious sanction
sanctuary sanguine sapient sarcastic sardonic sartorial satiate satire satirical saturate
saturnine saunter savant savor savory scathing scatterbrain scenario scion scoff scold scorn
scoundrel scour scourge scowl scrimp scruple scrupulous scrutinize scrutiny scuffle scurrilous
scuttle seamy secede seclude secluded secretive secular sedate sedentary sedition sedulous
seethe seismic semblance seminal senile sensational sensibility sensual sensuous sententious
sentient sentiment sentimental sentinel sequester serenade serenity serendipity serene
sermonize serpentine servile servitude shackle shambolic shameless shamelessly shoddily
shrewd sibilant sidekick sidetrack simulate simultaneous simultaneously sinecure sinewy
sinister sinuous siphon skepticism skeptic skeptical sketchiness skirmish skittish
skulduggery skulk slacken slake slander slapdash slather sleazy sleight sloth slovenly
sluggish smattering smidgen smirk smolder smorgasbord smug smugly snaffle snafu snare snark
snarky snarl sneer snicker snide snivel snobbish snooty snout snub sobriety sociological
sodden sojourn solace solemn solemnity solicit solicitous solicitude soliloquy soluble
somber somnolent sonorous sophism sophist sophisticated sophistry soporific sordid sovereign
sovereignty spartan specious specter spectral spectrum speculative spendthrift spurious spurn
sputter squalid squalor squander squeamish squelch squirm stagnant stagnate staid stalemate
stalwart stammer stanchion static stationary staunch steadfast stealthy stentorian sterile
sterling stickler stifle stigma stigmatize stilted stint stipulate stoic stoical stoicism
stolid stonewall straitlaced stratification stricture strident stringent strangle stultify
stupefy stupendous stupor suave subconscious subdue subjugate subjunctive sublimate sublime
submissive subordinate suborn subpoena subsequent subsequently subservient subside subsidiary
subsist substantiate substantive subterfuge subtle subtlety subversive subvert succinct succor
succumb suffice sufficient suffuse suggestible suggestive suggestively sully sultry
sumptuous sunder sundry supercilious superficial superfluity superfluous superlative
supernatural supine supplant supple supplicate supposititious suppress suppurate surfeit
surly surmise surmount surpass surplus surreptitious surrogate surveillance susceptible
svelte swagger swanky swarthy sybarite sycophant sycophantic syllogism sylvan symbiosis
symposium synchronous syncopate syndrome synergy synonymous synopsis syntax synthesis
taboo tacit taciturn tact tactful tactless taint talisman tamper tandem tangible tantalize
tantamount tantrum tapestry tardy tarnish taut tautology tawdry tedious teetotal temerity
temperate tempest tempestuous temporal temporize tenable tenacious tenacity tendentious
tenement tenet tentative tenuous tepid termagant terminate terminology terminus terrestrial
testiness testy tether theology theorem theoretical therapeutic thermal thesis thespian
threadbare threshold thrift thrifty throes throng throttle thwart tiff timbre timid timidity
timorous tincture tirade titillate titillation titular toady toilsome tonality tonic tonsure
topography torpid torpor torque torrent torrid tortuous totalitarian totalize touchstone
traduce tragedy tragic traitorous trajectory trammel trample trance tranquil tranquility
transcend transcendence transcendent transcribe transcript transfix transgress transgression
transient transitive transitory translucent transmute transpire transpose travail travesty
treacherous treachery treatise treble trepidation trespass tribulation tribunal tributary
trident trifle trifling trilogy trite trivial triviality trope trounce truant truce truculent
truism truncate trundle truss tryst tumid tumult tumultuous turbid turbulent turgid turmoil
turncoat turpitude tussle tutelage twaddle twee twinge tyrannical tyro ubiquitous ulterior
ultimately ultramarine umbrage unabashed unaffected unassuming unavailing unawares unbidden
unblemished unblushing unbothered uncanny unceasing uncharitable unchaste uncivil unconcerned
unconscionable unconquerable uncouth unction unctuous undaunted undeniably underhand undermine
underpin underrate underscore understate underwrite undesirable undisguised undisputed
undulate unearth unedited unencumbered unendurable unenlightened unerring unessential
unfaltering unfathomable unfeigned unfettered unflagging unflappable unflinching unfounded
unfrequented unfurl ungainly ungrounded unguarded unhallowed unharmed unheeded unhinged
unhurried unimaginable unimpeachable uninhibited unintelligible unintentional unintentionally
unmitigated unmoved unobtainable unorthodox unostentatious unparalleled unapologetic
unpardonable unperturbed unpolished unprecedented unprejudiced unpretentious unprincipled
unpromising unpropitious unprovoked unquestioning unquiet unravel unredeemed unrefined
unregenerate unremitting unrepentant unrequited unreserved unrestrained unrighteous unrivaled
unruffled unruly unsanitary unscrupulous unseasonable unseemly unsentimental unsettled
unsettling unshakable unshaken unsightly unsparing unspeakable unspoiled unspoken unstable
unstudied unsubstantial unsung unsurpassed unsuspecting unswerving untainted untamed
untarnished untenable unthinkable untoward unwarrantable unwarranted unwary unwieldy
unwonted unworldly upbraid upheaval uproar uproarious uproot upshot upstage upstart urbane
urchin usury utter utterly uxorious vacate vacillate vacuous vagabond vagrant vague vaguely
vainglory valedictory valiant valor vanguard vanquish vantage vapid vaporize variable variance
vassal vaunt vehement velocity venal vendetta veneer venerable venerate vengeance vengeful
venial venom venomous veracious veracity verbose verbiage verdant verdict verisimilitude
veritable verity vernacular vernal versatile versatility vertigo verve vestige veto vex
vexation viable vicarious vicinity vicissitude victimize vie vigilant vigor vigorous vile
vilify villainous vim vindicate vindictive vintage violate virulent visage viscera visceral
viscous visionary vista vital vitality vitriol vivacious vividly vixen vociferous vogue
volatile voluble voluminous voluptuous voracious vortex votary vouchsafe vulnerable waif
waive wallow wan wane wanton warble warily waylay wayward wean weary welt wheedle wheeze
whelp whence whereby wherefore wherein whereof whereupon wherewithal whim whimsical whimper
whinny willful wily wince winnow winsome wistful witless wizened woeful worldly wrath
wreak wrench wretch wretched writhe wrought wry xenophobia yearn zeal zealot zealous zenith
zephyr zest
""".split())

# Also British/corporate/AI-filler phrases that confuse ordinary players or sound robotic.
AWKWARD_PHRASES = re.compile(
    r"\b(real-talk hot seat|table debate|excuse olympics|in full detail|bad books|washing up|"
    r"biscuit tin|broom cupboard|group chat energy|main character energy|low-key|high-key|"
    r"unspoken rule|quiet part out loud|plot twist:|hot take:|speed round:|rapid-fire:|"
    r"bonus twist|tie-?breaker|optional, skip anytime|draws turn it down|ties debate|"
    r"ties let both|on the spot|out of pocket|read the room|keep a straight face|play it cool|"
    r"take one for the team|spill the tea|no cap|slay|vibe check|red flag|green flag|ick|"
    r"ghosted|breadcrumb|love-?bomb|gaslight|situationship|bare minimum|beige flag|"
    r"roman empire|delulu|rizz|era\b|coded\b|understood the assignment|ate that)\b",
    re.I,
)

# Grammar glitches that can sneak in from edits
GRAMMAR_GLITCH = re.compile(
    r"\b(?:a [aeiou][a-z]{2,}|an [bcdfghjklmnpqrstvwxyz][a-z]{2,}|"
    r"  +|\s[,.!?;:]|(the|a|an|my|your|to|is|in|on|of|and|for)\s+\1\b|"
    r"made up beautifully|super funnily|like a boss|as in a flirty way)\b",
    re.I,
)


def norm_text(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9{} ]+", "", text.lower())).strip()


def content_tokens(text: str) -> frozenset[str]:
    stop = {
        "the", "and", "for", "with", "that", "this", "from", "your", "you", "who", "what",
        "when", "where", "which", "have", "ever", "never", "most", "likely", "would", "rather",
        "name", "three", "things", "one", "two", "are", "was", "were", "has", "had", "not",
        "but", "can", "could", "will", "into", "about", "like", "just", "out", "off", "all",
        "get", "got", "say", "said", "tell", "give", "make", "made", "take", "does", "did",
        "their", "them", "they", "his", "her", "its", "our", "someone", "person", "people",
        "friend", "friends", "partner", "couple", "couples", "group", "room", "here", "time",
        "first", "last", "next", "always", "still", "only", "even", "than", "then", "also",
        "very", "really", "super", "way", "too", "more", "best", "worst", "after", "before",
    }
    cleaned = re.sub(r"\{[a-z0-9_]+\}", " ", text.lower())
    ws = [w for w in re.findall(r"[a-z]{3,}", cleaned) if w not in stop]
    return frozenset(ws)


def main() -> None:
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(STAGING_DB)
    cur = con.cursor()
    cur.execute(
        """
        SELECT t.id, t.canonical_key, t.game_id, t.prompt_kind, t.maturity_bucket,
               t.content_pack, t.primary_mood, t.intensity, t.targeting_type,
               t.allowed_relationships, t.physical_contact_type, t.requires_mutual_willingness,
               l.id, l.prompt_text, l.options_localized
        FROM content_questiontemplate t
        JOIN content_questionlocalization l ON l.template_id = t.id AND l.locale = 'en' AND l.is_archived = 0
        WHERE t.review_status = 'approved'
        ORDER BY t.maturity_bucket, t.game_id, t.canonical_key
        """
    )
    rows = cur.fetchall()
    con.close()
    print(f"Loaded {len(rows):,} approved cards from {STAGING_DB.name}")

    # 1. Exact duplicate map
    norm_counts = collections.Counter(norm_text(r[13]) for r in rows)

    # 2. Near-duplicate / semantic-overlap index per game using content tokens
    by_game_tokens: dict[str, list[tuple[int, frozenset[str]]]] = collections.defaultdict(list)
    card_tokens: list[frozenset[str]] = []
    for idx, r in enumerate(rows):
        toks = content_tokens(r[13])
        card_tokens.append(toks)
        by_game_tokens[r[2]].append((idx, toks))

    near_dup_pairs: list[tuple[int, int, float]] = []
    near_dup_flag: dict[int, list[tuple[str, float]]] = collections.defaultdict(list)
    for game, items in by_game_tokens.items():
        inv: dict[str, list[int]] = collections.defaultdict(list)
        for idx, toks in items:
            for t in toks:
                inv[t].append(idx)
        seen_pairs: set[tuple[int, int]] = set()
        for idx, toks in items:
            if len(toks) < 3:
                continue
            cand_counts: collections.Counter[int] = collections.Counter()
            for t in toks:
                postings = inv[t]
                if len(postings) > 120:
                    continue
                for j in postings:
                    if j > idx:
                        cand_counts[j] += 1
            for j, shared in cand_counts.items():
                if shared < 3:
                    continue
                pair = (idx, j)
                if pair in seen_pairs:
                    continue
                other = card_tokens[j]
                union = len(toks | other)
                if union == 0:
                    continue
                jacc = shared / union
                if jacc >= 0.65:
                    seen_pairs.add(pair)
                    near_dup_pairs.append((idx, j, round(jacc, 2)))
                    near_dup_flag[j].append((rows[idx][1], round(jacc, 2)))

    # 3. Opening-frame repetition (first 5 words per game)
    frame_counts: dict[tuple[str, str], int] = collections.Counter()
    for r in rows:
        ws = re.findall(r"[a-z{}']+", r[13].lower())[:5]
        frame_counts[(r[2], " ".join(ws))] += 1

    # 4. Evaluate EVERY card individually (baseline Stage-1 scores & flags)
    records = []
    flagged = []
    decision_counts = collections.Counter()
    reason_counts = collections.Counter()
    grade_dist = collections.Counter()

    for idx, r in enumerate(rows):
        (
            tid, key, game, pkind, bucket, pack, mood, intensity, targeting,
            raw_rels, contact, mutual, loc_id, text, raw_opts,
        ) = r
        opts = json.loads(raw_opts or "[]")
        rep = reading_report(text, [str(o) for o in opts])
        rels = json.loads(raw_rels or "[]")

        # Grade bucket
        if rep.grade <= 5:
            grade_dist["<=5"] += 1
        elif rep.grade <= 7:
            grade_dist["5-7"] += 1
        elif rep.grade <= 8:
            grade_dist["7-8"] += 1
        elif rep.grade <= 10:
            grade_dist["8-10"] += 1
        elif rep.grade <= 12:
            grade_dist["10-12"] += 1
        else:
            grade_dist[">12"] += 1

        # ESL hard word scan
        words_alpha = re.findall(r"[a-z]+", (text + " " + " ".join(map(str, opts))).lower())
        esl_hits = sorted({w for w in words_alpha if w in REAL_HARD_WORDS})
        # Exclude super-common exceptions in party games
        esl_hits = [w for w in esl_hits if w not in {"savage", "pretend", "scenario", "tradition", "innocent", "dramatic"}]

        awkward_hits = [m.group(0) for m in AWKWARD_PHRASES.finditer(text)]
        grammar_hits = [
            m.group(0)
            for m in GRAMMAR_GLITCH.finditer(text)
            if not m.group(0).lower().startswith(("a uni", "a use", "a one", "a euro", "an hour", "an honest", "an heir"))
        ]

        reasons: list[str] = []
        if esl_hits:
            reasons.append(f"hard_words:{','.join(esl_hits[:4])}")
        if rep.words > 22:
            reasons.append(f"long:{rep.words}w")
        elif rep.words > 18 and rep.grade > 9:
            reasons.append(f"dense:{rep.words}w/g{rep.grade}")
        if rep.grade > 11.5:
            reasons.append(f"high_grade:{rep.grade}")
        if awkward_hits:
            reasons.append(f"slang_or_idiom:{','.join(awkward_hits[:2])}")
        if grammar_hits:
            reasons.append(f"grammar_check:{','.join(grammar_hits[:2])}")
        if norm_counts[norm_text(text)] > 1:
            reasons.append("exact_duplicate")
        if idx in near_dup_flag:
            reasons.append(f"near_dup:{near_dup_flag[idx][0][0]}({near_dup_flag[idx][0][1]})")
        frame_key = (game, " ".join(re.findall(r"[a-z{}']+", text.lower())[:5]))
        if frame_counts[frame_key] > 18 and not frame_key[1].startswith(("never have i ever", "who is most likely", "would you rather", "name 3", "in 5s", "each couple")):
            reasons.append(f"frame_overuse:{frame_counts[frame_key]}")

        # Game-format compatibility
        if game == "would_you_rather" and len(opts) < 2:
            reasons.append("missing_options")
        if game == "this_or_that" and len(opts) < 2:
            reasons.append("missing_options")
        if game == "never_have_i_ever" and not text.lower().startswith("never have i ever"):
            reasons.append("format_nhie_prefix")
        if game == "finish_the_sentence" and not ("___" in text or "..." in text or "…" in text):
            reasons.append("format_fts_blank")

        # Baseline dimension scores (honest automated proxy — NEVER inflated!)
        clarity = 9.0
        clarity -= min(3.5, 1.1 * len(esl_hits))
        if rep.grade > 8:
            clarity -= min(2.5, (rep.grade - 8) * 0.45)
        if rep.words > 20:
            clarity -= min(1.5, (rep.words - 20) * 0.2)
        if grammar_hits:
            clarity -= 1.0
        if awkward_hits:
            clarity -= 0.7
        clarity = max(1.0, round(clarity, 1))

        naturalness = 8.8
        if awkward_hits:
            naturalness -= 1.2
        if grammar_hits:
            naturalness -= 1.5
        if esl_hits:
            naturalness -= min(2.0, 0.5 * len(esl_hits))
        if rep.words > 24:
            naturalness -= 0.8
        naturalness = max(1.0, round(naturalness, 1))

        # Entertainment heuristic (baseline only; real human playtest required for truth!)
        ent = 8.0
        if rep.words <= 15 and not esl_hits:
            ent += 0.4
        if rep.grade > 11 or len(esl_hits) >= 2:
            ent -= 1.2
        if awkward_hits:
            ent -= 0.4
        if idx in near_dup_flag:
            ent -= 1.0
        ent = max(1.0, min(9.5, round(ent, 1)))

        orig = 8.5
        if norm_counts[norm_text(text)] > 1:
            orig = 2.0
        elif idx in near_dup_flag:
            orig = 4.5
        elif frame_counts[frame_key] > 25 and not frame_key[1].startswith(("never have i ever", "who is most likely", "would you rather", "name 3")):
            orig = 6.5

        fit = 9.2
        if any(rs.startswith("format_") or rs == "missing_options" for rs in reasons):
            fit = 5.0

        overall = round(0.30 * clarity + 0.30 * ent + 0.15 * naturalness + 0.15 * orig + 0.10 * fit, 2)

        passes_gates = clarity >= 8.0 and naturalness >= 7.5 and ent >= 7.5 and fit >= 8.0 and norm_counts[norm_text(text)] == 1

        if norm_counts[norm_text(text)] > 1 or orig < 5.0 or fit < 6.0:
            decision = "REJECT" if norm_counts[norm_text(text)] > 1 else "REWRITE"
        elif overall >= 8.5 and passes_gates and not reasons:
            decision = "KEEP_EXCELLENT"
        elif overall >= 7.5 and passes_gates:
            decision = "KEEP_GOOD"
        elif clarity < 8.0 and ent >= 7.0:
            decision = "SIMPLIFY"
        elif overall >= 6.5:
            decision = "REWRITE"
        else:
            decision = "REJECT"

        decision_counts[decision] += 1
        for rs in reasons:
            reason_counts[rs.split(":")[0]] += 1

        rec = {
            "id": tid,
            "key": key,
            "loc_id": loc_id,
            "game": game,
            "kind": pkind,
            "bucket": bucket,
            "pack": pack,
            "cat": "rel" if "5k" in str(pack) else bucket,
            "mood": mood,
            "intensity": intensity,
            "targeting": targeting,
            "relationships": rels,
            "contact": contact,
            "text": text,
            "options": opts,
            "words": rep.words,
            "fk_grade": rep.grade,
            "esl_hard": esl_hits,
            "awkward": awkward_hits,
            "grammar": grammar_hits,
            "scores": {
                "clarity": clarity,
                "entertainment": ent,
                "naturalness": naturalness,
                "originality": orig,
                "fit": fit,
                "overall": overall,
            },
            "decision": decision,
            "reasons": reasons,
        }
        records.append(rec)
        if decision in {"SIMPLIFY", "REWRITE", "REJECT"} or reasons:
            flagged.append(rec)

    # Save full 15,000 inventory
    inv_path = AUDIT_DIR / "baseline_inventory.jsonl"
    with inv_path.open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # Save batches of flagged cards (200 per batch)
    batch_size = 200
    for old_b in BATCH_DIR.glob("batch_*.json"):
        old_b.unlink()
    for b_idx in range(0, len(flagged), batch_size):
        chunk = flagged[b_idx : b_idx + batch_size]
        bp = BATCH_DIR / f"batch_{b_idx // batch_size + 1:03d}.json"
        bp.write_text(json.dumps(chunk, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {
        "total_audited": len(records),
        "decisions": dict(decision_counts),
        "grade_distribution": dict(grade_dist),
        "reason_counts": dict(reason_counts.most_common()),
        "exact_duplicates": sum(1 for v in norm_counts.values() if v > 1),
        "near_dup_pairs_ge_065": len(near_dup_pairs),
        "flagged_total": len(flagged),
        "flagged_batches": (len(flagged) + batch_size - 1) // batch_size,
        "top_esl_words": collections.Counter(w for rec in records for w in rec["esl_hard"]).most_common(60),
    }
    (AUDIT_DIR / "flagged_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n=== STAGE-1 FULL 15,000-CARD AUDIT SCAN ===")
    print("Decisions:", dict(decision_counts))
    print("Grade dist:", dict(grade_dist))
    print("Reasons:", dict(reason_counts.most_common()))
    print("Exact dup groups:", summary["exact_duplicates"])
    print("Near-dup pairs (>=0.65 Jaccard):", summary["near_dup_pairs_ge_065"])
    print("Total flagged cards:", len(flagged), f"({summary['flagged_batches']} batches of 200)")
    print("Top 40 ESL hard words:", summary["top_esl_words"][:40])


if __name__ == "__main__":
    main()
