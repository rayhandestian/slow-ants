> Record. A further instance's check of the corrections made after `referee-final.md`, of section 8 and of the short
> version of `../attempt.md`, as they stood at commit `83f8b7c`. Written on 1 January 2027 (31 December, UTC) by an
> instance of Claude. Unedited below this line. Its thirteen findings have since been applied, so its line numbers
> and quotations are of the text before those corrections. The edit it mentions seeing in the working copy is the
> remark after Lemma 4, which I was writing while it worked and which it did not check. Read by no person.

# Second-round check of docs/attempt.md and its companions at 83f8b7c

By an instance of Claude; one more reading, not certification. Line numbers are of the files at 83f8b7c.
While I worked, another process edited docs/attempt.md and tests/test_turning.py in the working copy (a remark
replacing the 8 of Lemma 4 by 4). That is not in 83f8b7c and I did not check it. I edited nothing in the repository.

**Verdict.** Every cell of the ant table and all "minus the count" columns in section 8 are right. All sixteen findings were acted on:
twelve are done, four in part (6, 10, 11, 12), and the fix for finding 2 broke a sentence in prior-work.md.
The faults that matter are in how section 8 summarises its numbers, and in the summary of the closed boxes.

## Findings, most serious first

**1. "Between five and a few hundred times closer than the randomised ants could show" is not supportable.** attempt.md 778-779; also "ten to a hundred times sharper", 720-721.
The figures come from dividing each ant's deviation by a sampler's standard error: 1.0e-5 / 1.8e-6 = 5.5, up to 8e-6 / 3.6e-8 = 220 (or 560 with the other sampler).
A small deviation is not a precision. The ants move by up to 1.6e-6 between 3 x 10^10 and 10^11 steps (rms 0.8e-6), so the 3.6e-8 is luck. The same ant was 1.5e-6 off at 10^10.
*Correction:* "That is as close as an ant comes to itself from one checkpoint to the next (up to 1.6 x 10^-6, typically 0.8 x 10^-6), about ten times finer than the standard errors of the randomised ants (0.8 to 2 x 10^-5)."
And in 721: "make the test about ten times sharper".

**2. The boxes of twelve cells: the worst rule is left out.** attempt.md 65-67 (short version): "by between 2 x 10^-7 and 7 x 10^-6 in the boxes of twelve cells tried (two boxes, two rules)".
Three rules were run in those two boxes. `RRLL` is off by 7.4 x 10^-4 (6 by 2) and 1.6 x 10^-3 (4 by 3). Both are in the note's own table in section 5. Against 2.1 x 10^-3 at 4 by 2 that is a fall by 2.8 and by 1.3 only.
So three later statements are too general: "The difference is much smaller in the larger boxes" (570), "by much less in the larger boxes tried" (604-605),
and "the blank board's cycle and the count come together fast as the box grows" (715). The last is the wording that referee finding 10 objected to, left in section 7.
*Correction:* 67: "... for `RRRRLL` and `RRRRRRLL`; for `RRLL` it is still 7 x 10^-4 and 1.6 x 10^-3". 570 and 605: add "for the two rules with more R's than L's; for `RRLL` it falls slowly".
715: "come much closer together from eight to twelve cells for `RRRRLL` and `RRRRRRLL`".
(README's sentence names `RRRRLL` and is right if read of that rule only.)

**3. The sampler check of the exact count is quoted selectively.** attempt.md 743-745: "the earlier means of forty sampler runs for `RRRRLL`, 0.370738 and 0.370735 with standard errors of 0.000008, sit on its value".
True (+0.50 and +0.13 standard errors). But count-report.md and count_exact.json give eight comparisons for the home share, and the text drops the two poor ones: `RRLLRRLLLL`, walled, 2.9 standard errors below
(0.133986 against 0.134009, eight runs), and `RRRRLLRRLL`, mirror, forty runs, 1.7 below. One 2.9 on eight runs among eight comparisons is not alarming, but the reader should see it.
*Correction:* add "of its eight comparisons with sampler means for the home share the worst is 2.9 standard errors (`RRLLRRLLLL`, eight walled runs), the next 1.7".

**4. mirror.md gives the range for the home share as the range for both shares.** mirror.md 918-920: "Its shares of time at home and of returns agree with six ants run to 10^11 steps to between 4 x 10^-8 and 1.8 x 10^-6".
That is the home share only. The returns are off by 1.7 x 10^-8 to 4.8 x 10^-7.
*Correction:* "Its share of time at home agrees ... to between 4 x 10^-8 and 1.8 x 10^-6, and its share of returns to between 2 x 10^-8 and 5 x 10^-7".
README 744-745 and attempt.md 73-74 have the same ambiguity ("the count's shares ... those values, all six on the upper side"): for returns, one of six is below. Say "in the share of time at home".

**5. The factor per row for 3/4 is rounding noise.** attempt.md 736: "0.2972274". It is the field "ratio" of h at the last depth, where successive values differ by about 10^-13.
The report's own table and the fields "decay_per_row" and "row_ratios" give 0.2969481.
*Correction:* 0.2969481. The rows 0.5788771 and 0.578877 are also last-depth ratios; the report gives 0.578878 for both. The entry for 2/3 is right to 0.434990.

**6. A mis-remembered precedent.** attempt.md 782-783: "`mirror.md` once read the same pattern in six sampler runs as real and was wrong".
mirror.md (279-286) says only that the referee noted that the six lay above the ant, "so an offset ... is not excluded". What was read as real and was wrong was two other gaps: four runs for `RRRRRRLL`, and eight runs of each redraw for `RRRRLLRRLL` (mirror.md 828-834).
*Correction:* "`mirror.md` twice read a one-sided pattern in a few sampler runs as real and was wrong".

**7. "An excess of a few parts in ten million is not excluded" understates what is open.** attempt.md 783. The mean excess of the six is itself 6.0 x 10^-7, with standard error 2.6 x 10^-7 from their scatter.
The data are as compatible with an excess of 10^-6. (The "once in thirty-two" is right for six of six on either side, if the six are independent.)
*Correction:* "The mean excess is 6 x 10^-7; an excess of up to about one part in a million is not excluded".

**8. The short version says a box obeys "the same identity exactly"; it does not.** attempt.md 49-50. The body (section 3, 427-429 and 440-442) has an extra term, the steps outside the box, and says "In a box the count's value is not yet (2 rho - 1)/4".
This was the point of referee finding 12, which is otherwise applied.
*Correction:* "In a closed box the count obeys the same identity up to the steps taken outside the box".

**9. prior-work.md: the insertion for finding 2 cut a sentence from its subject.** prior-work.md 242: "So what attempt.md proves of them by the turning of a loop (Theorem 5 there) was known".
"Them" meant `RRRRLL` and `RRRRRRLL`. After the inserted passage it reads as `LLRR`, to which Theorem 5 does not apply.
*Correction:* "So what attempt.md proves of `RRRRLL` and `RRRRRRLL` by ...", or move the passage on the axis-zero report to the end.

**10. TurmiteLean's family among rules in pairs is misdescribed.** attempt.md 376-378: "every rule whose runs of R's are at least four long and whose runs of L's are exactly two long".
Read along the rule this leaves out `RRRRLLRR`, which is in the family (R's at the end are free). Read cyclically, as this repository reads runs, it takes in `RRLLRR`, which the next list rightly says is out.
The referee's finding 6 used this same loose wording.
*Correction:* "every rule that starts with R, in which each run of L's is exactly two long and comes directly after at least four R's; any number of R's may follow the last".

**11. "The tests and long runs named in each section are mine" is too broad.** attempt.md 16. Section 8 names 21 tests, 37 boxes and a computation by the counting instance;
section 6 names runs of 3 x 10^8 and 10^8 steps by the fifth and sixth; section 5 names a run to a = 160 by the seventh. The text says so in each place.
*Correction:* "unless a section says otherwise, the tests and long runs named are mine".
README 889-890 still says "tested what a computer can test", the claim that finding 11 had removed from attempt.md.
*Correction there:* "tested much of what a computer can test", or point to section 10.

**12. "A shorter rule repeated" is the wrong name for the exclusion.** attempt.md 57 and 690. `RRRRRRRRLLLL` is a shorter rule with *every letter* repeated.
"A shorter rule repeated" normally means `RRRRLLRRRRLL`, and README's census section uses it so. Line 58 gives the right condition, but line 690 gives none.
*Correction:* "a shorter rule with every letter repeated" in both places (line 821 too), and "whose greatest common divisor is 2" for "have no common divisor but 2".

**13. Smaller points in section 8.**
- 758-760, "each run a hundred times longer than before": only against `mirror_shares.py`. Runs to 10^10 steps existed for five of the six: four in the table of section 2, and `RRLLRRLLLL` in README's table (732,516,526 returns). Write "a hundred times longer than in the comparison in `mirror.md`".
- 727-729, "a strip D rows deep below the mirror line ... the commoner letter frozen above": the strip and the frozen cells cannot be on opposite sides. In section 0's terms the strip is the D rows above the line, frozen beyond them.
- 730, "for D up to 24": 25 for the share 3/5, and that value is used (data file, "depths": [1, 25]).
- 730-731, "the values change from one depth to the next by a constant factor": it is the changes that shrink by a constant factor.
- 784, "None of the runs came near the edge": the file records only that none *reached* it. Write that.
- The report is signed "Claude Mythos 5.2 (a sub-agent)". The note names the model for the other instances; name it here too.
- README 885-900 (who did the attempt) does not list the instance that computed the count.

## The sixteen findings, one by one

| no. | status | remark |
|---|---|---|
| 1 | applied | condition right in the short version; name of the exclusion misleading, and no condition in section 7 (12 above) |
| 2 | applied | in attempt.md, README, prior-work.md; the insertion broke a sentence in prior-work.md (9 above) |
| 3 | applied | V over both halves in Corollary 7; "visited" defined; tables relabelled |
| 4 | applied | mirror.md both places, README both places |
| 5 | applied | the run is done; the sentence in mirror.md is true now; times in README amended |
| 6 | partly | the excluded rules are right; the description of the family is not (10 above) |
| 7 | applied | (a) to (e); the added bound delta/4 on the home share is right, and 1/12 beats 1/50 |
| 8 | applied | half, quarter, eighth agree with 338/676, 4,394/17,576, 57,122/456,976 |
| 9 | applied | "by a fifth" is 18.9%, "8%" is 8.4%; extrapolation labelled |
| 10 | partly | section 5 and README done; section 7 line 715 not; `RRLL` left out (2 above) |
| 11 | partly | attempt.md done, Lemma 4 test added; README 889-890 not (11 above) |
| 12 | partly | rho < 1/2 and the proviso done; "obeys the same identity exactly" is new and wrong (8 above) |
| 13 | applied | first letter R stated in section 0 |
| 14 | applied | README and the Lean docstring say three statements, and name what is missing |
| 15 | applied | |
| 16 | applied | all ten points |

Contradictions between the four documents: only 4 and 9 above, and README 890 against attempt.md section 10.

## Checked and found right

- Section 8, ant table: all 24 shares and differences and the six cell counts, recomputed from ratio_long.json and count_exact.json.
- `RRRRLL` at the four checkpoints: +1.01e-5, -4.2e-8, +1.53e-6, +4.3e-7. Differences within pairs at 10^11: 2.7e-7, 7.2e-7, 1.38e-6; largest at 10^9: 1.354e-5.
- Ants above the count in the home share: three, three, five, six. All within 2 x 10^-6; four within 5 x 10^-7 (0.4, 1.5, 4.3, 4.4 x 10^-7).
- The predictions were committed (6d7717f) before the results (894e3e9); all four held; no edge reached, no asymmetric return.
- Count table: h and r to all digits; the stated errors are the report's or larger. 37 boxes; 21 tests, which I ran and which pass; the depth-25 prediction (off by 3e-17 and 0).
- Row factors 2.30046, 3.36811, 1.73105 and README's 2.3008, 3.3690, 1.7311; the caveat that nobody checked the two fits are alike is given in both places.
- README and the short version: 0.3707339809, "twelve digits by its own estimate", 4 x 10^-8 to 1.8 x 10^-6 for the home share; the 10^9-step rows are those of mirror_shares.json; 457 tests collected; nine C programs.
- Short version, other bullets (pairs; the set; near home; Opus's theorems; the guess; first order): agree with the body and the records. "Within 10.5/(a(a+1))" follows from Theorem 12.
- "Who did what": the numbering of the seven instances, what each did, "no fatal error, four repairs", and "two more ... not refereed" agree with the records.

## Not checked

Proofs; TurmiteLean itself (I relied on the referee's report and the text's own description); compiling Lean; the full test suite; rerunning any long run; whether the two row-factor fits are of the same quantity.
