# Time-locked retrieval across query families

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Time-locked retrieval across query families

## ModelAnnotation
Does query-family transfer from opened clues improve retrieval under ambiguous fictional vocabularies? Re-rank eligible opinions using clues released by previous opens under the same reading budget. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
target_issue[1,type=float]
dated_catalogue[1,type=float]
read_schedule[1,type=float]
outcome[1,type=float]

## Connections
target_issue>dated_catalogue
dated_catalogue>read_schedule
read_schedule>outcome
target_issue>outcome

## InitialParameterization
families=3
records_per_side=5
cutoff=9
read_budget=4
hit_reward=3
ambiguity=0.24
clue_accuracy=0.84
assumed_accuracy=0.82

## Equations
dated_catalogue=observe(target_issue)
read_schedule=decide(dated_catalogue)
outcome=score(target_issue,read_schedule)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
target_issue=HiddenState
dated_catalogue=Observation
read_schedule=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
