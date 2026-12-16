# Synthèse multicritère

La synthèse (`tradestat.trade.aggregation`) transforme une matrice $X$ de $n$ unités par $d$
métriques en un score et un rang par unité. Aucune pondération a priori n'existe dans $\mathbb{R}^d$ :
chaque méthode apporte sa propre hypothèse, d'où l'intérêt d'en comparer plusieurs.

## Unités, contextes, groupes et niveaux

`run_synthesis(df_metrics, config)` attend une ligne par couple (déclarant, produit) et par
contexte. La jointure des métriques partenaires et réseau relève de l'appelant.

- Un **contexte** est défini par `context_columns` (fréquence, flux, indicateur, période). Deux
  contextes ne sont jamais comparés : un classement à l'import n'est jamais mêlé à l'export.
- Un **groupe** est l'ensemble sur lequel une méthode est ajustée et ses rangs calculés.

| Niveau | Groupe | Question |
|---|---|---|
| `by_product` | les déclarants d'un produit | quels pays sont les plus exposés sur ce produit ? |
| `by_reporter` | les produits d'un déclarant | quels produits exposent le plus ce pays ? |
| `global` | toutes les cellules du contexte | quels couples pays-produit sont les plus exposés ? |

Les poids, bornes et pôles sont estimés **dans chaque groupe** : un score ne se compare ni d'un
groupe à l'autre, ni d'un niveau à l'autre.

## Conventions

- Un **score élevé** signifie plus vulnérable ; le **rang 1 désigne l'unité la plus vulnérable**.
- Les ex æquo reçoivent le rang moyen (`rank_ties="average"`).
- Les métriques à polarité négative sont déclarées par `polarities` et changées de signe
  (`PolarityOrienter`). Les [métriques de vulnérabilité](metriques.md) ont toutes une polarité positive. Une
  polarité mal déclarée inverse la contribution d'une métrique sans erreur visible.

## Dominance et propriétés attendues

$x_i$ **domine** $x_k$ si $x_{ij}\ge x_{kj}$ pour tout $j$, avec au moins une inégalité stricte.
Une synthèse est *monotone* si elle ne classe jamais une unité dominée devant celle qui la domine
(faiblement si elle admet l'égalité). Elle est *compensatoire* si une métrique faible peut être
rachetée par une métrique forte.

## Prétraitement

Chaque méthode est un `sklearn.pipeline.Pipeline` : `orient`, `winsorize`, `scale`, `estimate`.

**Queues de distribution.** La winsorisation (`Winsorizer`) est **désactivée par défaut**
(`winsorize_quantile=None`). Activée, elle plafonne la queue haute au quantile demandé et crée des
ex æquo précisément parmi les unités les plus vulnérables. Les normalisations par rangs traitent
les extrêmes sans cet effet de plafond.

| Normalisation | Transformation | Remarque |
|---|---|---|
| `minmax` | $(x-\min)/(\max-\min)$ | positive ; sensible aux extrêmes |
| `rank` | $(r-1)/(n-1)$ | perd les écarts cardinaux |
| `standard` | centrage-réduction | valeurs signées |
| `robust` | $(x-\text{médiane})/\mathrm{MAD}$ | valeurs signées |
| `quantile_gaussian` | marges gaussiennes | conserve l'ordre de chaque métrique |
| `none` | identité | méthodes ordinales |

La normalisation d'une méthode est, dans l'ordre : celle qu'elle déclare (erreur si non
admissible) ; sinon celle de la configuration (`minmax`) si admissible ; sinon le défaut de son
type.

## Valeurs manquantes et tailles de groupe

- Pour chaque méthode et groupe, seules les **lignes complètes** sur les métriques de la méthode
  (ni manquantes, ni infinies) sont ajustées et scorées ; les autres ont score et rang manquants.
  Il n'y a pas d'imputation.
- La taille minimale est `min_group_size` de la méthode si elle est déclarée, sinon
  $\max(\text{minimum du type}, \text{minimum global})$. Le minimum global vaut **30** : par
  défaut, aucun groupe de moins de 30 lignes complètes n'est scoré, quelle que soit la méthode.
- Une taille minimale déclarée par une méthode vaut au moins 2 (refus à la construction de la
  configuration) : une ligne seule ne se classe pas.
- **Score constant.** Une méthode dont tous les scores sont égaux sur un groupe (égalité exacte) ne
  classe rien. C'est le cas, par exemple, d'un front de Pareto sans aucune dominance, d'un benefit of
  the doubt qui vaut 1 partout, ou de métriques réseau constantes en `by_product`. Retenu, un tel
  score diluerait la majorité de Copeland, abaisserait $W$ et gonflerait `disputed_share`. La
  méthode est donc sautée sur ce groupe : score et rang manquants, consensus calculé sans elle.
- Une méthode sautée produit un diagnostic (`skipped_min_group_size`, `skipped_missing_dependency`,
  `skipped_dimension_limit`, `skipped_constant_score`).

## Ordres partiels et fronts de Pareto

`ParetoScorer` (type `pareto`) ne demande aucun poids ni normalisation. Son score est le comptage
de dominance normalisé $\delta_i = (D_i - E_i)/(n-1) \in [-1,1]$, où $D_i$ est le nombre d'unités
que $i$ domine et $E_i$ le nombre d'unités qui la dominent. Il est strictement monotone.

- **Front** : les unités non dominées. **Couches** (`layers`) : fronts successifs après retrait,
  accessibles sur l'estimateur mais absentes de la table des scores.
- **Alerte** : appartenance au **sous-ensemble $\varepsilon$-représentatif** du front, sélection
  gloutonne telle que tout point est couvert à $\varepsilon$ près ($\varepsilon_j$ = multiplicateur
  d'une échelle robuste de la colonne, MAD par défaut). Sans `epsilon`, c'est le front exact.
- **Réduction préalable** (`MetricReducer`) : classification hiérarchique des métriques sur
  $1-\lvert\rho_{\text{Spearman}}\rvert$, chaque groupe étant remplacé par la moyenne de ses rangs.
  Elle préserve la dominance et réduit le front. Deux métriques fortement **anti**-corrélées sont
  aussi regroupées, et leur moyenne neutralise leur désaccord.

À préférer comme point de départ sans hypothèse. Limite : quand $d$ croît ou que les métriques
sont peu corrélées, le front absorbe une grande part des unités et discrimine peu.

`ConeQuantileScorer` (type `cone_quantile`) prend le **pire rang** d'une unité sur l'ensemble des
pondérations positives (fonction de répartition conique) :
$F_C(x) = \min_{w\in\Delta} F_{w^\top X}(w^\top x)$, approchée sur des tirages de Dirichlet. Il est
faiblement monotone, non compensatoire et produit des ex æquo. La borne `"upper"` donne le meilleur
rang ; l'écart entre les deux mesure l'indétermination due à l'absence de pondération.

## Pondérations endogènes

Les poids sont déduits de $X$, dans le simplexe (positifs, de somme 1).

| Schéma (`weighting`) | Principe | À savoir |
|---|---|---|
| `equal` | $w_j = 1/d$ | référence ; compte deux fois l'information redondante |
| `entropy` | $w_j \propto 1 - H_j$, entropie de Shannon normalisée | exige $X\ge 0$ ; ignore les corrélations |
| `critic` | $w_j \propto s_j \sum_k (1 - r_{jk})$ | dispersion et originalité ; une anti-corrélation augmente le poids |
| `pca_oecd` | axes de valeur propre supérieure à 1, rotation varimax, saturations au carré | suppose une structure factorielle |
| `auto` | sélection heuristique par groupe | voir ci-dessous |

`critic` accepte `method` (`pearson` par défaut, ou `spearman`), `scale` (`std` par défaut, ou
`mad`) et `abs_corr`. Avec `mad`, une métrique dont plus de la moitié des valeurs sont identiques
reçoit un poids nul. Une métrique constante dans le groupe reçoit un poids nul avec `entropy` et
`critic` (poids uniformes si toutes le sont).

`auto` retient `pca_oecd` si KMO $\ge 0{,}6$, test de Bartlett significatif à 5 % et part du premier
axe $\ge 0{,}5$ ; sinon `critic` si la corrélation de Spearman absolue moyenne atteint 0,3 ; sinon
`entropy`. Un candidat dont le plus grand poids atteint 0,6 est rejeté au profit du suivant
(`pca_oecd`, `critic`, `entropy`, `equal`). Le schéma peut donc changer d'un groupe à l'autre.

Deux objets ne sont pas des vecteurs de poids partagés :

- **Projection ACP** (`PcaProjectionScorer`, type `pca_projection`) : projection des données
  standardisées sur le premier axe. Des saturations négatives violent la monotonie. La clé `pca`
  est refusée par les agrégateurs pondérés.
- **Benefit of the doubt** (`BenefitOfDoubtScorer`, type `bod`) : chaque unité reçoit les poids qui
  maximisent son score de vulnérabilité,
  $s_o = \max_w w^\top x_o$ sous $w \ge 0$ et $Xw \le 1$. La région d'assurance par défaut impose
  $w_j \le 4\,w_k$ pour tout couple ; l'alternative `"shares"` borne les contributions relatives.
  Score dans $[0,1]$, monotonie faible avec la région d'assurance, nombreux ex æquo possibles à 1.

## Fonctions d'agrégation { #fonctions-agregation }

| Type | Score | Monotonie | Compensation et usage |
|---|---|---|---|
| `weighted` + `weighted_sum` | $\sum_j w_j x_{ij}$ | stricte si tous $w_j>0$ | totale ; lecture la plus simple |
| `weighted` + `geometric_mean` | $\prod_j (x_{ij}+\epsilon)^{w_j}$, $\epsilon=10^{-3}$ | stricte si $w>0$ | partielle ; pénalise les valeurs proches de 0 |
| `rank_mean` | moyenne des rangs normalisés | stricte si $w>0$ | totale sur les rangs ; insensible aux échelles |
| `mpi` | $M_i + S_i^2/M_i$ | **non** | pénalise le déséquilibre ; sans poids |
| `topsis` | $D^-_i/(D^+_i+D^-_i)$ | oui avec les pôles min et max ; non garantie en `robust` | forte ; proximité aux pôles empiriques |
| `vikor` | $1-Q_i$ | stricte si $w>0$ et $v>0$ | réglable par $v$ |
| `mahalanobis` | distance à un pôle | **non** | mesure plutôt l'atypicité |
| `whitened_projection` | projection blanchie orientée | non garantie | tient compte des corrélations ; sans poids |

**Mazziotta-Pareto.** Les colonnes sont recalées à moyenne 100 et écart-type 10 ; $M_i$ et $S_i$
sont la moyenne et l'écart-type en ligne. Augmenter la métrique la plus faible d'une unité réduit
$S_i$ et peut **faire baisser** son score.

**TOPSIS.** Les colonnes sont normées (norme euclidienne) puis pondérées ; $D^+$ et $D^-$ sont les
distances aux pôles idéal et anti-idéal. `robust=True` place les pôles aux quantiles 1 % et 99 %.

**VIKOR.** Avec $g_{ij} = w_j (A^+_j - x_{ij})/(A^+_j - A^-_j)$, $S_i=\sum_j g_{ij}$ et
$R_i=\max_j g_{ij}$ :
$Q_i = v\,\dfrac{S_i - S_{\min}}{S_{\max}-S_{\min}} + (1-v)\,\dfrac{R_i-R_{\min}}{R_{\max}-R_{\min}}$,
avec $v=0{,}5$. $v=1$ est compensatoire, $v=0$ ne retient que le pire écart pondéré.

**Mahalanobis et projection blanchie.** La covariance $\Sigma$ et le centre $\mu$ sont estimés par
`mcd` (défaut), `ledoit_wolf` ou `empirical`. Mahalanobis mesure la distance au pôle marginal à 1 %
(`anti_ideal`) ou à $\mu$ (`robust_center`) : une unité extrême par le bas peut avoir un score
élevé. La projection blanchie est signée :

$$s(x) = \left\langle \Sigma^{-1/2}(x-\mu),\ \frac{v}{\lVert v\rVert} \right\rangle,
\qquad v = \Sigma^{-1/2}(x^+ - \mu)$$

où $x^+$ est le vecteur des quantiles marginaux à 99 %.

## Score de Kantorovich orienté

`OrientedKantorovichScorer` (type `kantorovich`) transporte la loi empirique des métriques vers la
loi **uniforme sphérique** de la boule unité (direction uniforme, rayon uniforme sur $[0,1]$), par
transport optimal entropique (Sinkhorn). La norme $\lVert T(x)\rVert$ est un rang multivarié du
centre vers la périphérie, dans toutes les directions. Pour l'orienter, on projette sur l'image du
pôle le plus vulnérable :

$$s(x) = \langle T(x), u^\star \rangle, \qquad
u^\star = \frac{T(x^+)}{\lVert T(x^+)\rVert}$$

avec $x^+$ au quantile 99 %. Les variantes `cone` et `modulated` conservent la norme, annulée hors
d'un cône autour de $u^\star$ ou modulée par l'alignement.

- Alerte au niveau $\alpha=0{,}05$, seuil calibré par prédiction conforme sur une moitié réservée
  (`split`). `projected` seuille le score ; `radial` seuille la norme dans un cône de demi-angle
  60 degrés.
- Ajustement sur au plus 20 000 lignes, transport par lots, grille de 4 096 points.
- La régularisation `epsilon` est relative au coût moyen : 0,005 pour l'estimateur seul, **0,1
  dans la liste de méthodes par défaut**.
- Au moins 500 lignes ; sautée au-delà de 8 métriques (`ot_dimension_limit`) ; dépendance
  optionnelle `tradestat[optimal-transport]`.

À préférer pour de grands groupes de faible dimension à structure non elliptique. La monotonie
n'est pas garantie et l'estimation se dégrade avec la dimension. L'alerte est **relative au
groupe** : elle signale environ une fraction $\alpha$ de la distribution, quel que soit le niveau
absolu de vulnérabilité.

## Exploration de l'espace des poids (SMAA) { #smaa }

`SmaaScorer` (type `smaa`) tire des poids uniformément sur le simplexe (2 000 tirages dans la
synthèse), classe les unités pour chaque tirage et retient le **facteur de confiance** : part des
tirages plaçant l'unité dans la tête de son groupe. `smaa_rank_acceptability` donne en outre la
distribution des premiers rangs et les poids centraux. La méthode exprime directement l'incertitude
de pondération.

**Profondeur relative au groupe.** Sur un groupe de $n$ unités, la tête compte

$$k_{\text{eff}}(n) = \max\bigl(1,\ \min(\lceil q\,n \rceil,\ k,\ n-1)\bigr)$$

unités (`smaa_effective_depth`), où $q$ est la part de tête (`smaa_top_share`, ou `top_share` de
l'estimateur ; $0<q<1$, défaut 0,1) et $k$ un plafond absolu facultatif (`smaa_k`, ou `k` ; défaut
50, `None` sans plafond).

- **Pourquoi $n-1$.** Chaque tirage laisse au moins une unité hors de la tête. Les facteurs d'un
  groupe ont pour somme $k_{\text{eff}} < n$ et ne peuvent donc pas tous valoir 1. Une profondeur
  absolue $k \ge n$ rendait au contraire tous les facteurs égaux à 1 : avec $k=50$ et une taille
  minimale de 30, tout groupe de 30 à 50 unités recevait un score constant. Juste au-dessus de $k$,
  la discrimination restait faible : sur des données fictives à six métriques, pour $n=51$, 76 %
  des unités valaient 1 et 98 % atteignaient 0,5.
- **Pourquoi un plafond.** Sur un grand groupe (niveau `global`), il conserve la lecture « dans les
  50 premières » et borne la mémoire de la matrice d'acceptabilité, en $O(n\,k_{\text{eff}})$.
- **Lecture.** Le facteur dit « dans les $q$ premiers pour cent du groupe sous telle part des
  pondérations admissibles » tant que le plafond n'est pas atteint, puis « dans les $k$ premières ».
  Hors de la tête, les facteurs sont souvent nuls.
- **Propriétés.**
  - Les tirages ont des composantes strictement positives. Pour une agrégation monotone (somme
    pondérée, moyenne géométrique), une unité qui en domine une autre la précède donc sous chaque
    tirage et reçoit un facteur au moins égal.
  - Le facteur est calculé sur des comptes entiers : deux unités placées en tête sous les mêmes
    tirages ont exactement le même facteur, donc le même rang moyen.
  - Les tirages sont partagés avec le quantile de cône et tirés avec la graine du groupe.
- Sur deux lignes identiques, l'égalité de score d'un tirage est départagée par l'ordre des lignes.

## Méthodes par défaut

`DEFAULT_METHODS` contient quinze méthodes.

| Nom | Type | Paramètres principaux | Normalisation | Taille minimale du type |
|---|---|---|---|---|
| `pareto` | `pareto` | $\varepsilon$ = 0,1 MAD, réduction à 0,3, couches | `none` | 2 |
| `pareto_global` | `pareto` | idem sans couches, niveau `global` seul | `none` | 2 |
| `rank_mean` | `rank_mean` | poids égaux | `rank` | 2 |
| `entropy_sum` | `weighted` | entropie, somme | `minmax` | 30 |
| `critic_sum` | `weighted` | CRITIC Spearman et MAD, somme | `minmax` | 30 |
| `auto_sum` | `weighted` | `auto`, somme | `minmax` | 30 |
| `auto_geo` | `weighted` | `auto`, moyenne géométrique | `minmax` | 30 |
| `mpi` | `mpi` | aucun | `minmax` | 3 |
| `topsis_critic` | `topsis` | CRITIC, pôles robustes | `minmax` | 30 |
| `vikor_critic` | `vikor` | CRITIC, $v=0{,}5$ | `minmax` | 30 |
| `bod` | `bod` | région d'assurance, $\rho=4$ | `minmax` | 3 |
| `whitened` | `whitened_projection` | covariance MCD | `standard` | 30 |
| `kantorovich` | `kantorovich` | métriques de la configuration | `quantile_gaussian` | 500 |
| `smaa` | `smaa` | somme pondérée, tête de 10 % plafonnée à 50 | `minmax` | 3 |
| `cone_quantile` | `cone_quantile` | borne basse | `none` | 3 |

Les types `mahalanobis` et `pca_projection` sont disponibles sans figurer dans la liste.

> **Cohérence de la configuration** : aucune méthode par défaut ne nomme de métrique ;
> `kantorovich` s'ajuste sur les `metric_columns` de la configuration (la limite
> `ot_dimension_limit` s'applique à leur nombre). `SynthesisConfig()` s'exécute donc de bout en
> bout. `SynthesisConfig` est validée à sa construction (`validate_synthesis_config`, rejouée par
> `run_synthesis`) : les métriques d'une méthode (`metrics`) doivent figurer dans `metric_columns`,
> les polarités porter sur des métriques configurées avec la valeur $-1$ ou $+1$, `levels`,
> `bootstrap_levels` et les niveaux d'une méthode appartenir à `by_product`, `by_reporter`,
> `global`, `consensus` à `borda`, `copeland`, `kemeny`, `bootstrap_methods` aux noms des méthodes
> configurées, chaque `kind` être inscrit au registre et chaque nom de méthode unique. Sont aussi
> refusées les valeurs qui rendraient un score constant ou un intervalle de rang de largeur nulle :
> - une taille minimale de méthode inférieure à 2 ;
> - une part de tête SMAA hors de $]0,1[$ (`smaa_top_share`, ou `top_share` d'une méthode) ;
> - un plafond qui n'est ni `None` ni un entier $\ge 1$ (`smaa_k`, ou `k`) ;
> - `smaa_n_draws` ou `consensus_top_n` inférieurs à 1 ;
> - `bootstrap_n` inférieur à 2 ;
> - `bootstrap_ci` hors de $]0,1[$ ;
> - un bootstrap demandé pour une méthode sans état ajusté (voir [Déclarer une méthode](#declarer-une-methode)).
>
> Une incohérence lève une `ValueError` qui liste les valeurs admises.

## Déclarer une méthode { #declarer-une-methode }

Une méthode est un dictionnaire que `method_spec_from_mapping` convertit en `MethodSpec` (`name`,
`kind` obligatoires ; `metrics`, `normalization`, `params`, `min_group_size`, `levels`
facultatifs). `METHOD_REGISTRY` associe à chaque `kind` la fabrique de l'estimateur, les
normalisations admissibles et la taille minimale ; `build_method` assemble le pipeline.

```python
from tradestat.trade.aggregation.methods import build_method, method_spec_from_mapping
from tradestat.trade.aggregation.synthesis import SynthesisConfig, run_synthesis

spec = method_spec_from_mapping({
    "name": "critic_sum", "kind": "weighted",
    "params": {"weighting": "critic", "aggregation": "weighted_sum"},
})
config = SynthesisConfig(metric_columns=("HHI", "CDI2", "CDI3"), methods=(spec,))
pipeline = build_method(spec, config)          # orient -> winsorize -> scale -> estimate
scores, fit_diagnostics, report = run_synthesis(df_metrics, config)
```

`scores` contient une ligne par cellule et par méthode, avec par niveau le score, le rang,
l'effectif, l'alerte et les bornes de rang. `fit_diagnostics` conserve notamment les poids ajustés,
le schéma choisi par `auto` et les contrôles du transport.

**Intervalles de rang.** Pour les méthodes citées dans `bootstrap_methods` (aucune par défaut), la
chaîne est réajustée sur 50 rééchantillons puis appliquée à toute la population ; l'intervalle à
90 % des rangs est rapporté (niveaux `by_product` et `by_reporter` par défaut). Il couvre
l'incertitude d'estimation de la méthode, pas l'erreur de mesure des métriques.

Seules les méthodes à état ajusté l'admettent (poids, covariance, transport, ou normalisation
estimée sur le groupe) : la configuration refuse les autres, ainsi que `bootstrap_n` inférieur à 2.
Pour une méthode sans état, le réajustement redonne les mêmes rangs et l'intervalle aurait une
largeur nulle, sans rien dire de la stabilité : c'est le cas de `pareto`, `rank_mean`, `mpi` et
`cone_quantile`, dont les tirages ne dépendent que de la graine du groupe.

**Consensus.** Les règles `borda` (rang moyen) et `copeland` (duels majoritaires) sont ajoutées par
défaut comme pseudo-méthodes `consensus_*` ; `kemeny` (classement médian) est disponible. Elles
portent sur les lignes scorées par toutes les méthodes retenues dans le groupe. Copeland et Kemeny
sont résolus sur les 100 premières unités de Borda, les autres suivant l'ordre de Borda. Le score
d'un consensus est l'opposé de son rang.

Hors de la synthèse multiniveau, `run_aggregation` compare des estimateurs fournis sur une seule
matrice, et `recommended_workflow` enchaîne front de Pareto, SMAA, trois agrégations contrastées,
bootstrap et, si le groupe s'y prête, transport optimal.
