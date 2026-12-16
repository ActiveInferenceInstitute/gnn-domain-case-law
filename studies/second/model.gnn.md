# Historical validity under supersession

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Historical validity under supersession

## ModelAnnotation
Can a time-aware supersession graph recover the operative fictional rule more reliably than recency? Follow only released and effective successor edges in the query's fictional scope. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
operative_rule[1,type=float]
published_rule_notices[1,type=float]
rule_selection[1,type=float]
outcome[1,type=float]

## Connections
operative_rule>published_rule_notices
published_rule_notices>rule_selection
rule_selection>outcome
operative_rule>outcome

## InitialParameterization
scopes=3
rules=5
cutoff=10
lag=2
withheld_rate=0.12
wrong_penalty=2.0

## Equations
published_rule_notices=observe(operative_rule)
rule_selection=decide(published_rule_notices)
outcome=score(operative_rule,rule_selection)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
operative_rule=HiddenState
published_rule_notices=Observation
rule_selection=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
