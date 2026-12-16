## Reading fictional archives across time-locked query families

Time-locked retrieval tests whether a citation can be recovered from the information available when a query is issued. The parent experiment uses a versioned fictional archive and a compact pair of issues. This extension expands the query vocabulary across families of fictional disputes and studies how lexical ambiguity affects a bounded reading policy. Every catalogue, query, label, and clue is generated for this experiment.

A world draws a query family and a target issue within that family. Eligible opinions have two issue groups and can acquire later text revisions. Both arms index only opinions published strictly before the query date and use the latest eligible text for each opinion. They see the same question, dated catalogue, and group metadata. Opening an opinion incurs a charge and releases a noisy clue about the target issue. Authored citation labels are evaluator data. Given the clue $c$ and nominal clue accuracy $q$, the posterior odds for issue one become

$$
O_{\mathrm{next}} =
O_{\mathrm{prior}}
\left(\frac{q}{1-q}\right)^{2c-1}.

$$
The term-ranking arm fixes its priority by token overlap and uses the same access quota. The clue-based arm initializes odds from issue vocabulary, updates its estimate only after each open, and prioritizes opinions by estimated hit probability with a lexical tie break. Scoring awards credits for distinct authored citations read and subtracts charges. The residual count records eligible citations left unread.

Matched conditions expand the number of query families and increase lexical overlap between groups. The stress condition combines more ambiguity with weaker clues and an earlier archival boundary. Clue-based replanning should be useful when early reads resolve enough ambiguity to redirect later reads. Increasing the number of lexical families alone does not establish transfer beyond the provided issue dictionaries.

The authored labels measure retrieval against a designed benchmark. A subsequent validation would commission independent writers to construct unseen fictional disputes, release their opinion histories with timestamped revisions, and obtain blinded reference judgments. Query families would be held out as groups, with coverage, budget use, and misses reported per family.
