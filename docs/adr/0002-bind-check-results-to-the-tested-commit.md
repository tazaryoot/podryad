# Bind check results to the tested commit

Each check result applies to the commit it verified. When a rebase or fix changes the candidate SHA, rerun the applicable checks on the new candidate and repeat the review of any criteria affected by changes to the implementation. The PM can retain its review of criteria whose implementation it confirms is unchanged, which keeps the evidence current without repeating the full review after every rebase.

When the project requires checks for the version as a whole, run them on the final version commit. Each closed ticket contributes its own acceptance record to the version summary.
