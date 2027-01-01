# I Walk You Through

Sable, a small vector snake with a crescent-moon badge, opens from the circular
button at the bottom of lesson screens (also available in ordinary practice).
Sable speaks in text bubbles, with reactions, hints and encouragement. There is
no network service, generated chat, speech recording or text-to-speech.

The guide is a fixed **460 × 440 child panel inside the app**, anchored just
above/beside Sable. It is not a native window, has no title bar or drag/resize
handle, and stays inside the app when it resizes. Choose a question from the
dropdown or use Next question. Close, Escape or an outside click dismisses the
panel without losing question progress or the underlying lesson/editor position.
Opening Sable again resumes the saved question.

## Ten predefined questions

Every bundled exercise has a frozen ten-question catalog in its course's
`guides.json`: 241 guides, 2,410 questions. Questions open in order; previously
opened answers can be revisited. The first is a small hint, later ones reveal
the contract, relevant lesson concept, plan, checks, partial worked source and
pitfalls, and the tenth shows the full authored reference solution.

The desktop only reads these files. `packaging/author_walkthroughs.py` is an
offline **authoring** tool that freezes existing authored lesson hints, theory,
tests, mistakes and worked source into the catalogs. It is not imported by the
running guide. Edit catalogs to further customize individual questions. A
content signature prevents an edited exercise from receiving a stale guide;
custom packs without a valid matching catalog simply have the button disabled.

## Make Sure You Got It

Finishing question ten opens a separate independent-redo editor, initially
containing the exercise's starter, not the worked answer or ordinary draft.
The ten-question walkthrough, solution reveal, example preview, lesson reading
and export are unavailable in this mode. Sable remains clickable, but opens only
**five predefined hints**: small nudge, structural focus, concrete approach,
example/pitfall, then the most direct hint. The fifth uses the lesson's strongest
hint and explanation, not the full worked-source viewer.

Hints unlock in order and can be revisited. All five apply to the entire redo
session, not five fresh hints per attempt: closing the panel, failing a check or
restarting the app does not reset them. Revealing hints does not spend a graded
attempt or overwrite the editor. The same exercise checker accepts any valid
solution; matching the reference source text is **not** required.

The learner has ten graded attempts. Structure failures, output mismatches,
compile/runtime errors, timeouts and output-limit failures use an attempt.
Missing toolchains, explicit cancellation and internal check failures do not.
Reservations prevent duplicate runs/callbacks from spending extra attempts.
Only a result actually graded in the current process is committed; reopening
after an interrupted/ungraded run refunds that reservation, not earlier failures.

Feedback identifies failed structural requirements, the failed test's input or
behavioral assertions, output differences and relevant lesson pitfalls. Compiler
or runtime source lines are highlighted when a reliable learner-file location
exists. **Arbitrary logic mistakes cannot always be assigned to an exact line.**
Sable explicitly says when no reliable source line is available rather than
inventing one or treating an assertion-harness line as the learner's source.

Passing independently unlocks ordinary completion/XP once. Walking through the
solution alone never awards completion. Existing completion, stars and XP are
never erased by using or failing a guide.

## After ten failures

The guide and normal completion route remain locked across navigation/restarts.
The lesson opens with the recovery notice and the last failure's evidence.
The learner must scroll through the lesson and examples to the bottom, explicitly
acknowledge the re-read, and start a fresh rebuild from the starter.

This recovery practice has no cap, and no hints or walkthrough. When it passes,
ordinary completion can be credited and the guide becomes available again.
Starting a new guide at that point creates a new ten-question/ten-attempt session.
The app can enforce this workflow, not verify what someone has mentally read or
prevent external notes/pasting; local learning state is not an anti-cheat system.

## Isolation and persistence

- Original drafts and hint counters are not overwritten. Guide question position,
  redo drafts, attempts and recovery phase use an additive `walkthroughs` table;
  the five redo hints use `walkthrough_hints`.
- The existing database version remains 2; old lesson rows and the seven-course
  prestige gate are unchanged.
- Mastery and weekly challenge editors do not expose this guide. A pending
  independent redo cannot be bypassed by opening that lesson in Mastery.
- Jobs record guide outcomes even when their submitting page has been left.
- The snake and bubbles support both themes, keyboard focus, accessible names,
  and reduced motion.
