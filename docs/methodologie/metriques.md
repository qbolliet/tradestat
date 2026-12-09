# Métriques de vulnérabilité

## Sens du flux et conventions

Chaque métrique reçoit un argument `flow` : `"import"` (exposition aux fournisseurs, défaut) ou
`"export"` (exposition aux débouchés). Les deux sens sont calculés séparément et distingués par la
colonne de flux (codes 1 et 2 par défaut). **Dans les deux sens, une valeur élevée signifie plus
vulnérable.** Chaque métrique est accompagnée d'une colonne booléenne `{métrique}_ALERT`, vraie si
le score dépasse **strictement** le seuil. Les scores infinis ou manquants ne lèvent pas d'alerte.

## Métriques partenaires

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

## Métriques de réseau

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
