"""Supplement an unconsumed lexical precursor with the complete dispatch envelope."""
import sys
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=R.parents[5]
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter as s
n=int(sys.argv[1]);end=int(sys.argv[2]) if len(sys.argv)>2 else min(n+4,700);s.require(601<=n<=end<=700 and end-n<5,'invalid bounded batch');job=f'LEX-{n}-{end}-v2';p=R/'packets'/f'{job}.json';pack=s.read(p)
pack.update({'schema_version':'starter objective interface at d9ee1b4167850a3ccab9809d8e53cb36379cc7dd','prompt_version':'starter-lexical-v2.3','asset_allocations':'None: lexical-only job. Asset IDs are reserved centrally and assigned in a subsequent author packet.','exact_task':'Select one supported narrow contemporary objective and essential usage constraints per assigned entry. Preserve additional candidates as outstanding scope. No automatic first-gloss selection. Include authoring_constraints with the meaningful distinction a receptive question should test and likely answer-shortcut risks; include a four-situation family plan for introduction, shared receptive, speaking and writing contexts, with pairwise reasoning that they are materially distinct beyond names/colors/locations. These are lexical/pedagogical planning constraints, not lesson assets or allocated new IDs. Output each objective without review and a stable handoff with hashes, actual provenance/timing and unresolved issues.','precursor_packet':str(p.relative_to(ROOT))})
dest=R/'packets'/f'READY-{job}.json';s.save(dest,pack);print(str(dest.relative_to(ROOT)))
