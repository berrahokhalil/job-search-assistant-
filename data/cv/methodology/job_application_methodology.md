# Job Application Methodology — Khalil Berraho
> Méthodologie complète extraite de la session de travail. Réutilisable dans toute nouvelle conversation.

---

## 1. Vue d'ensemble

**Objectif global** : Maximiser les chances de passer les filtres ATS et de convaincre un recruteur humain, en adaptant le CV et la lettre de motivation à chaque offre spécifique — sans jamais mentir ni inventer des expériences.

**Logique générale** :
- Le CV de base est un document "maître" conservé intact.
- Pour chaque offre, on crée une version dérivée avec des micro-ajouts ATS ciblés.
- La cover letter suit une structure fixe en 4 paragraphes, personnalisée à chaque entreprise.
- Le principe fondamental : **reformuler ce qui a réellement été fait, jamais inventer**.

---

## 2. Analyse d'une offre d'emploi

### Comment analyser une offre
1. Lire l'intégralité de l'offre, pas seulement le titre.
2. Identifier les **missions exactes** décrites (verbes d'action utilisés par l'entreprise).
3. Repérer les **mots-clés techniques** (langages, frameworks, méthodes).
4. Repérer les **mots-clés soft skills** (curiosité, rigueur, autonomie, communication…).
5. Identifier le **titre exact du poste** pour l'utiliser dans le header du CV.
6. Détecter les **exigences spécifiques** mentionnées (rythme d'alternance, visa, etc.).

### Extraction des mots-clés importants
- **Techniques** : Python, SQL, LangChain, LLM, RAG, MLOps, Git, Docker, PyTorch…
- **Méthodologiques** : POC, pipeline, industrialisation, déploiement, monitoring…
- **Business** : cas d'usage, impact métier, parties prenantes, restitution, KPIs…
- **Soft skills** : rigueur, curiosité, autonomie, force de proposition, adaptabilité…

### Identification des compétences prioritaires
- Les compétences mentionnées **plusieurs fois** dans l'offre = priorité maximale.
- Les compétences dans la section **"profil recherché"** > celles dans les missions.
- Les **outils nommément cités** (ex : LangChain, Anthropic, Databricks) = à intégrer si maîtrisés.

### Détection des exigences ATS
- Le titre exact du poste doit apparaître dans le header du CV.
- Les mots-clés techniques doivent apparaître **naturellement** dans les bullet points.
- Éviter les tableaux, colonnes multiples, images — format LaTeX simple.

---

## 3. Méthodologie d'adaptation du CV (ATS Friendly)

### 3.1 Principes généraux

**Règles fondamentales** :
- **Ne jamais changer le contenu réel des expériences** — seulement reformuler.
- **Ne jamais inventer** une expérience, un outil ou une mission non réalisée.
- Ajouter des mots-clés **naturellement** dans les bullet points existants.
- Le CV doit toujours tenir sur **une seule page**.
- Utiliser le **titre exact** de l'offre dans le header.

**Ce qu'il faut éviter** :
- Inventer des réalisations (ex : "chatbot" si aucun chatbot n'a été créé).
- Ajouter des outils non maîtrisés dans les skills.
- Répéter le même bullet point reformulé sans valeur ajoutée.
- Dépasser une page.
- Modifier le contenu du CV de base sans raison liée à l'offre.

### 3.2 Process step-by-step

**Étape 1 — Analyse de l'offre**
- Extraire les 5-10 mots-clés les plus importants.
- Identifier les 3-4 missions principales.
- Noter le titre exact du poste.

**Étape 2 — Mapping compétences ↔ expérience**
- Pour chaque mot-clé de l'offre, trouver **où dans le CV existant** il peut être intégré naturellement.
- Priorité : OPALEAN > DXC > Projets > Activités.
- Ne pas forcer un mot-clé qui n'a aucun lien avec l'expérience réelle.

**Étape 3 — Réécriture des bullet points**
- Prendre le bullet existant et **reformuler** pour intégrer le vocabulaire de l'offre.
- Exemple :
  - Avant : *"Développement d'un prototype Python pour la prise de décision logistique."*
  - Après (pour Generali) : *"Développement et déploiement d'un prototype Python ; automatisation et supervision des résultats."*
- Maximum 1-2 mots/phrases ajoutés par bullet — pas de réécriture complète.

**Étape 4 — Optimisation des mots-clés**
- Ajouter `(Python, SQL)` après une mention de base de données si SQL est demandé.
- Mentionner les librairies explicitement si l'offre les cite (ex : pandas, numpy, scikit-learn).
- Intégrer LangChain/LangGraph dans les skills si l'offre mentionne LLM/IA générative.

**Étape 5 — Ajustement du titre / résumé**
- Header : `Recherche : Alternance [TITRE EXACT] à partir de [DATE]`
- Si l'offre précise une date de début différente (ex : juillet 2026), l'utiliser.
- Si l'offre demande de préciser le rythme d'alternance, l'ajouter dans le header.

### 3.3 Transformation du CV — Exemples de reformulations

| Original | Reformulé pour | Reformulation |
|----------|---------------|---------------|
| "Exploitation de la base OPATRACE pour identifier des opportunités" | Generali | "Exploitation de la base OPATRACE (SQL, Python) ; implémentation de démarches exploratoires de traitement de la donnée" |
| "Intégration de techniques d'IA pour la détection d'anomalies" | DXC → BPCE | "Mise en place d'un POC d'IA générative : intégration d'un LLM via API pour la détection d'anomalies" |
| "Extraction de données, classification et recommandations" | PwC | "Extraction de données (SQL), scoring et classification (Scikit-learn) ; recommandations personnalisées" |
| "Pipeline de segmentation et classification" | General | "Pipeline de segmentation et classification par transfer learning (ResNet, EfficientNet / PyTorch)" |

### 3.4 Règles d'écriture

**Ton** : Professionnel, précis, factuel. Pas de superlatifs.

**Structure des phrases** : Action verb + objet + contexte/résultat (quand applicable).

**Verbes d'action fréquemment utilisés** :
- Conception, Exploitation, Implémentation, Développement, Intégration
- Extraction, Traitement, Visualisation, Analyse, Contribution
- Présentation, Restitution, Documentation, Collaboration

**Format LaTeX** :
```
\begin{itemize}[leftmargin=1.2em, topsep=0pt, itemsep=-1pt, parsep=0pt]
  \item Verbe d'action + description honnête + mots-clés ATS naturels.
\end{itemize}
```

---

## 4. Méthodologie de rédaction de cover letter

### 4.1 Structure utilisée (4 paragraphes fixes)

**§1 — Positionnement sobre** (2 lignes max)
> "Élève ingénieur en [spécialité] à Polytech Lille, dans le cadre d'un double diplôme international, je vous adresse ma candidature pour [poste exact] au sein de [entreprise]."

**§2 — Pourquoi EUX** (3-4 lignes)
- Ce qui distingue cette entreprise (mission, valeurs, impact, taille, secteur).
- Pourquoi ce contexte spécifique motive le candidat.
- Lien géographique si pertinent (ex : Lille, Seclin, Villeneuve-d'Ascq).
- **Zéro contenu technique** — uniquement la vision et l'impact.

**§3 — Pourquoi CE POSTE** (3-4 lignes)
- Les missions spécifiques qui attirent.
- La dimension transverse ou unique du rôle.
- Ce qui différencie ce poste des autres.
- **Nommer précisément 2-3 éléments de l'offre** (ex : RAG, MLOps, veille scientifique).

**§4 — Pourquoi MOI** (3-4 lignes)
- Phrase signature : *"je ne se contente pas de fonctionner sous pression : je performe"*
- Qualités correspondant à celles demandées dans l'offre (curiosité, rigueur, autonomie).
- Phrase finale : *"[Entreprise] représente précisément le terrain fertile sur lequel je veux construire mon expertise."*

**Closing** (2 lignes) :
> "Disponible à partir de [date], je serais honoré de pouvoir vous présenter ma candidature lors d'un entretien."

### 4.2 Logique de personnalisation

**Comment l'offre est intégrée** :
- §3 : nommer précisément les missions (ex : "RAG, agents autonomes, veille R&D").
- Reprendre 1-2 formulations exactes de l'offre (ex : "un vrai rôle, pas de la figuration" pour Mondial Relay).
- Citer les outils mentionnés si maîtrisés (ex : "Claude" pour Mondial Relay/Anthropic).

**Comment l'entreprise est mentionnée** :
- §2 : montrer une connaissance au-delà du nom (chiffres, mission, culture, engagement).
- Mentionner quelque chose de non-évident (ex : certification B Corp pour Tikamoon, HappyIndex pour Converteo).
- Lien géographique quand pertinent.

**Comment les expériences sont reliées** :
- §3 : faire le lien entre les missions du poste et le profil sans entrer dans le détail technique.
- Pas de liste d'expériences — narration fluide.

### 4.3 Style et ton

- **Formalité** : Élevée mais pas rigide. Phrases complètes, sans familiarité.
- **Type de phrases** : Assertions courtes + développement. Pas de bullet points.
- **Longueur** : 4 paragraphes, environ 300-400 mots total. Une page maximum.
- **Langue** : Français pour les offres françaises, Anglais pour les offres internationales.

**Erreurs à éviter** :
- Parler de technical skills dans la lettre (le CV fait ce travail).
- Utiliser des tirets `---` dans le corps du texte (les supprimer si présents).
- Commencer chaque paragraphe par "Je".
- Être trop générique sans nommer l'entreprise ou le poste spécifiquement.

### 4.4 Templates implicites — Patterns récurrents

**Phrase d'ouverture du §2 (pattern)** :
> "[Entreprise] est, à mes yeux, bien plus qu'[description générique]. C'est [ce qui la distingue vraiment]."

**Phrase de transition §2→§3** :
> "C'est précisément le type d'environnement dans lequel je sais que je peux donner le meilleur de moi-même."

**Ouverture du §3 (pattern)** :
> "Ce qui m'attire dans ce poste, c'est [élément transverse/unique]. Ce n'est pas [description négative banale] — c'est [description positive valorisante]."

**Phrase signature du §4 (invariable)** :
> "Je suis quelqu'un qui ne se contente pas de fonctionner sous pression : je performe."

**Clôture du §4 (pattern)** :
> "[Entreprise] représente précisément le terrain fertile sur lequel je veux construire mon expertise — et donner le meilleur de moi-même."

---

## 5. Prompting / Instructions implicites

### Règles données au fil de la conversation

1. **Ne jamais mentir** : *"N'ajoutez pas des choses que je n'ai pas faites."*
2. **Contenu intact** : Le contenu du CV de base ne change jamais — seule la formulation ATS change.
3. **Micro-ajouts seulement** : Maximum 1-2 mots/phrases ajoutés par bullet point.
4. **Zéro technique en cover letter** : *"On ne parle pas du technique, juste pourquoi ce poste me plaît, pourquoi l'entreprise, pourquoi moi."*
5. **Retirer les `---`** : Les tirets longs dans les lettres doivent être supprimés si demandé.
6. **Format LaTeX** : Toujours livrer en `.tex`, tenir sur une page.
7. **Taille/marges** : Agir uniquement sur mise en forme (font, marges, linespread, itemsep) pour tenir sur une page — jamais supprimer du contenu.
8. **Future tense pour OPALEAN** : Stage futur → "will design" en anglais, ou formulation neutre en français.
9. **Portfolio** : `https://khalil-berraho.netlify.app` — à ajouter dans le header si l'offre apprécie les portfolios.
10. **Rythme alternance** : À préciser dans le header si l'offre le demande explicitement.

---

## 6. Patterns récurrents

### Formulations fréquemment utilisées

**OPALEAN → ATS** :
- `(SQL, Python)` ajouté après la mention de la base OPATRACE
- "KPIs de suivi d'activité" / "tableaux de bord" / "restitution aux équipes métiers"
- "documentation des solutions" / "présentation de l'avancement"

**DXC → ATS** :
- "LLM via API" → "IA générative" / "POC d'IA générative" / "Claude API"
- "industrialisation des traitements" / "pipelines de données"
- "contrôles automatisés" / "data quality"

**FIFA → ATS** :
- "analyse exploratoire" → ajouter "feature engineering" / "sélection des datasets" si ML demandé
- "comparaisons inter-années" → "benchmarking" en anglais
- "séparées hommes/femmes" → "analyse séparée" (condensé)

**CareerLens → ATS** :
- "NLP (Apache OpenNLP)" → "extraction de mots-clés, recherche sémantique"
- "WEKA" → "algorithmes supervisés et non supervisés"
- "interface graphique (Swing)" → supprimé si pas utile / condensé

**Virtual TabaDul → ATS** :
- "compétences linguistiques et interculturelles" → adapter selon offre :
  - Consulting : "communication interdisciplinaire"
  - Multisite : "travail en équipe multi-sites"
  - International : "adaptabilité interculturelle"

---

## 7. Checklist opérationnelle

### Checklist — Adapter un CV

- [ ] Lire l'offre en entier et extraire les 5-10 mots-clés prioritaires
- [ ] Identifier le titre exact du poste → l'utiliser dans le header
- [ ] Identifier la date de début → l'utiliser dans le header
- [ ] Vérifier si le rythme d'alternance doit apparaître dans le header
- [ ] Ajouter `(SQL, Python)` à OPALEAN si SQL/Python sont demandés
- [ ] Reformuler OPALEAN bullet 2 avec le vocabulaire métier de l'offre
- [ ] Reformuler OPALEAN bullet 4 avec le vocabulaire résultat/restitution de l'offre
- [ ] Vérifier DXC : LLM/IA générative mentionné si demandé ?
- [ ] Ajouter `(Python, SQL)` à DXC si pas déjà présent
- [ ] Reformuler FIFA bullet 1 avec vocabulaire de l'offre
- [ ] Vérifier CareerLens : NLP/recherche sémantique si NLP demandé ?
- [ ] Ajouter LangChain/LangGraph dans skills si IA générative demandée
- [ ] Reformuler Virtual TabaDul selon le contexte de l'offre
- [ ] Vérifier que le CV tient sur une page — ajuster marges/linespread si besoin
- [ ] Ajouter le portfolio si l'offre apprécie les portfolios/GitHub
- [ ] Nommer le fichier : `CV_Khalil_Berraho_[Entreprise].tex`
- [ ] **Règle absolue** : Ne rien inventer — reformuler uniquement

### Checklist — Rédiger une cover letter

- [ ] §1 : Positionnement sobre — 2 lignes, poste exact, entreprise exacte
- [ ] §2 : Pourquoi EUX — élément distinctif non-évident, zéro technique
- [ ] §3 : Pourquoi CE POSTE — 2-3 éléments nommément cités de l'offre
- [ ] §4 : Phrase signature + qualités correspondant à l'offre + "terrain fertile"
- [ ] Closing : disponibilité + invitation entretien
- [ ] Vérifier : pas de `---` dans le corps du texte
- [ ] Vérifier : pas de contenu technique dans la lettre
- [ ] Vérifier : l'entreprise est nommée au moins 2 fois
- [ ] Vérifier : le titre du poste est mentionné dans l'objet
- [ ] Langue : FR si offre FR, EN si offre internationale
- [ ] Nommer le fichier : `Lettre_Motivation_[Entreprise]_Khalil_Berraho.tex`

---

## 8. Version prête à réutiliser

### Prompt CV — Copier-coller dans une nouvelle conversation

```
Tu es un expert en optimisation de CV ATS. Tu vas adapter le CV LaTeX de Khalil Berraho à une offre d'emploi spécifique.

PROFIL DU CANDIDAT :
- Nom : Khalil Berraho
- Formation : Polytech Lille, Ingénieur Informatique, Statistiques et IA (double diplôme ENSA Kénitra)
- Recherche : Alternance Data Science / AI Engineering, septembre 2026
- Contact : +33 6 24 18 61 34 | berraho.khalil29@gmail.com | linkedin.com/in/khalil-berraho | github.com/berrahokhalil | khalil-berraho.netlify.app
- Expériences : OPALEAN (stage Data/RO, Avr-Aoû 2026, Lille), DXC Technology (stage Data/Informatique, Juil-Aoû 2024, Rabat)
- Projets : FIFA SoFIFA (ML), TSP (math appliquées), Computer Vision agricole (transfer learning), CareerLens (Java + ML + NLP)
- Certifications : Supervised ML Stanford/DeepLearning.AI (2025), LangChain Essentials (2026), LangGraph Essentials (2026), AI Fluency Anthropic (2026), Claude Code 101 Anthropic (en cours)
- Skills : Python, LangChain, LangGraph, PyTorch, Scikit-learn, NumPy, R, SQL, Java, Git, LaTeX

MÉTHODOLOGIE À APPLIQUER :
1. Analyser l'offre et extraire les 5-10 mots-clés prioritaires
2. Utiliser le titre EXACT du poste dans le header
3. Reformuler les bullet points existants avec les mots-clés de l'offre — SANS JAMAIS INVENTER de nouvelles expériences
4. Ajouter (Python, SQL) et autres outils mentionnés si pertinents
5. Adapter les skills si LangChain/LLM/IA générative sont demandés
6. S'assurer que le CV tient sur une page (marges : top=0.2in, bottom=0.18in, left/right=0.45in, linespread=0.93)
7. Nommer le fichier CV_Khalil_Berraho_[Entreprise].tex

RÈGLES ABSOLUES :
- Ne jamais inventer une expérience, un outil ou une mission non réalisée
- Reformuler uniquement ce qui a réellement été fait
- Maximum 1-2 mots/phrases ajoutés par bullet point
- Le CV de base reste intact — seule la formulation change

OFFRE D'EMPLOI :
[COLLER L'OFFRE ICI]

CODE LATEX DU CV DE BASE :
[COLLER LE CODE LATEX ICI]
```

---

### Prompt Cover Letter — Copier-coller dans une nouvelle conversation

```
Tu es un expert en rédaction de lettres de motivation. Tu vas rédiger une lettre de motivation en LaTeX pour Khalil Berraho.

PROFIL : Élève ingénieur en Informatique, Statistiques et IA à Polytech Lille, double diplôme international avec l'ENSA Kénitra (Maroc). Recherche alternance Data Science / AI Engineering, septembre 2026. Mobile Paris/Lille.

STRUCTURE OBLIGATOIRE (4 paragraphes) :

§1 — POSITIONNEMENT (2 lignes)
"Élève ingénieur en Informatique, Statistiques et Intelligence Artificielle à Polytech Lille, dans le cadre d'un double diplôme international, je vous adresse ma candidature pour [POSTE EXACT] au sein de [ENTREPRISE]."

§2 — POURQUOI EUX (3-4 lignes)
- Ce qui distingue cette entreprise (mission, valeurs, impact)
- Pourquoi ce contexte motive Khalil
- Lien géographique si pertinent
- ZÉRO contenu technique

§3 — POURQUOI CE POSTE (3-4 lignes)
- 2-3 éléments nommément cités de l'offre
- La dimension transverse/unique du rôle
- Pattern : "Ce n'est pas [banal] — c'est [valorisant]"

§4 — POURQUOI MOI (3-4 lignes)
- Phrase signature OBLIGATOIRE : "Je suis quelqu'un qui ne se contente pas de fonctionner sous pression : je performe."
- Qualités correspondant à l'offre
- "représente précisément le terrain fertile sur lequel je veux construire mon expertise"

CLOSING :
"Disponible à partir de septembre 2026, je serais honoré de pouvoir vous présenter ma candidature lors d'un entretien."

RÈGLES :
- Pas de `---` dans le corps du texte
- Pas de contenu technique dans la lettre (le CV fait ce travail)
- L'entreprise est nommée au moins 2 fois
- Français si offre FR, Anglais si offre internationale
- Fichier : Lettre_Motivation_[Entreprise]_Khalil_Berraho.tex

OFFRE D'EMPLOI :
[COLLER L'OFFRE ICI]
```

---

*Document généré à partir de la session de travail complète — Khalil Berraho, mai 2026.*
