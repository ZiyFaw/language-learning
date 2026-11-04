# Product acceptance checklist

Source: product v1.1 §18. Engineering tests do not substitute for device, human-language or pilot evidence. Every row starts unverified.

|ID|Requirement|Acceptance|Evidence|State|
|---|---|---|---|---|
|A01|Frequency progression|Eligible new entries follow the pinned ordering; a manually added rare word does not move the frequency frontier|Pending|Remaining|
|A02|HSK mapping|One entry can carry separate editions and explicit unmapped status without changing its identity|Pending|Remaining|
|A03|Multiple meanings|Failing one sense does not erase another sense’s evidence or mark every meaning mastered|Pending|Remaining|
|A04|Introduction|Viewing the card creates exposure but no successful review|Pending|Remaining|
|A05|Listening|Three valid clips and nine answers are required for default module completion|Pending|Remaining|
|A06|Reading|Questions depend on passage meaning, including the target sense|Pending|Remaining|
|A07|Flag cancellation|Cancel before assistance opens preserves the current item|Pending|Remaining|
|A08|Flag confirmation|Reveal is durable; leaving with zero selections still replaces the item|Pending|Remaining|
|A09|Submitted results|Flagging after feedback cannot erase previously committed scores|Pending|Remaining|
|A10|Replacement exhaustion|No available replacement leaves a pending activity, never a fabricated pass|Pending|Remaining|
|A11|Chinese selection|Ambiguous segmentation and multiword spans can be corrected and saved without corrupt offsets|Pending|Remaining|
|A12|Queue deduplication|Repeated selection does not create duplicate learning entries|Pending|Remaining|
|A13|Speaking success|Three independent correct uses trigger exactly one closing transition|Pending|Remaining|
|A14|Speaking correction|A corrected opportunity remains failed; repeating the supplied answer does not increment success|Pending|Remaining|
|A15|Speaking early exit|Two successes followed by ending cannot produce 100% or goal completion|Pending|Remaining|
|A16|Technical interruption|A crash, network loss, or uncertain recognition cannot create a learner failure|Pending|Remaining|
|A17|Writing rubric|Scores are restricted to two dimensions and three values; feedback evidence matches the submission|Pending|Remaining|
|A18|Score boundaries|Below 50, exactly 50, exactly 70, above 70, and exact 100 each enter the specified branch|Pending|Remaining|
|A19|Precision|A displayed rounded 100 does not qualify as exact mastery|Pending|Remaining|
|A20|Partial work|A missing required module blocks the scoped score; a disabled module outside the cycle snapshot does not|Pending|Remaining|
|A21|Maintenance|Passive supporting exposure does not advance assessed mastery|Pending|Remaining|
|A22|Relearning|Explicitly unknown mastered vocabulary reopens the affected learning objective|Pending|Remaining|
|A23|Free practice|Casual conversation does not automatically grant formal mastery|Pending|Remaining|
|A24|Retry safety|Duplicate API calls, turns, and worker jobs produce one canonical learning effect|Pending|Remaining|
|A25|Offline sync|Work survives restart and reconnect; conflicting devices cannot double-count a review|Pending|Remaining|
|A26|Content revisions|Historical attempts retain the correct text, answer key, and rubric version|Pending|Remaining|
|A27|Model regression|Provider or prompt changes pass held-out evaluation before deployment|Pending|Remaining|
|A28|Privacy|Export and deletion reach all retained data locations; logs omit raw submissions|Pending|Remaining|
|A29|Accessibility|Critical flows work with large text and VoiceOver, including selection alternatives|Pending|Remaining|
|A30|Module settings|Independent toggles persist across devices; all four are enabled initially|Pending|Remaining|
|A31|Module combinations|All 15 nonempty subsets preserve the fixed skill order and average only selected modules|Pending|Remaining|
|A32|No modules enabled|Structured practice and its reminders pause; no cycle or score is created; free conversation remains available|Pending|Remaining|
|A33|Preference changes|New work uses current settings; existing cycles retain their required set and history, including failed results|Pending|Remaining|
|A34|Reactivation and mastery|Due history survives disabling; reactivation respects workload limits; a subset cannot claim all-four-skill mastery|Pending|Remaining|
|A35|Recovery|A backup restores successfully and the team can recover a failed assessment queue|Pending|Remaining|
