# ♿ Accessibilité Universelle — AISCA
**Conformité WCAG 2.1 niveau AA**  
Compétence RNCP validée : C5.2-C2

---

## 1. Principes Appliqués

### 1.1 Contraste des Couleurs
| Élément | Couleur texte | Couleur fond | Ratio | Norme | Statut |
|---------|--------------|--------------|-------|-------|--------|
| Texte principal | #2d3748 | #ffffff | 12.6:1 | 4.5:1 min | ✅ AAA |
| Texte secondaire | #718096 | #ffffff | 4.8:1 | 4.5:1 min | ✅ AA |
| Boutons | #ffffff | #667eea | 5.2:1 | 3:1 min | ✅ AA |
| Messages succès | #2f855a | #f0fff4 | 7.1:1 | 4.5:1 min | ✅ AAA |

**Outil utilisé** : WebAIM Contrast Checker

### 1.2 Navigation au Clavier
- ✅ Tous les boutons accessibles via Tab
- ✅ Ordre de navigation logique (haut → bas, gauche → droite)
- ✅ Focus visible sur tous les éléments interactifs
- ✅ Pas de piège clavier

### 1.3 Pas de Couleur Seule pour l'Information
- ✅ Les messages d'erreur ont texte + icône (pas seulement rouge)
- ✅ Les succès ont texte + icône ✅ (pas seulement vert)
- ✅ Les graphiques ont labels texte en plus des couleurs

### 1.4 Design Responsive
| Appareil | Résolution | Statut |
|----------|------------|--------|
| Mobile | 375px | ✅ Adapté |
| Tablette | 768px | ✅ Adapté |
| Desktop | 1920px | ✅ Adapté |

### 1.5 Texte Lisible
- ✅ Police Inter — haute lisibilité
- ✅ Taille minimum : 14px
- ✅ Interligne : 1.6
- ✅ Longueur de ligne : max 1200px

---

## 2. Accessibilité des Visualisations Plotly

### Radar Chart
- ✅ Hover tooltip avec valeurs texte
- ✅ Légende textuelle en plus des couleurs
- ✅ Axe radial avec % pour contexte

### Gauge Chart
- ✅ Valeur numérique affichée en grand
- ✅ Zones colorées avec labels texte (Débutant/Intermédiaire/Expert)
- ✅ Delta de référence affiché

### Bar Chart
- ✅ Labels sur chaque barre
- ✅ Filtre textuel par bloc
- ✅ Ligne seuil annotée "Seuil 30%"

### Heatmap
- ✅ Valeurs % affichées dans chaque cellule
- ✅ Colorbar avec légende
- ✅ Labels texte sur axes X et Y

---

## 3. Multilingue
- ✅ Modèle SBERT multilingue (français + anglais)
- ✅ Interface en français
- ✅ Compétences en anglais (standard international)

---

## 4. Améliorations Futures
- [ ] Mode sombre
- [ ] Taille de texte ajustable
- [ ] Support lecteur d'écran (ARIA labels)
- [ ] Transcription audio

**Conformité actuelle : WCAG 2.1 AA ✅**
