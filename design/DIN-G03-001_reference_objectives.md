# DIN-G03-001 | First three reference objectives (behavior reference only)

Task ID: DIN-G03-001 (root `TASKS.md`, milestone DIN-G03)
Status: `IMPLEMENTED_PARTIAL` (documentation deliverable only; the TASKS.md row stays `[ ]`)
Owner approval: required for every Dino Islands creative choice in this note; each one is marked "proposal pending owner approval". Level feel, length and pace are owner-reviewed later in DIN-G03-008
Gate: Unity 6.6 smoke/regression, Level Factory schema match and level authoring stay BLOCKED by ENG-M24, LFX-M14 and VUF-M11 independent PASS
Author: Dino Islands Claude specialist, 2026-12-14. Source base: `Sekiph82/Dino_Islands` `ecb095a`.

## 1. Purpose and rules

The TASKS.md "Dependency and release gates" section says the first three early-level intents are
inspired by Daltonbr/Match3 and must be created independently on our shared Engine. This note
records what the three reference levels teach, in neutral terms, so DIN-G03-002..005 can later be
authored in the Level Factory without reopening the reference project.

- Nothing from the reference project is imported: no C# source, no `.unity` scenes, no prefabs,
  sprites, fonts or audio. This note holds only short factual parameters (board size, budget,
  score thresholds, blocker count) and plain-language descriptions.
- Blocker placement is described qualitatively. No coordinates or exact layouts are reproduced.
  Our levels get their own layouts, authored in Level Factory and validated by the Engine solver.
- Mechanics come from the shared Engine only (TASKS.md: no second match algorithm, custom gravity
  or special-combination solver). This note proposes no rule.

## 2. Reference identification and rights

| Field | Value |
| --- | --- |
| Repository | `github.com/daltonbr/Match3` (read through the GitHub API, no clone, nothing saved into this repo) |
| Commit inspected | `026af1f6663e8656e8d12616d4d5873c8a308aa0` (default branch `main`, read 2026-12-14) |
| Files read | `Assets/Scenes/Level01.unity`, `Level02.unity`, `Level03.unity` (level component values only); `Assets/Scripts/LevelMoves.cs`, `LevelObstacles.cs`, `LevelTimer.cs`, `LevelType.cs`, `PieceType.cs`, `ColorType.cs` and `GameGrid.cs` (only to interpret those values); colour list on `Assets/Prefabs/NormalPiecePrefab.prefab` |
| Licence observed | The repository root now has an MIT `LICENSE`, added in upstream commit `6cd00f6` on 2026-11-22 |
| Our licence position | **Unchanged: behavior reference only.** Dino Islands `TASKS.md` (written before that file appeared) says the repo "does not currently establish permission for code/asset reuse", and that note is kept as written. Whether the MIT grant changes anything is an **open owner decision** (see section 7). This note does not rely on the MIT licence |

## 3. What each reference level teaches

All three levels use six piece colours (the shared normal-piece prefab lists six; no scene changes
that). Values below were read from the three scene files at the inspected commit.

<!-- REFERENCE-TABLE:BEGIN -->
| Level | Kind | Board (w x h) | Colours | Limit | Win condition | 1/2/3-star score | Pre-placed blockers |
|---|---|---|---|---|---|---|---|
| Level01 | Moves | 6x7 | 6 | 14 moves | score >= 15000 when moves run out | 15000/18000/21000 | 0 |
| Level02 | Obstacle | 9x9 | 6 | 15 moves | clear every blocker before moves run out | 10000/20000/30000 | 9 |
| Level03 | Timer | 8x8 | 6 | 90 seconds | score >= 50000 when time runs out | 50000/60000/75000 | 0 |
<!-- REFERENCE-TABLE:END -->

Plain-language lessons (our own analysis, not upstream text):

1. **Level01: swap, 3-in-a-row, cascades, one number goal.** Small board, random fill, no
   blockers. The only goal is a score target equal to the 1-star threshold, which is abstract for
   young players and gives no visible progress object.
2. **Level02: first blocker, visible "blockers left" goal.** Nine fixed blockers sit in staggered
   rows across the middle of the board, mostly beside open cells. A blocker breaks when a match
   clears an orthogonally adjacent cell. The counter is concrete and visible. Winning early pays a
   fixed score bonus per unused move.
3. **Level03: time pressure.** The same score idea as Level01 on a larger board under a 90-second
   clock. No new piece or blocker is introduced.

Shared mechanics in all three, as observed: a 4-match makes a row or column clearer (direction
follows the swap axis; for a cascade-made 4-match the upstream code makes an unseeded random
call); a 5+-match makes a colour clearer, which removes every piece of the colour it is swapped
with. Specials exist in all three levels but are never explicitly taught.

## 4. Translation into Dino Islands first-four-level intents

TASKS.md already fixes our teaching order for DIN-G03-002..005. It differs from the reference order
on purpose. The product thesis names families and child audiences and asks to avoid frightening
imagery; DIN-G12-011 keeps pressured modes off for children. No new task IDs are created here.

| Our level | Row | Teaching goal (from TASKS.md) | Reference idea reused (inspiration only) | Deliberate difference |
| --- | --- | --- | --- | --- |
| L1 | DIN-G03-002 | Guided 3-match swap, hand/pointer, valid move list | Ref Level01: small board, no blockers, one goal | Visible collect-type goal instead of a score-only target; guided first swap; controlled opening instead of random fill |
| L2 | DIN-G03-003 | 4-match and line special, controlled starting layout | Shared 4-match rule (never taught upstream) | Opening layout guarantees a 4-match early; special direction comes from the Engine, never from an unseeded random call |
| L3 | DIN-G03-004 | 5-match, colour special or second goal, appropriate pacing | Ref Level03 "same goal, bigger board" step | **No countdown clock.** Moves-limited; timed play is an optional mode that stays OFF (DIN-G12-011) |
| L4 | DIN-G03-005 | Title-specific obstacle or rescue/restoration objective | Ref Level02: blocker broken by adjacent matches, visible counter | Themed obstacle or rescue goal mapped to an existing Engine capability (DIN-G06-001); our own layout |

<!-- DINO-PROPOSALS:BEGIN -->
Dino Islands creative proposals (none of these is decided):

- **L1 setting:** the first four levels sit in the first proposed world, "Jurassic Jungle", taken from the TASKS.md product thesis world list (proposal pending owner approval; world plan is DIN-G04-001).
- **L1 goal object:** collect a number of one piece type, shown as leaves gathered for a nest (proposal pending owner approval; piece set is DIN-G01-009).
- **L2 framing:** the line special is shown as a rolling-stone streak across a row or column, with presentation only and no rule change (proposal pending owner approval; special skins are DIN-G01-003).
- **L3 framing:** a second goal is preferred over a hard colour-special setup if Factory testing shows the 5-match is too hard to arrange, presented as hatching a friendly egg on completion (proposal pending owner approval; egg hatching stays a story/reward visual, never paid chance loot).
- **L4 obstacle option A:** first themed blocker is "fossil rock", broken by adjacent matches with a visible "rocks left" counter, a candidate from the product thesis obstacle list (proposal pending owner approval; obstacle set is DIN-G01-010).
- **L4 objective option B:** a rescue/restoration goal where eggs are brought down to the bottom row to be returned to a nest, if the Engine rescue goal fits (proposal pending owner approval; mapping NOT_VERIFIED, see section 5).
<!-- DINO-PROPOSALS:END -->

Shared constraints for all four: identical Engine rules for match, gravity, specials and scoring
across the five games; no ads, IAP prompts, tracking or forced monetization in the FTUE; reduced
motion and audio-off must not change outcomes; at most two booster recommendations after repeated
losses (DIN-G03-009). Final move counts, goal counts and star thresholds come from Factory
authoring and solver runs (DIN-G03-006/007). No numbers are proposed here, so nobody treats
unsolved values as approved, and no reference numbers are carried over.

## 5. Candidate Engine mapping (not frozen)

Observed on `Sekiph82/MATCH3_ENGINE` `origin/main` `c1c6118` (2026-12-14), file
`Packages/com.match3.engine/Runtime/GoalScoreContracts.cs` and `GoalProgressContracts.cs`.
The Engine contract is **not frozen** until ENG-M24 independent PASS and the pin in DIN-G00-002,
so every row is NOT_VERIFIED.

<!-- ENGINE-MAPPING:BEGIN -->
| Reference concept | Candidate shared Engine concept | Status |
| --- | --- | --- |
| Score-target win (Level01, Level03) | Score drives stars only; win through a goal such as `GoalKind.CollectPiece` | NOT_VERIFIED |
| Clear every blocker (Level02) | `GoalKind.ClearObstacle` plus an Engine obstacle capability ID | NOT_VERIFIED |
| L4 option B rescue goal | `GoalKind.RescueDrop` | NOT_VERIFIED |
| Unused-move score bonus (Level02) | Post-win leftover-move conversion option (`PostWinPolicy`) | NOT_VERIFIED; enabling it is a DIN-G07 economy decision |
| Time-out loss (Level03) | Timed mode exists only as an optional mode, OFF by default | Not adopted |
| Random special direction | Engine-owned deterministic, seeded special creation | Not adopted from reference |
<!-- ENGINE-MAPPING:END -->

## 6. Acceptance status for DIN-G03-001

| Acceptance clause (TASKS.md) | Status | Evidence / reason |
| --- | --- | --- |
| Review reference Level01-03 without copying protected C#, scenes or assets | IMPLEMENTED_PARTIAL | This note; `tools/check_design_docs.py` checks it offline; independent QA pending |
| Version/commit identification | IMPLEMENTED_PARTIAL | Section 2 pins the reference commit; our base `ecb095a`; Engine observation `c1c6118` |
| No divergence from engine rules | IMPLEMENTED_PARTIAL | Sections 4 and 5 add no rule; final check needs the frozen Engine (ENG-M24) |
| Matching Level Factory schema where applicable | BLOCKED | Needs LFX-M14 PASS schema |
| Title-specific smoke/regression in Unity 6.6, positive/negative tests | BLOCKED | No game Unity project before DIN-G00 (ENG-M24, LFX-M14, VUF-M11) |
| Drive-linked audit proof | NOT_VERIFIED | Evidence location under the Claude-only workflow is for the Master/owner to confirm |

The checkbox stays `[ ]` until every clause above is met by real evidence and a different reviewer.

## 7. Open owner decisions

- **Daltonbr MIT licence:** upstream added an MIT `LICENSE` on 2026-11-22, after the TASKS.md line
  that says the repo "does not currently establish permission for code/asset reuse". Whether that
  changes the reuse rule is an open owner decision. Any future reuse would also need a per-file
  rights check, because upstream says third-party material keeps its own licences. Until the owner
  decides, the reference stays inspiration only and the TASKS.md line stays unchanged.
- **Creative proposals in section 4:** world, goal object, special framing, egg framing and the L4
  obstacle or rescue option all wait for owner approval (DIN-G01-009/010, DIN-G04-001, DIN-G03-008).
- **Name screening:** the proposed world name "Jurassic Jungle" uses a geologic period word that
  also appears in well-known film titles; a trademark check belongs to DIN-G11-001.
