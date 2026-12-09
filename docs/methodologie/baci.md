# Redressement des flux bilatéraux (BACI)

Chaque flux élémentaire (exportateur $i$, importateur $j$, produit $k$, année $t$) peut être
déclaré deux fois : par l'exportateur (valeur FAB) et par l'importateur (généralement CAF).
`run_baci`, dans `tradestat.trade.processing.baci`, en tire une valeur et une quantité uniques,
en base FAB, selon la méthodologie BACI du CEPII. `run_baci_passes` applique la même chaîne par
tranches, à mémoire bornée. Les paramètres sont réunis dans `BaciConfig` (méthode) et
`ComtradeSchema` (noms de colonnes).

## Harmonisation préalable des millésimes du SH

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

## Préparation des flux miroirs

1. **Régime de valorisation des importations** (`infer_import_valuation_regime`), inféré par pays
   et par année : $\text{part CAF}=\sum \mathrm{cifvalue} / \sum(\mathrm{cifvalue}+\mathrm{fobvalue})$.
   Le pays est CAF si la part atteint 0,5, FAB sinon. Sans information, il est réputé CAF.
2. **Flux miroirs** (`build_mirror_flows`) : filtre temporel éventuel ; seules les déclarations
   entre pays individuels sont gardées ; le partenaire Monde et « Other Asia, nes » (490) sont
   écartés ; les « Areas, nes » (899) sont mises de côté ; les paires exclues (Belgique et
   Luxembourg par défaut) sont retirées ; les deux déclarations sont jointes (jointure externe).

## Les six étapes, dans l'ordre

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
