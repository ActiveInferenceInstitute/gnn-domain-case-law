# Time-locked citation retrieval

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Time-locked citation retrieval

## ModelAnnotation
A target opinion is held out as an evaluator label. A fixed historical view
contains a citation-stripped query, courts, publication days, lexical scores,
and citation in-degrees. Earlier references become observations after a read.

## StateSpaceBlock
s[2,type=int]
c[2,type=int]
t[3,type=int]
a[3,type=int]
b[11,type=int]
D[2,type=float]

## Connections
D>s
s>a
c>a
a>t
a>b
b>a

## InitialParameterization
D=[0.8,0.2]
b=3
lexical_odds_weight=3.0
indegree_odds_weight=0.25
indegree_cap=4
match_court_multiplier=1.25
follow_odds_multiplier=2.0

## Equations
s_axis=[other,cited]
c_axis=[Lark,Mica]
t_axis=[moorings,signals,permits]
a_axis=[read,follow,stop]
b_axis=[0,1,2,3,4,5,6,7,8,9,10]
b_next=b-1 when a=read or a=follow
b_next=b when a=stop
visible=published_day<cutoff_day and edge_available_day<cutoff_day
odds=0.25*(1+3*lexical_overlap)*(1+0.25*min(in_degree,4))*1.25^matched_court*2^read_witnesses
posterior=odds/(1+odds)
candidate_utility=posterior+0.60*binary_entropy_nats
stop=read_budget_exhausted or eligible_candidates_exhausted

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=3

## Footer
The starter has three unit-cost reads and the expanded fixture has ten.
Hard temporal eligibility is independent of that action clock. The candidate
reference hypothesis is scoring state and evaluator labels are never part of
the worker view. Court and topic axes and availability bind to snapshot.py.
The prior, score and actions bind to ranking.py, the budget and dispatch bind
to domain.py, and target reference labels bind to evaluate.py. The probability
is a heuristic normalization of odds for an individual candidate. The policy
uses a one-step score and does not perform multi-step probabilistic planning.
Topic is disclosed when read. The policy does not treat it as a label for the
hidden reference state. The expanded initial read budget and horizon are ten.
