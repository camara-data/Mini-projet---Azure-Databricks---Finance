# Mini-projet Databricks – Analyse des données bancaires

## 1. Présentation du projet

Ce mini-projet consiste à mieux organiser et exploiter les données fictives d'une banque (NeoBank) à l'aide de Databricks.

L'objectif est de transformer les données provenant de plusieurs sources en informations fiables et faciles à comprendre pour suivre l'activité bancaire.

## 2. Contexte

NeoBank reçoit des données provenant de plusieurs sources : les systèmes bancaires (SQL Server : clients, comptes, transactions, agences), les plateformes de paiement (fichiers) et les organismes d'évaluation du crédit (fichiers).

Ces informations sont stockées à différents endroits et dans plusieurs formats. Il devient donc difficile de les regrouper pour avoir une vision globale de l'activité.

Les équipes de la banque ont besoin d'informations fiables et rapides pour mieux suivre les clients, les risques et les performances des agences.

## 3. Problème rencontré

Les données sont dispersées dans plusieurs systèmes qui ne communiquent pas toujours entre eux.

Cela rend leur utilisation plus difficile et peut entraîner des erreurs ou des différences entre les informations.

De plus, les traitements manuels prennent du temps et compliquent le travail des équipes. Les utilisateurs ont également besoin de tableaux de bord simples pour consulter les résultats sans devoir manipuler directement les données.

## 4. Solution proposée

Pour répondre à ces besoins, nous avons mis en place une organisation des données avec Databricks.

Les données provenant de SQL Server et des fichiers blob sont regroupées, préparées et organisées en trois étapes : Bronze, Silver et Gold.

Cette organisation permet de mieux contrôler les données et de les rendre plus faciles à utiliser.

Des tableaux de bord interactifs permettent ensuite de suivre les principaux indicateurs. Une interface basée sur l'intelligence artificielle (GenAI) est également envisagée pour faciliter la recherche d'informations et les analyses.

## 5. Objectifs du projet

* Regrouper les données provenant de plusieurs sources.
* Nettoyer et vérifier les informations.
* Automatiser la préparation des données.
* Suivre les clients, les agences et les transactions.
* Faciliter l'accès aux informations.
* Créer des tableaux de bord pour aider à la prise de décision.

## 6. Fonctionnement du projet

Le projet suit trois étapes :

* **Bronze** : récupération et stockage des données d'origine.
* **Silver** : nettoyage et préparation des données.
* **Gold** : organisation des données pour les analyses et les tableaux de bord.

Les traitements sont organisés et exécutés à l'aide de pipelines Databricks (notebooks Python).

La couche Gold contient notamment les tables : Vue client 360, Performance des agences, Indicateurs journaliers de la banque, Résumé des risques clients et Résumé des transactions par canal.

## 7. Tableaux de bord

Le projet comprend quatre vues principales :

* **Aperçu exécutif** : nombre de clients, dépôts, transactions et clients à haut risque.
* **Aperçu des clients** : répartition des clients par segment et par niveau de risque.
* **Performance des agences** : comparaison des agences selon leurs dépôts, leurs clients et leurs transactions.
* **Analyse des transactions par canal et appareil** : suivi des paiements réussis et échoués selon les moyens de paiement et les appareils utilisés.

## 8. Technologies utilisées

* Microsoft Databricks
* Python / PySpark
* ADLS Gen2
* SQL Server / SQL
* Delta Lake
* Unity Catalog
* GitHub

## 9. Auteur

Mamadou Mouctar CAMARA
