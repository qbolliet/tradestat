"""Suite de tests unitaires du module ``tradestat.trade.aggregation``.

Verifie les proprietes mathematiques et les invariants des briques de la
synthese multicritere (pretraitement, dominance de Pareto, ponderations,
fonctions d agregation, transport optimal, diagnostics), des non-regressions
sur des defauts corriges, ainsi que le comportement des runners de synthese et
de coherence sur des donnees fictives. Les tests du solveur de transport
optimal sont ignores sans l extra ``optimal-transport``.
"""
