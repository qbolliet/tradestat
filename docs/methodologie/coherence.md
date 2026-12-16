# Contrôle de cohérence et lecture des résultats

`run_coherence(df_metrics, df_scores, synthesis_config, CoherenceConfig())` reprend les mêmes
contextes et groupes et produit une table longue de diagnostics. Il utilise les lignes complètes
sur **toutes** les métriques configurées, après orientation. Une statistique non définie n'est pas
écrite.

## Cohérence des métriques (famille `metrics`)

| Statistique | Lecture |
|---|---|
| `spearman`, `kendall_tau_b`, `mean_abs_rho` | redondance entre métriques |
| `kendall_w` | accord d'ensemble des classements par métrique |
| `kmo`, `bartlett_p`, `axis1_share` | pertinence d'une lecture factorielle ; un KMO sous 0,5 la fragilise |
| `pareto_front_share` | part des unités non dominées |
| `pareto_front_share_expected` | $(\ln n)^{d-1}/((d-1)!\,n)$, référence asymptotique sous indépendance |

Une part du front très inférieure à la référence indique des métriques redondantes ; très
supérieure, des métriques qui s'opposent.

## Cohérence des synthèses (famille `methods`)

| Statistique | Question et interprétation |
|---|---|
| `violation_strict`, `violation_tie` | part des paires dominantes inversées, ou à égalité (estimée sur échantillon au-delà de 20 000 lignes) |
| `front_median_rank`, `front_max_rank` | où la méthode place les unités non dominées |
| `kendall_tau_b`, `weighted_tau` | accord entre deux méthodes, global ou pondéré vers la tête |
| `rbo`, `topk_overlap_{k}` | accord sur les premiers rangs ($k$ = 10, 50, 100) |
| `kendall_w` | concordance de toutes les méthodes (1 = accord parfait) |
| `disputed_share` | part des cellules dont l'écart de rangs dépasse $\max(1, \mathrm{round}(0{,}01\,n))$ |
| `cluster_id` | familles de méthodes (lien moyen sur $1-\tau_b$, coupure à 0,2) |
| `score_metric_tau` | un score se réduit-il à une seule métrique ? |
| `lomo_tau`, `lomo_topk_overlap` | sensibilité au retrait d'une métrique (désactivé par défaut) |
| `rank_interval_width_median` | stabilité sous rééchantillonnage |
| `smaa_confidence_share` | part des cellules dont le facteur SMAA atteint 0,5 ; au plus $2\,k_{\text{eff}}/n$, soit environ $2q$ hors plafond (voir [SMAA](synthese.md#smaa)) |
| `ellipticity_tau_proj`, `ellipticity_tau_rank` | apport du transport par rapport à ses analogues linéaires |

**Ordre de lecture conseillé** : violations de dominance, puis `kendall_w` et `disputed_share`,
puis les familles de méthodes. Les cellules litigieuses sont celles qui appellent un examen
individuel : le désaccord dit ce que le résultat doit au choix de méthode.

## Limites et pièges

- **Violation de dominance.** Une inversion stricte contredit toutes les métriques à la fois.
  Attendue pour les méthodes non monotones (voir [Fonctions d'agrégation](synthese.md#fonctions-agregation)), elle signale ailleurs un problème de
  configuration à examiner. Une méthode utilisant un sous-ensemble de métriques doit être lue en
  tenant compte du fait que la dominance est évaluée sur toutes.
- **Compensation.** Une somme pondérée peut classer haut une unité extrême sur une métrique et
  faible ailleurs. L'accord entre une méthode compensatoire et le quantile de cône est plus
  informatif que l'accord entre deux sommes pondérées voisines.
- **Métriques réseau constantes en `by_product`.** Définies par produit, elles prennent la même
  valeur pour tous les déclarants d'un produit (à nomenclature identique) : elles ne distinguent
  pas les pays, tout en pouvant encore modifier la pénalité de Mazziotta-Pareto.
- **Métriques redondantes.** Une jointure à un niveau de nomenclature plus agrégé, ou `HHI` et
  `WORLD_HHI` très liés, peuvent peser deux fois la même information.
- **Petits groupes.** Poids, corrélations et covariances estimés sur quelques dizaines de lignes
  sont bruités.
- **RBO tronqué.** La somme s'arrête à la taille du groupe, sans extrapolation : deux classements
  identiques valent $1-p^n$, soit environ 0,45 pour $n=30$ et $p=0{,}98$. Ne pas comparer des RBO
  de groupes de tailles différentes sans ce repère.
- **Doublons de méthodes.** Au niveau `global`, `pareto` et `pareto_global` produisent le même
  score avec la liste par défaut : ils votent deux fois dans le consensus et gonflent la
  concordance. Plus généralement, des méthodes proches pèsent plusieurs fois.
- **Rangs.** Deux scores très voisins peuvent être séparés de nombreux rangs. Publier un rang avec
  son intervalle lorsqu'il est disponible.
- **Pas de validation externe.** La cohérence entre méthodes ne prouve pas que les unités en tête
  sont celles qui subiront effectivement un choc.
