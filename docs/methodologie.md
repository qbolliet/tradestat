# Méthodologie de `tradestat`

`tradestat` couvre trois étapes : la réconciliation des déclarations miroirs du commerce
bilatéral, le calcul de métriques de vulnérabilité, puis leur synthèse en scores et en rangs.
Tous les choix méthodologiques sont des arguments. Les valeurs citées ici sont les **valeurs par
défaut du code** ; elles ne sont pas des recommandations universelles.

## Sommaire

1. [Redressement des flux bilatéraux (BACI)](#1-redressement-des-flux-bilatéraux-baci)
2. [Métriques de vulnérabilité](#2-métriques-de-vulnérabilité)
3. [Synthèse multicritère](#3-synthèse-multicritère)
4. [Contrôle de cohérence et lecture des résultats](#4-contrôle-de-cohérence-et-lecture-des-résultats)
5. [Références](#5-références)

---

## 1. Redressement des flux bilatéraux (BACI)

Chaque flux élémentaire (exportateur $i$, importateur $j$, produit $k$, année $t$) peut être
déclaré deux fois : par l'exportateur (valeur FAB) et par l'importateur (généralement CAF).
`run_baci`, dans `tradestat.trade.processing.baci`, en tire une valeur et une quantité uniques,
en base FAB, selon la méthodologie BACI du CEPII. `run_baci_passes` applique la même chaîne par
tranches, à mémoire bornée. Les paramètres sont réunis dans `BaciConfig` (méthode) et
`ComtradeSchema` (noms de colonnes).

### 1.1 Harmonisation préalable des millésimes du SH

`run_baci` ne convertit rien : il exige une nomenclature unique en entrée. La conversion est
assurée en amont par `HsHarmonizer`, à partir de tables de correspondance fournies par l'appelant.

- **Sens descendant** (millésime récent vers ancien), le seul où la table de conversion est une
  fonction. La cible par défaut est le millésime le plus ancien présent.
- Table directe de préférence ; à défaut, chaînage par millésimes intermédiaires, signalé.
- **Ré-agrégation** : valeurs et poids sont sommés ; les quantités sont sommées par unité et seule
  l'unité de plus grande quantité cumulée est conservée.
- **Codes sans correspondance** (`on_unmapped`) : `"raise"` (défaut), `"drop"`, ou `"keep"`
  (mode diagnostic, la sortie reste hétérogène).
- **Millésimes antérieurs à la cible** (`older_vintages`) : `"raise"` (défaut) ou
  `"stable_codes"`, qui reprend les seuls codes strictement inchangés et écarte les autres.
- `harmonize_partner_flows` applique les mêmes règles aux flux par partenaire.

Un code récent qui recouvre plusieurs codes anciens reçoit un seul code cible, désigné par la
table : **toute la valeur** y est affectée, sans clé de répartition. De même, lorsqu'un groupe
agrégé mêle plusieurs unités, la quantité est partielle alors que la valeur est complète.

### 1.2 Préparation des flux miroirs

1. **Régime de valorisation des importations** (`infer_import_valuation_regime`), inféré par pays
   et par année : $\text{part CAF}=\sum \mathrm{cifvalue} / \sum(\mathrm{cifvalue}+\mathrm{fobvalue})$.
   Le pays est CAF si la part atteint 0,5, FAB sinon. Sans information, il est réputé CAF.
2. **Flux miroirs** (`build_mirror_flows`) : filtre temporel éventuel ; seules les déclarations
   entre pays individuels sont gardées ; le partenaire Monde et « Other Asia, nes » (490) sont
   écartés ; les « Areas, nes » (899) sont mises de côté ; les paires exclues (Belgique et
   Luxembourg par défaut) sont retirées ; les deux déclarations sont jointes (jointure externe).

### 1.3 Les six étapes, dans l'ordre

**Étape 1. Conversion des quantités en tonnes** (`TonnageConverter`). Pour chaque côté, dans
l'ordre : le poids net s'il est positif (`prefer_netwgt=True` ; sinon le poids net n'est pas
utilisé) ; la quantité multipliée par un facteur connu (kg et tonnes) ; la quantité multipliée par
un taux estimé pour le couple (produit, unité). Ce taux est la moyenne, sur les flux miroirs où
l'autre côté est connu en tonnes, du rapport tonnes / quantité. Il n'est retenu que si au moins 10
observations existent et si leur écart-type est inférieur à 2,5. Sinon la quantité est abandonnée
et la valeur conservée.

**Étape 2. Taux de fret par équation de gravité** (`CifGravityModel`). Sur les flux déclarés des
deux côtés avec valeur et tonnage positifs, avec $UV = V/Q$ :

$$\ln\frac{UV^{m}_{ijkt}}{UV^{x}_{ijkt}} = \beta_0 + \beta_1 \ln d_{ij} + \beta_2 (\ln d_{ij})^2
+ \beta_3 \mathrm{contig}_{ij} + \beta_4 \mathrm{encl}_i + \beta_5 \mathrm{encl}_j
+ \beta_6 \ln UV^{k} + \gamma_t + \varepsilon_{ijkt}$$

$UV^{k}$ est la valeur unitaire médiane mondiale du produit (les deux côtés, toutes années). La
distance, la contiguïté et l'enclavement viennent des tables CEPII. L'estimation est empilée sur
toutes les années, par moindres carrés pondérés avec le poids $\min(Q_x,Q_m)/\max(Q_x,Q_m)$. Les
observations de distance de Cook supérieure ou égale à $4/n$ sont retirées avant la réestimation.
Le taux de fret prédit est $\hat\tau = \exp(X\hat\beta) - 1$.

**Étape 3. Passage en FAB des importations** (`Fobizer`) : $V^{m,\mathrm{FAB}} = V^{m}/(1+\hat\tau)$.

- Pays déclarant FAS (Canada par défaut) : correction conservée seulement si elle réduit
  $\lvert\ln(V^x/V^m)\rvert$ ; sans déclaration miroir, elle est abandonnée.
- Hors FAS, importateur au régime FAB : aucune correction.
- Sinon : correction systématique, sauf si le taux n'est pas prédictible.

**Étape 4. Qualité de déclaration** (`ReportingQualityModel`), estimée séparément pour les valeurs
et les quantités. La distance de déclaration $RD = \lvert\ln(V_i/V_j)\rvert$ est décomposée par une
ANOVA pondérée par $\ln(V^x + V^{m,\mathrm{FAB}})$, avec effets exportateur, importateur et année,
l'effet produit étant absorbé. Les effets pays sont recentrés à somme nulle. Pour l'effet $LS_c$
d'un pays et son écart-type robuste $se_c$ :

$$\hat\sigma_c = \max\left(0,\ \frac{\pi}{2}\left(LS_c - \min_{c'} LS_{c'} - 2\,se_c\right)\right)$$

Un plancher strictement positif est ensuite appliqué : 0,1 fois la médiane des $\hat\sigma$
positifs. Il évite qu'un pays reçoive un poids exactement égal à 1.

**Étape 5. Réconciliation** (`MirrorReconciler`). Avec $E(\sigma)=e^{\sigma^2}(e^{\sigma^2}-1)$ :

$$\hat V = w\,V^{x} + (1-w)\,V^{m,\mathrm{FAB}}, \qquad w = \frac{E(\sigma_j)}{E(\sigma_i)+E(\sigma_j)}$$

$\sigma_i$ est celui de l'exportateur, $\sigma_j$ celui de l'importateur ; $w=0{,}5$ si les deux
variances sont nulles. Un flux à déclaration unique est conservé tel quel. Un pays absent de
l'estimation reçoit le $\hat\sigma$ médian.

**Étape 6. Réaffectation des « Areas, nes »** (`AreaNesReallocator`, optionnelle, `apply_nes`).
Pour chaque (exportateur, produit, année) :

- si l'exportateur sous-déclare sur les miroirs complets, le manque, plafonné par la valeur
  « nes », est réparti au prorata des manques par partenaire ;
- la réaffectation du groupe n'est gardée que si elle réduit $\sum\lvert\ln(V^x/V^m)\rvert$ ;
- seule la fraction $w$ du montant ajouté atteint la valeur réconciliée ;
- le résidu est considéré comme déjà compté dans les importations sans miroir export, et son
  excédent éventuel, sans partenaire identifiable, est écarté.

C'est l'étape la plus heuristique. La sortie contient `reconciled_value` et
`reconciled_quantity` (éventuellement manquante) par (exportateur, importateur, produit, année).
`BaciReport` rassemble les diagnostics de chaque étape.

---

## 2. Métriques de vulnérabilité

### 2.1 Sens du flux et conventions

Chaque métrique reçoit un argument `flow` : `"import"` (exposition aux fournisseurs, défaut) ou
`"export"` (exposition aux débouchés). Les deux sens sont calculés séparément et distingués par la
colonne de flux (codes 1 et 2 par défaut). **Dans les deux sens, une valeur élevée signifie plus
vulnérable.** Chaque métrique est accompagnée d'une colonne booléenne `{métrique}_ALERT`, vraie si
le score dépasse **strictement** le seuil. Les scores infinis ou manquants ne lèvent pas d'alerte.

### 2.2 Métriques partenaires

Une cellule est un (fréquence, déclarant, produit, flux, indicateur, période). On note $M$ et $X$
les importations et exportations, `WORLD` le total tous partenaires et `EXT` l'agrégat extra-UE.

| Métrique (classe) | Import | Export | Seuil |
|---|---|---|---|
| `HHI` (`HerfindahlHirschmanIndex`) | $\sum_p (M_p/M_{\mathrm{WORLD}})^2$ | $\sum_p (X_p/X_{\mathrm{WORLD}})^2$ | 0,5 |
| `CDI2` (`ConcentrationDependencyIndex2`) | $M_{\mathrm{EXT}}/M_{\mathrm{WORLD}}$ | $X_{\mathrm{EXT}}/X_{\mathrm{WORLD}}$ | 0,5 |
| `CDI3` (`ConcentrationDependencyIndex3`) | $M_{\mathrm{EXT}}/X_{\mathrm{WORLD}}$ | $X_{\mathrm{EXT}}/M_{\mathrm{WORLD}}$ | 1,0 |

- `HHI` mesure la concentration géographique. La somme porte sur les partenaires individuels : les
  codes `WORLD`, `QW` et tout code contenant `_` sont traités comme des agrégats. $1/HHI$ se lit
  comme un nombre effectif de partenaires.
- `CDI2` mesure la part des fournisseurs, ou des débouchés, extra-européens. Pour l'Union prise
  comme déclarant, elle vaut 1 par construction : à exclure de la synthèse.
- `CDI3` croise les deux flux. À l'import, un rapport supérieur à 1 suggère une substitution
  difficile par la production domestique. Sa version export est définie **par analogie**, sans
  ancrage dans la littérature.
- Une cellule privée de l'agrégat nécessaire n'est pas scorée.

### 2.3 Métriques de réseau

Elles portent sur le graphe mondial d'un produit, pour une cellule (nomenclature, produit, année),
à partir des flux réconciliés. Elles ne dépendent pas d'un pays déclarant. Soit $w_{ij}$ la valeur
exportée par $i$ vers $j$.

**Risque de centralité**, `CENTRALITY_RISK` (`WeightedOutdegreeCentralityRisk`). À l'import :

$$C_i^{\mathrm{out}} = \sum_j \frac{w_{ij}}{\langle w_{\cdot j}\rangle}, \qquad
\text{score} = \text{écart-type}_i\left(C_i^{\mathrm{out}}\right)$$

$\langle w_{\cdot j}\rangle$ est la valeur moyenne des flux entrants de $j$. À l'export, on
transpose : $C_j^{\mathrm{in}} = \sum_i w_{ij}/\langle w_{i\cdot}\rangle$. L'écart-type est celui de
l'échantillon (manquant avec une seule contrepartie). Seuil 2,5.

**Concentration mondiale**, `WORLD_HHI` (`WorldExportConcentration`) : $\sum_i s_i^2$, où $s_i$ est
la part du pays $i$ dans les exportations mondiales (import) ou les importations mondiales
(export). Seuil 0,5.

**Clustering pondéré de Barrat**, `CLUSTERING_W` (`WeightedClusteringCoefficient`). Sur le graphe
non orienté de poids $\omega_{ij}=w_{ij}+w_{ji}$ et d'adjacence $a_{ij}$, avec $k_i$ le degré et
$s_i$ la force :

$$CC_i = \frac{1}{s_i(k_i-1)} \sum_{j,h} \frac{\omega_{ij}+\omega_{ih}}{2}\, a_{ij}a_{ih}a_{jh}$$

Le score est la moyenne sur les nœuds de degré au moins 2. Seuil 0,5 (convention).

**Diamètre**, `DIAMETER` (`NetworkDiameter`) : plus long des plus courts chemins, en nombre
d'arêtes, dans la **plus grande composante connexe**. Seuil 4 (convention). Clustering et diamètre
élevés ensemble suggèrent des blocs commerciaux distincts. Les deux sont identiques dans les deux
sens et manquants sous 3 pays.

**Point de défaillance unique**, `SPOF` (`SinglePointOfFailureRisk`) : moyenne des percentiles de
`CENTRALITY_RISK` et de `WORLD_HHI`, pris parmi les produits de même nomenclature, année et sens.
Le score est dans $]0,1]$. Seuil 0,9 (convention).

**Groupe de SPOF**, `SPOF_DECILE` (`SinglePointOfFailureDecile`) :
$\lceil 10 \times SPOF \rceil$, borné à $[1,10]$. Seuil 9, donc seul le groupe 10 est signalé. Ces
groupes découpent l'échelle du score : ils **n'ont pas des effectifs égaux**.

Les lectures export des métriques orientées (demande mondiale concentrée, acheteurs centraux) sont
proposées par analogie ; le seuil de 2,5 y est transposé sans calibrage propre. `SPOF` est un
percentile relatif : il désigne les produits les plus exposés d'une année, pas un niveau absolu.

---

## 3. Synthèse multicritère

La synthèse (`tradestat.trade.aggregation`) transforme une matrice $X$ de $n$ unités par $d$
métriques en un score et un rang par unité. Aucune pondération a priori n'existe dans $\mathbb{R}^d$ :
chaque méthode apporte sa propre hypothèse, d'où l'intérêt d'en comparer plusieurs.

### 3.1 Unités, contextes, groupes et niveaux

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

### 3.2 Conventions

- Un **score élevé** signifie plus vulnérable ; le **rang 1 désigne l'unité la plus vulnérable**.
- Les ex æquo reçoivent le rang moyen (`rank_ties="average"`).
- Les métriques à polarité négative sont déclarées par `polarities` et changées de signe
  (`PolarityOrienter`). Les métriques de la section 2 ont toutes une polarité positive. Une
  polarité mal déclarée inverse la contribution d'une métrique sans erreur visible.

### 3.3 Dominance et propriétés attendues

$x_i$ **domine** $x_k$ si $x_{ij}\ge x_{kj}$ pour tout $j$, avec au moins une inégalité stricte.
Une synthèse est *monotone* si elle ne classe jamais une unité dominée devant celle qui la domine
(faiblement si elle admet l'égalité). Elle est *compensatoire* si une métrique faible peut être
rachetée par une métrique forte.

### 3.4 Prétraitement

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

### 3.5 Valeurs manquantes et tailles de groupe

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

### 3.6 Ordres partiels et fronts de Pareto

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

### 3.7 Pondérations endogènes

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

### 3.8 Fonctions d'agrégation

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

### 3.9 Score de Kantorovich orienté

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

### 3.10 Exploration de l'espace des poids (SMAA)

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

### 3.11 Méthodes par défaut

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
> - un bootstrap demandé pour une méthode sans état ajusté (section 3.12).
>
> Une incohérence lève une `ValueError` qui liste les valeurs admises.

### 3.12 Déclarer une méthode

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

---

## 4. Contrôle de cohérence et lecture des résultats

`run_coherence(df_metrics, df_scores, synthesis_config, CoherenceConfig())` reprend les mêmes
contextes et groupes et produit une table longue de diagnostics. Il utilise les lignes complètes
sur **toutes** les métriques configurées, après orientation. Une statistique non définie n'est pas
écrite.

### 4.1 Cohérence des métriques (famille `metrics`)

| Statistique | Lecture |
|---|---|
| `spearman`, `kendall_tau_b`, `mean_abs_rho` | redondance entre métriques |
| `kendall_w` | accord d'ensemble des classements par métrique |
| `kmo`, `bartlett_p`, `axis1_share` | pertinence d'une lecture factorielle ; un KMO sous 0,5 la fragilise |
| `pareto_front_share` | part des unités non dominées |
| `pareto_front_share_expected` | $(\ln n)^{d-1}/((d-1)!\,n)$, référence asymptotique sous indépendance |

Une part du front très inférieure à la référence indique des métriques redondantes ; très
supérieure, des métriques qui s'opposent.

### 4.2 Cohérence des synthèses (famille `methods`)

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
| `smaa_confidence_share` | part des cellules dont le facteur SMAA atteint 0,5 ; au plus $2\,k_{\text{eff}}/n$, soit environ $2q$ hors plafond (section 3.10) |
| `ellipticity_tau_proj`, `ellipticity_tau_rank` | apport du transport par rapport à ses analogues linéaires |

**Ordre de lecture conseillé** : violations de dominance, puis `kendall_w` et `disputed_share`,
puis les familles de méthodes. Les cellules litigieuses sont celles qui appellent un examen
individuel : le désaccord dit ce que le résultat doit au choix de méthode.

### 4.3 Limites et pièges

- **Violation de dominance.** Une inversion stricte contredit toutes les métriques à la fois.
  Attendue pour les méthodes non monotones (section 3.8), elle signale ailleurs un problème de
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

---

## 5. Références

### Redressement et métriques de réseau

- Barrat, A., Barthélemy, M., Pastor-Satorras, R. et Vespignani, A. (2004). The Architecture of
  Complex Weighted Networks. *Proceedings of the National Academy of Sciences*, 101(11),
  3747-3752. doi:10.1073/pnas.0400039101
- Gaulier, G. et Zignago, S. (2010). *BACI: International Trade Database at the Product-Level. The
  1994-2007 Version*. CEPII Working Paper 2010-23.

### Contexte applicatif et indicateurs composites

- Arjona, R., Connell, W. et Herghelegiu, C. (2023). *An Enhanced Methodology to Monitor the EU's
  Strategic Dependencies and Vulnerabilities*. Single Market Economics Papers WP2023/14, European
  Commission, Joint Research Centre.
- Bonneau, C. et Nakaa, M. (2020). *Vulnérabilité des approvisionnements français et européens*.
  Trésor-Éco 274, Direction générale du Trésor.
- Jaravel, X. et Méjean, I. (2021). *Quelle stratégie de résilience dans la mondialisation ?* Note
  du CAE 64, Conseil d'analyse économique.
- Korniyenko, Y., Pinat, M. et Dew, B. (2017). *Assessing the Fragility of Global Trade: The Impact
  of Localized Supply Shocks Using Network Analysis*. IMF Working Paper WP/17/30.
- Nardo, M., Saisana, M., Saltelli, A., Tarantola, S., Hoffmann, A. et Giovannini, E. (2008).
  *Handbook on Constructing Composite Indicators: Methodology and User Guide*. OECD Publishing.
  doi:10.1787/9789264043466-en

### Ordres partiels et fronts de Pareto

- Brüggemann, R. et Patil, G. P. (2011). *Ranking and Prioritization for Multi-indicator Systems*.
  Springer. doi:10.1007/978-1-4419-8477-7
- Deb, K., Pratap, A., Agarwal, S. et Meyarivan, T. (2002). A Fast and Elitist Multiobjective
  Genetic Algorithm: NSGA-II. *IEEE Transactions on Evolutionary Computation*, 6(2), 182-197.
  doi:10.1109/4235.996017
- Goldberg, D. E. (1989). *Genetic Algorithms in Search, Optimization and Machine Learning*.
  Addison-Wesley.
- Hamel, A. H. et Kostner, D. (2018). Cone Distribution Functions and Quantiles for Multivariate
  Random Variables. *Journal of Multivariate Analysis*, 167, 97-113.
  doi:10.1016/j.jmva.2018.04.004
- Laumanns, M., Thiele, L., Deb, K. et Zitzler, E. (2002). Combining Convergence and Diversity in
  Evolutionary Multiobjective Optimization. *Evolutionary Computation*, 10(3), 263-282.
  doi:10.1162/106365602760234108

### Pondérations et agrégation

- Bartlett, M. S. (1951). The Effect of Standardization on a $\chi^2$ Approximation in Factor
  Analysis. *Biometrika*, 38(3-4), 337-344. doi:10.1093/biomet/38.3-4.337
- Charnes, A., Cooper, W. W. et Rhodes, E. (1978). Measuring the Efficiency of Decision Making
  Units. *European Journal of Operational Research*, 2(6), 429-444.
  doi:10.1016/0377-2217(78)90138-8
- Cherchye, L., Moesen, W., Rogge, N. et Van Puyenbroeck, T. (2007). An Introduction to 'Benefit of
  the Doubt' Composite Indicators. *Social Indicators Research*, 82(1), 111-145.
  doi:10.1007/s11205-006-9029-7
- Diakoulaki, D., Mavrotas, G. et Papayannakis, L. (1995). Determining Objective Weights in
  Multiple Criteria Problems: The CRITIC Method. *Computers & Operations Research*, 22(7), 763-770.
  doi:10.1016/0305-0548(94)00059-H
- Hwang, C.-L. et Yoon, K. (1981). *Multiple Attribute Decision Making: Methods and Applications*.
  Springer. doi:10.1007/978-3-642-48318-9
- Kaiser, H. F. (1958). The Varimax Criterion for Analytic Rotation in Factor Analysis.
  *Psychometrika*, 23(3), 187-200. doi:10.1007/BF02289233
- Kaiser, H. F. (1974). An Index of Factorial Simplicity. *Psychometrika*, 39(1), 31-36.
  doi:10.1007/BF02291575
- Ledoit, O. et Wolf, M. (2004). A Well-Conditioned Estimator for Large-Dimensional Covariance
  Matrices. *Journal of Multivariate Analysis*, 88(2), 365-411. doi:10.1016/S0047-259X(03)00096-4
- Mahalanobis, P. C. (1936). On the Generalised Distance in Statistics. *Proceedings of the
  National Institute of Sciences of India*, 2(1), 49-55.
- Mazziotta, M. et Pareto, A. (2016). On a Generalized Non-compensatory Composite Index for
  Measuring Socio-economic Phenomena. *Social Indicators Research*, 127(3), 983-1003.
  doi:10.1007/s11205-015-0998-2
- Nicoletti, G., Scarpetta, S. et Boylaud, O. (2000). *Summary Indicators of Product Market
  Regulation with an Extension to Employment Protection Legislation*. OECD Economics Department
  Working Papers 226. doi:10.1787/215182844604
- Opricovic, S. et Tzeng, G.-H. (2004). Compromise Solution by MCDM Methods: A Comparative Analysis
  of VIKOR and TOPSIS. *European Journal of Operational Research*, 156(2), 445-455.
  doi:10.1016/S0377-2217(03)00020-1
- Rousseeuw, P. J. et Van Driessen, K. (1999). A Fast Algorithm for the Minimum Covariance
  Determinant Estimator. *Technometrics*, 41(3), 212-223. doi:10.1080/00401706.1999.10485670
- Shannon, C. E. (1948). A Mathematical Theory of Communication. *Bell System Technical Journal*,
  27(3), 379-423. doi:10.1002/j.1538-7305.1948.tb01338.x

### Transport optimal et prédiction conforme

- Chernozhukov, V., Galichon, A., Hallin, M. et Henry, M. (2017). Monge-Kantorovich Depth,
  Quantiles, Ranks and Signs. *The Annals of Statistics*, 45(1), 223-256. doi:10.1214/16-AOS1450
- Cuturi, M. (2013). Sinkhorn Distances: Lightspeed Computation of Optimal Transport. *Advances in
  Neural Information Processing Systems 26*, 2292-2300.
- Cuturi, M., Meng-Papaxanthos, L., Tian, Y., Bunne, C., Davis, G. et Teboul, O. (2022). Optimal
  Transport Tools (OTT): A JAX Toolbox for all things Wasserstein. arXiv:2201.12324.
- Hallin, M., del Barrio, E., Cuesta-Albertos, J. et Matrán, C. (2021). Distribution and Quantile
  Functions, Ranks and Signs in Dimension $d$: A Measure Transportation Approach. *The Annals of
  Statistics*, 49(2), 1139-1165. doi:10.1214/20-AOS1996
- Lei, J., G'Sell, M., Rinaldo, A., Tibshirani, R. J. et Wasserman, L. (2018). Distribution-Free
  Predictive Inference for Regression. *Journal of the American Statistical Association*, 113(523),
  1094-1111. doi:10.1080/01621459.2017.1307116
- Peyré, G. et Cuturi, M. (2019). Computational Optimal Transport. *Foundations and Trends in
  Machine Learning*, 11(5-6), 355-607. doi:10.1561/2200000073
- Pooladian, A.-A. et Niles-Weed, J. (2021). Entropic Estimation of Optimal Transport Maps.
  arXiv:2109.12004.
- Vovk, V., Gammerman, A. et Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer.
  doi:10.1007/b106715

### Comparaison de classements, consensus, incertitude

- de Borda, J.-C. (1781). Mémoire sur les élections au scrutin. *Histoire de l'Académie Royale des
  Sciences*, 657-665.
- Copeland, A. H. (1951). *A 'Reasonable' Social Welfare Function*. University of Michigan, Seminar
  on Applications of Mathematics to the Social Sciences.
- Efron, B. et Tibshirani, R. J. (1994). *An Introduction to the Bootstrap*. Chapman & Hall/CRC.
  doi:10.1201/9780429246593
- Goldstein, H. et Spiegelhalter, D. J. (1996). League Tables and Their Limitations. *Journal of
  the Royal Statistical Society: Series A*, 159(3), 385-443. doi:10.2307/2983325
- Kemeny, J. G. (1959). Mathematics without Numbers. *Daedalus*, 88(4), 577-591.
- Kendall, M. G. (1948). *Rank Correlation Methods*. Charles Griffin.
- Lahdelma, R., Hokkanen, J. et Salminen, P. (1998). SMAA: Stochastic Multiobjective Acceptability
  Analysis. *European Journal of Operational Research*, 106(1), 137-143.
  doi:10.1016/S0377-2217(97)00163-X
- Lahdelma, R. et Salminen, P. (2001). SMAA-2: Stochastic Multicriteria Acceptability Analysis for
  Group Decision Making. *Operations Research*, 49(3), 444-454. doi:10.1287/opre.49.3.444.11220
- Vigna, S. (2015). A Weighted Correlation Index for Rankings with Ties. *Proceedings of the 24th
  International Conference on World Wide Web*, 1166-1176. doi:10.1145/2736277.2741088
- Webber, W., Moffat, A. et Zobel, J. (2010). A Similarity Measure for Indefinite Rankings. *ACM
  Transactions on Information Systems*, 28(4), 1-38. doi:10.1145/1852102.1852106
- Xie, M., Singh, K. et Zhang, C.-H. (2009). Confidence Intervals for Population Ranks in the
  Presence of Ties and Near Ties. *Journal of the American Statistical Association*, 104(486),
  775-788. doi:10.1198/jasa.2009.0142
