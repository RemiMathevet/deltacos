*[English](README.md) | **Français***

# Deltacos

**Nommer les lésions d'une lame à partir de quelques exemples annotés, sans entraîner de classifieur.**

Un encodeur change chaque tuile en un vecteur. La tuile est comparée à deux banques de tuiles annotées :

    delta(x, lésion) = moyenne des 10 plus hauts cosinus avec la banque de la lésion
                     − moyenne des 10 plus hauts cosinus avec la banque de tissu normal

Chaque lésion a son seuil : le 99e centile de son delta sur des tuiles sans lésion, prises sur des cas absents des
banques. Une tuile prend le nom de la lésion dont la marge (delta − seuil) est la plus grande, ou aucun nom si aucune
marge n'est positive. Une nouvelle lésion est une nouvelle banque. Rien n'est réentraîné, et les valeurs des autres
lésions ne changent pas.

**État : code de recherche exploratoire.** Non relu par des pairs, pas un dispositif médical, non validé pour le diagnostic.

Le mode d'emploi et les mesures sont dans le [README anglais](README.md). En bref, sur 151 cancers du sein publics, les
trois lésions testées se séparent bien du reste du tissu (aire sous la courbe de 0,97 à 0,99). Au seuil choisi, sur des
régions entières, on ne retrouve qu'un quart de la tumeur. Un petit classifieur réentraîné fait un peu mieux.

## Licence

Apache-2.0. Ce dépôt ne contient aucune image ni aucune donnée patient.
