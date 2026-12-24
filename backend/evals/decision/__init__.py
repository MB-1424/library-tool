"""
evals/decision — how S-15 chooses the model (CLAUDE_V3 §3.4; the S-15 spec, definitions 1 to 18), fixed before any of
its results was seen: parts.py reads a plan's executions by outcome and time alone, which is all that is known before
the owner's sitting; readings.py scores them; gates.py holds the bars and the four gates; choice.py the margin, the
tie-break, the split rule and r19's rule beside them; extras.py what is reported and decides nothing; report.py renders
it; __main__.py is the scoring command, which refuses to start before the sitting is over.
"""
