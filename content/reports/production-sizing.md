# Production sizing before bulk authoring

Scope: 3,000 entries, common-sense inventory not yet adjudicated. Counts are minimums, not completion claims. For entry i with S_i taught senses, each receptive modality requires max(12,5*S_i) assessed associations. Introductions require sum(S_i); speaking and writing each require 3*sum(S_i).

One-sense lower bound: 36,000 listening + 36,000 reading + 9,000 speaking + 9,000 writing + 3,000 introductions = 93,000 assets. Receptive assets alone require 216,000 questions, each in two languages. Reusable collection adds 33 records (12 topics, 8 feedback templates, 4 correction guides, 9 rubric examples). Two senses per entry implies 114,000 assets; three implies 153,000. These scenarios do not estimate the real sense count.

At assumed 8–20 KB per receptive JSON record, receptive records alone occupy 576 MB–1.44 GB uncompressed; at 3–10 KB per productive/introduction record, another 63–210 MB. This is a planning assumption; replace with measured batch sizes. Audio excluded. Large full-corpus exports belong in a private artifact store; this initial small checkpoint can be committed as text. No store was provisioned or paid service started.

At an assumed 1,500–3,500 output tokens per receptive asset, generation alone requires 108–252 million tokens before lexical research, productive material, review and repairs. This is a workload estimate, not authorized API spending. No paid generation API credential is configured. Current production uses the session's agents only. Do not replace semantic authoring with word-substitution templates to fill numerical quotas.

At 3–8 minutes editorial review per receptive asset, complete human review of the minimum receptive inventory is 3,600–9,600 reviewer-hours, excluding lexical and productive work. These are planning assumptions, not measured throughput. Independent model review and human approval have separate budgets and statuses.

Batch processing: freeze lexical evidence and sense decisions, allocate explicit IDs, author, mechanically validate, independent model review, repair, revalidate, integrate drafts, update remaining inventory. Checkpoint if session output/context limits prevent finishing all batches; no unattended continuation or completion is implied.
