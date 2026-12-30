# GestionCabinetMedical

Django 5.2, Python 3.12, Django REST Framework et SimpleJWT.

## Lancer le projet en un double-clic

Double-cliquer sur `lancer.bat` : il crée `env`, installe les paquets, crée la base et des données de test, puis ouvre le site. Pour mettre le nom de votre classe, lancer `env\Scripts\python configurer_classe.py` puis de nouveau `lancer.bat` : une nouvelle base à ce nom est créée.

Les comptes de test sont dans `AccountApp/management/commands/demo_data.py`.

## Lancer le projet à la main (PowerShell)

Ouvrir un terminal **dans ce dossier** (celui de `manage.py`).

Avant tout, dans `GestionCabinetMedical/settings.py`, remplacer `CLASSE = "MaClasse"` par le nom de votre classe : c'est le nom de la base de données et le texte du footer.

```
py -3.12 -m venv env
env\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Si PowerShell refuse `activate`, utiliser l'invite de commandes (cmd).

Si `py -3.12` ne trouve pas Python 3.12, remplacer la première ligne par `uv venv env --python 3.12 --seed`, qui le télécharge.

Les fichiers de migration sont déjà générés avec `python manage.py makemigrations AccountApp AppointmentApp`.

## Essayer

1. http://127.0.0.1:8000/admin/ : créer des spécialités puis des médecins (les spécialités d'un médecin s'affectent après sa création).
2. http://127.0.0.1:8000/register/ : créer un compte patient, puis se connecter.
3. Prendre, modifier et annuler un rendez-vous.
4. Dans Postman, importer `postman_collection.json` (déjà rempli avec le patient de test), puis lancer les requêtes dans l'ordre.

Lancer les tests automatiques : `python manage.py test`

## Où se trouve chaque question

| Question | Fichier |
|---|---|
| I, II.2 | `GestionCabinetMedical/settings.py` |
| II.1 | `AccountApp/models.py`, `AppointmentApp/models.py` |
| III.2, III.3 | `AccountApp/admin.py`, `AccountApp/forms.py` |
| III.4 | `AppointmentApp/admin.py` |
| 5, 6, 15 à 17 | `AccountApp/views.py`, `AccountApp/urls.py` |
| 7 à 11 | `AppointmentApp/views.py`, `AppointmentApp/forms.py` |
| 12 à 14 | `templates/base.html`, `header.html`, `footer.html` |
| 18 | `AccountApp/mixins.py` |
| 19 à 22, 28 | `GestionCabinetMedical/settings.py` et `urls.py` |
| 23, 24, 30 | `postman_collection.json` et les fichiers `tests.py` |
| 25 | `serializers.py` des deux applications |
| 26 | `api_views.py` des deux applications |
| 27 | `GestionCabinetMedical/urls.py` |
| 29 | `permissions.py` des deux applications |

## Noms utilisés

Les parties III à V de l'énoncé emploient d'anciens noms français. Le code suit partout le diagramme et la partie II :

| Énoncé, parties III à V | Code |
|---|---|
| Cabinet / RendezVous (applications) | AccountApp / AppointmentApp |
| Medecin, Specialite, RendezVous | Doctor, Specialty, Appointment |
| cin, matricule_ordre | national_id, license_number |
| telephone, date_naissance, specialites | phone, birth_date, specialties |
| date_rdv, duree_minutes, statut | appointment_date, duration_minutes, status |
| motif, ordonnance | reason, prescription |
| date_creation, date_maj | created_at, updated_at |

De même, l'énoncé dit plus loin que le CIN est la clé primaire, alors que la partie II demande de garder l'`id` hérité. Le code garde l'`id`, et le CIN est unique et en lecture seule après la création.
