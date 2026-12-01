# Record templates

Contents: [Case record](#case-file-emd-case-idmd) · [Player progress](#player-file-emd-player-progress-threadidmd)

Populate these with concise case data. Keep every canonical header field; remove irrelevant optional body fields. Shared header values describe only the player-visible current scene and pending action. Use prepared, active, paused, stopped or completed for status. Use an explicit no-clock description when time is not tracked and None when no action is pending. Do not copy skill instructions into either record. Stable IDs can be simple local identifiers; avoid identifying the player personally.

## Case file: EMD-Case-[ID].md

```markdown
# Case [ID] — Spoilers

Generated fictional game record. Contains undiscovered events and evidence.

- Record format: 2
- Skill version: 0.2.1
- Thread ID:
- Case ID:
- Branch: main
- Checkpoint: 0
- Last completed event: E000
- Status: prepared
- Scene: Opening prepared
- Fictional time: Not clocked
- Pending action: Await first move
- Player record identity:
- Preferences: level, intensity, play options, topic limits

## Fixed baseline

### Event or situation
[What happened, chronology, or established dilemma context.]

### People and knowledge
| ID | Role | Knows or believes | Relevant motivation and disclosure limits |
|---|---|---|---|

### Evidence
| ID | Literal content and source | Limits | Access routes | Hidden relevance |
|---|---|---|---|---|

### Fair resolution
[Discoverable explanation and sufficient evidence; or viable dilemma paths,
their costs and remaining uncertainty. No mandatory moral verdict.]

## Current state
- Established clocks and action costs, if any:
- Player role and access:
- Discoveries: clue IDs and the events at which they were revealed
- Player's stated theories and confidence:
- Decisions and commitments:
- Character knowledge changes:

## Consequences
| ID | Originating action | Causal reason | Trigger | Status and observed effect |
|---|---|---|---|---|

## Event ledger
| Event | Branch | Observation, report or action | Source | Change to state |
|---|---|---|---|---|
| E000 | main | Opening prepared | Case baseline | Await first move |

## Amendments and alternative branches
[Correction or branch ID, reason, parent event, effect on fair options.]

## Closure
[Outcome, unresolved facts, revealed explanation and visible debrief summary.]
```

## Player file: EMD-Player-Progress-[ThreadID].md

```markdown
# My Mysteries and Dilemmas progress

A readable, editable summary of play within this conversational thread.
Observations describe these games, not intelligence or personality.

- Record format: 2
- Thread ID:
- Current case ID:
- Current branch: main
- Current case checkpoint: 0
- Last completed event: E000
- Status: prepared
- Scene: Opening prepared
- Fictional time: Not clocked
- Pending action: Await first move

## Preferences and interests
[Player choices; no inferred personal profile.]

## Current case
- Known people:
- Discovered observations and reports, with sources:
- My theories and revisions:
- Decisions and observed consequences:
- Open questions already raised:

## Completed cases
| Case | Outcome already revealed | Specific reasoning example | Feedback and my reflection |
|---|---|---|---|

## Progress supported by play
| Observation | Case/event examples | Limits or counterexamples | My correction or reflection |
|---|---|---|---|

## Possible next practice
[Optional focus or interest, identifying whether chosen by player or suggested.]
```
