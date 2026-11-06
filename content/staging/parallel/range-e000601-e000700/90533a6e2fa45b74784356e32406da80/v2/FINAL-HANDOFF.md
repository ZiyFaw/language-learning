# Paused starter production: first 50 entries

Original assignment: **e000601–e000700**, exactly 100 stable entry IDs. This round processed **e000601–e000650** at the user's requested pause boundary. No production began for e000651–e000700. All 50 current packs contain the five required starter records for one supported objective; listening/reading share a family. This is staged written content, with whole-entry sense/construction inventories unresolved.

Execution pin: `d9ee1b4167850a3ccab9809d8e53cb36379cc7dd`; execution release `mandarin-starter-20261106-v2`; profile `mandarin-starter-1.0.1`; author template `starter-five-v2`. Allocation/claim release intentionally remains `mandarin-starter-20261106-v1`.

Branch: `content/mandarin-starter-v2-e000601-e000700-90533a6e`. Draft PR: https://github.com/ZiyFaw/language-learning/pull/68 . The final pushed commit is recorded in the PR and external publication receipt; a commit cannot contain its own hash. Latest prior durable content checkpoint: `9f73d24042efee9fca5df9eba171024563875465`. Final publication receipt path: `/workspace/starter-90533a6e-publication-ledger.json`.

Exact delivery: `content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/delivery-final-050/delivery.json`  
SHA-256: `512a9c0a03197a805ad8c0f8af3eaa81072844b4112da1f7af5288ca129a0e04`

## Counts and review coverage

- Starter-complete: **0/100** under the unchanged release gate.
- Partial/paused packs: **47**; blocked/deferred: **3**; not started: **50**. These categories reconcile to 100.
- Current authored records: **250**, all **250 mechanically valid**, in 50 complete five-record drafts. No missing record within those 50 packs.
- Retained contracted predecessor revisions: **75**; total authored asset revisions including predecessors: **325**. Unselected author drafts are preserved but excluded from these contracted-revision totals.
- Current records actually independently audited: **215**. Conservative current passing coverage: **200 records / 40 packs**. Released historical passing-coverage metric: **205 records**; it also counts618's passing recheck despite its retained earlier blocking report.
- Unique audited revisions including predecessors: **290**; actual recorded review decisions: **315**. Repeated reviews are not extra assets.
- All 50 objectives screened: 5 original screens preserved byte-for-byte, 45 newly screened. Full independent bank approval 0; human approval 0; audio 0. Initial-primary readiness false; full-reserve readiness false; publication/mastery/full-inventory readiness false.
- Resumed run started `2026-11-06T06:22:39Z`. Measured elapsed at this handoff: **367.8 minutes**. The 90-minute planning target was missed; it was not a stop instruction.

## Unresolved work

Required audits lacking passing evidence: e000606, e000607.606共 and607别人 exhausted their one formal repair and remain quarantined; no further first-pass repair is authorized.618解释 has a preserved same-revision blocking report, a bound Astra adjudication rejecting that block, and a fresh passing recheck. The unchanged released interface still quarantines that revision; central report-precedence work is required. The operational ledger marks618 blocked on that dependency, without treating the semantic decision as unresolved. Released quarantine IDs: e000606, e000607, e000618.

Unsampled current packs retain pending independent review: e000617, e000625, e000628, e000637, e000641, e000647, e000650. Remaining unstarted IDs: e000651–e000700. All 100 whole-entry inventories remain unresolved; known additional senses/constructions/readings are preserved as outstanding scope.

The fixed audit seed is `starter-601-700-90533a6e-20261106`. Every required available sample and flagged case was reviewed, with blind answers sealed before reveal. Base sample IDs unavailable at this pause remain explicit in report.json, with the released deterministic replacement/author-coverage selections unchanged. Any current required failures remain in the denominator. All source attempts, original reports, amended reports and one bounded repair histories are retained.645's one formal repair was at objective planning; its later five records passed their scoped audit.

Prioritized follow-up is in [improvement-queue.json](improvement-queue.json): exhausted failures, central report precedence, pending independent reviews, annotation/editorial findings, missing remaining packs, and whole-entry scope expansion. Run-local author prompt improvements reached v2.12; consumed jobs/objective hashes/reviews were never rewritten. Shared release controls, validators and canonical aggregates are unchanged.

## Ownership and provenance

Ownership local state: **released**. Public final ownership receipt: `{"state": "delivered", "status": "released", "commit": "ec2fd176d4d3d9e146718694e10f88442ce66c66", "parent": "da3f940e0c106b3382e7bb73325fe15441c38c74", "delivery_binding_commit": "da3f940e0c106b3382e7bb73325fe15441c38c74", "manifest_sha256": "512a9c0a03197a805ad8c0f8af3eaa81072844b4112da1f7af5288ca129a0e04", "durable_delivery_commit": "9f73d24042efee9fca5df9eba171024563875465", "verified_at": "2026-11-06T12:30:27.631144+00:00", "exact_scope": 100, "private_token_verified": true, "other_claims_preserved": true}`. Exact final manifest binding must be verified from that receipt and the ownership ref. All 131 worker jobs are reconciled; active leases 0 and active workers 0. No unattended work continues. Private identity remains outside Git at `/tmp/starter-601-700-identity.json`.

Requested lead: gpt-6-astra/high; actual lead model unavailable. Routine author route: gpt-6.1-sol/medium; lexical/repair and fresh independent reviewer routes: gpt-6.1-sol/high; disputed decision route: gpt-6-astra/high. Actual identities are null where not exposed; requested models are not represented as actual-model proof. All workers received bounded packets and fork_turns=none, with no child workers. Deterministic code handled counts/hashes/offsets/reconciliation. Runtime plan used at most 2 authors and 2 reviewers, maximum 5 active entries, within user authorization and the actual tool ceiling. Cost/token totals unavailable.

Repository private visibility and draft status were rechecked. PR65 remains `01d2abe8ebe618dc3f011c5be2ab92e1594d827c`; PR67 remains `afed3fefea5321bdbc587b8e88bb44a6dedc388e`. All 33 original preparation files and five migration objectives remain byte-identical. Initial released tests passed 50 tests plus 9 focused direction-test executions (not an asserted 59 unique tests); release verification, objective migration and final delivery checks pass.

## Restart

Production is paused by user instruction. Do not restart workers or reclaim ownership until the user resumes the assignment. Read-only checks in the existing isolated checkout:

```sh
cd /workspace/mandarin-starter-v2-d9ee1b41
python content/production/starter/verify_release.py
python content/production/starter/verify_objective_migration.py --directory content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/objectives/frozen
python content/production/starter/starter.py delivery content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/delivery-final-050
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/status.py
```

On a new machine, clone the draft branch, verify the final PR head commit, preserve the immutable release pin, then run the same relative validation commands. If the private identity is unavailable, follow the release README identity procedure and preserve prior-run evidence; never copy a token into Git or guess ownership.

After explicit resume, inspect the fresh snapshot and verify the allocation is released and uncontested before executing the released claim commands below. Inspect the fresh claimed snapshot and verify this run, exact100-ID scope and token before transitioning to working. A stale SHA or competing owner requires fresh inspection, never force/recovery by elapsed time.

```sh
python content/production/parallel/claims.py --repo . snapshot > /tmp/starter-resume-snapshot.json
STARTER_OWNERSHIP_SHA="$(python -c 'import json; print(json.load(open("/tmp/starter-resume-snapshot.json"))["sha"])')"
python content/production/parallel/claims.py --repo . update claim \
  --expected-sha "$STARTER_OWNERSHIP_SHA" \
  --release-id mandarin-starter-20261106-v1 \
  --run-id 90533a6e2fa45b74784356e32406da80 \
  --token-file /tmp/starter-601-700-identity.json \
  --assignments content/production/starter/assignments.json \
  --assignment-id range-e000601-e000700
python content/production/parallel/claims.py --repo . snapshot > /tmp/starter-resume-claimed.json
STARTER_CLAIM_SHA="$(python -c 'import json; print(json.load(open("/tmp/starter-resume-claimed.json"))["sha"])')"
python content/production/parallel/claims.py --repo . update transition \
  --expected-sha "$STARTER_CLAIM_SHA" \
  --release-id mandarin-starter-20261106-v1 \
  --run-id 90533a6e2fa45b74784356e32406da80 \
  --token-file /tmp/starter-601-700-identity.json \
  --assignment-id range-e000601-e000700 \
  --expected-state claimed --target-state working
python content/production/parallel/claims.py --repo . snapshot
```

If shell transport is unavailable, use the README's claim_bridge.py plus GitHub connector CAS procedure with a fresh exact snapshot. A prepared candidate is not ownership. Record each successful claim/transition readback before any authoring. Start a new elapsed-time segment, clear the paused timer only as part of that recorded resume, and preserve this round's measured duration. Reconcile current branch head/publication receipt before future checkpoint commits. Create new jobs for651–700 under pinned starter-five-v2; never replay consumed jobs. Quarantined606/607 require a separately authorized later editorial pass, and618 requires the central interface resolution. No merge, canonical integration, publication, audio, visibility change or shared-contract change is authorized.

## Assigned ID/form mapping

| Entry ID | Actual form | Operational category |
|---|---|---|
| e000601 | 联系 | in_progress |
| e000602 | 警察 | in_progress |
| e000603 | 记录 | in_progress |
| e000604 | 不仅 | in_progress |
| e000605 | 人物 | in_progress |
| e000606 | 共 | blocked_or_deferred |
| e000607 | 别人 | blocked_or_deferred |
| e000608 | 后来 | in_progress |
| e000609 | 女性 | in_progress |
| e000610 | 意见 | in_progress |
| e000611 | 执行 | in_progress |
| e000612 | 最高 | in_progress |
| e000613 | 机关 | in_progress |
| e000614 | 水 | in_progress |
| e000615 | 生 | in_progress |
| e000616 | 用户 | in_progress |
| e000617 | 确定 | in_progress |
| e000618 | 解释 | blocked_or_deferred |
| e000619 | 中央 | in_progress |
| e000620 | 以前 | in_progress |
| e000621 | 俄罗斯 | in_progress |
| e000622 | 先生 | in_progress |
| e000623 | 关注 | in_progress |
| e000624 | 分别 | in_progress |
| e000625 | 区域 | in_progress |
| e000626 | 工程 | in_progress |
| e000627 | 父亲 | in_progress |
| e000628 | 理论 | in_progress |
| e000629 | 简单 | in_progress |
| e000630 | 结构 | in_progress |
| e000631 | 综合 | in_progress |
| e000632 | 老师 | in_progress |
| e000633 | 讨论 | in_progress |
| e000634 | 证明 | in_progress |
| e000635 | 采用 | in_progress |
| e000636 | 不到 | in_progress |
| e000637 | 儿子 | in_progress |
| e000638 | 全部 | in_progress |
| e000639 | 公开 | in_progress |
| e000640 | 发表 | in_progress |
| e000641 | 宣布 | in_progress |
| e000642 | 当地 | in_progress |
| e000643 | 最近 | in_progress |
| e000644 | 派 | in_progress |
| e000645 | 社区 | in_progress |
| e000646 | 自然 | in_progress |
| e000647 | 那里 | in_progress |
| e000648 | 今年 | in_progress |
| e000649 | 介绍 | in_progress |
| e000650 | 以为 | in_progress |
| e000651 | 功能 | not_started |
| e000652 | 坚持 | not_started |
| e000653 | 学院 | not_started |
| e000654 | 意思 | not_started |
| e000655 | 找到 | not_started |
| e000656 | 提高 | not_started |
| e000657 | 搞 | not_started |
| e000658 | 范围 | not_started |
| e000659 | 车 | not_started |
| e000660 | 例如 | not_started |
| e000661 | 共同 | not_started |
| e000662 | 农业 | not_started |
| e000663 | 力量 | not_started |
| e000664 | 原 | not_started |
| e000665 | 取得 | not_started |
| e000666 | 同样 | not_started |
| e000667 | 土地 | not_started |
| e000668 | 实施 | not_started |
| e000669 | 手 | not_started |
| e000670 | 旅游 | not_started |
| e000671 | 正式 | not_started |
| e000672 | 民族 | not_started |
| e000673 | 类 | not_started |
| e000674 | 级 | not_started |
| e000675 | 组成 | not_started |
| e000676 | 些 | not_started |
| e000677 | 保证 | not_started |
| e000678 | 健康 | not_started |
| e000679 | 场 | not_started |
| e000680 | 大量 | not_started |
| e000681 | 实际 | not_started |
| e000682 | 容易 | not_started |
| e000683 | 开放 | not_started |
| e000684 | 持续 | not_started |
| e000685 | 权力 | not_started |
| e000686 | 永远 | not_started |
| e000687 | 消息 | not_started |
| e000688 | 然而 | not_started |
| e000689 | 电视 | not_started |
| e000690 | 看看 | not_started |
| e000691 | 精神 | not_started |
| e000692 | 考虑 | not_started |
| e000693 | 重点 | not_started |
| e000694 | 位于 | not_started |
| e000695 | 免费 | not_started |
| e000696 | 印度 | not_started |
| e000697 | 变成 | not_started |
| e000698 | 另外 | not_started |
| e000699 | 型 | not_started |
| e000700 | 声音 | not_started |
