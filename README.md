# 📦 FICHIERS PYTHON FINAUX - PROJET HEARTBEAT

## 📁 Liste des fichiers

### **1. receiver_db_postgres.py** ⭐ PRINCIPAL
**Rôle :** Récepteur MQTT + Stockage PostgreSQL

**Utilisation :**
```powershell
python receiver_db_postgres.py
```

**Ce qu'il fait :**
- ✅ Se connecte au broker MQTT
- ✅ S'abonne au topic "heartbeat"
- ✅ Reçoit les BPM de l'ESP32
- ✅ Sauvegarde dans PostgreSQL
- ✅ Affiche en temps réel : `💓 67 BPM → 💾 Sauvegardé`
- ✅ Statistiques au démarrage et à l'arrêt

**Configuration :** Utilise le fichier `.env`

---

### **2. view_db_postgres.py** ⭐ CONSULTATION
**Rôle :** Consulter et analyser les données stockées

**Utilisation :**
```powershell
python view_db_postgres.py
```

**Ce qu'il fait :**
- ✅ Menu interactif
- ✅ Statistiques complètes (moyenne, min, max)
- ✅ Derniers enregistrements
- ✅ Recherche par date
- ✅ **Export CSV** pour Excel
- ✅ Nettoyage des vieilles données

**Configuration :** Utilise le fichier `.env`

---

### **3. test_publish.py** 🧪 TEST
**Rôle :** Tester la connexion MQTT

**Utilisation :**
```powershell
python test_publish.py
```

**Ce qu'il fait :**
- Publie 10 messages test (70, 71, 72... 79)
- Permet de vérifier que Mosquitto fonctionne
- Utile pour déboguer sans l'ESP32

---

### **4. .env** 🔐 CONFIGURATION
**Rôle :** Fichier de configuration (NE VA PAS sur GitHub)

**Contenu à modifier :**
```env
DB_PASSWORD=heartbeat123          # ← Votre VRAI mot de passe
MQTT_BROKER=172.20.10.3           # ← Votre IP (ipconfig)
WIFI_PASSWORD=votre_mdp           # ← Votre WiFi
```

---

### **5. .env.example** 📝 TEMPLATE
**Rôle :** Template de configuration (VA sur GitHub)

**Usage :** Pour que d'autres puissent configurer le projet
```bash
cp .env.example .env
# Puis modifiez .env
```

---

### **6. requirements.txt** 📦 DÉPENDANCES
**Rôle :** Liste des bibliothèques Python nécessaires

**Installation :**
```powershell
pip install -r requirements.txt
```

**Contenu :**
- paho-mqtt (MQTT)
- psycopg2-binary (PostgreSQL)
- python-dotenv (variables d'environnement)

---

## 🚀 GUIDE D'UTILISATION RAPIDE

### **Étape 1 : Installation (une seule fois)**

```powershell
pip install -r requirements.txt
```

---

### **Étape 2 : Configuration**

**Modifiez `.env` avec vos vraies valeurs :**

```env
DB_PASSWORD=heartbeat123          # Votre mot de passe PostgreSQL
MQTT_BROKER=172.20.10.3           # Votre IP (ipconfig)
WIFI_PASSWORD=votre_mdp           # Votre mot de passe WiFi
```

---

### **Étape 3 : Test de connexion**

```powershell
python view_db_postgres.py
```

Si vous voyez "✓ Connexion à PostgreSQL réussie" → Tout est OK !

---

### **Étape 4 : Collecte de données**

**Prérequis :**
- ✅ PostgreSQL démarré
- ✅ Mosquitto lancé : `.\mosquitto.exe -c mosquitto.conf -v`
- ✅ ESP32 branché et connecté

**Lancez :**

```powershell
python receiver_db_postgres.py
```

**Résultat :**
```
[16:45:12] 💓  67 BPM → 💾 Sauvegardé (PostgreSQL)
[16:45:13] 💓  68 BPM → 💾 Sauvegardé (PostgreSQL)
```

**Laissez tourner 5-10 minutes, puis Ctrl+C**

---

### **Étape 5 : Consultation**

```powershell
python view_db_postgres.py
```

**Menu :**
1. Statistiques → Voir moyenne, min, max
2. Derniers enregistrements → Voir les 20 dernières mesures
3. Par date → Voir toutes les mesures d'un jour
4. Export CSV → Exporter pour Excel
5. Nettoyage → Supprimer les vieilles données

---

## 📊 Exemples de résultats

### **Collecte avec receiver_db_postgres.py :**

```
============================================================
  RÉCEPTEUR + STOCKAGE PostgreSQL - CAPTEUR CARDIAQUE
============================================================

Configuration chargée depuis .env :
  MQTT Broker: 172.20.10.3:1883
  PostgreSQL: heartbeat_user@localhost:5432/heartbeat_db

✓ Table 'heartbeat_records' trouvée

============================================================
📊 STATISTIQUES
============================================================
Total d'enregistrements : 0
============================================================

En attente des données...
------------------------------------------------------------
[16:45:12] 💓  67 BPM → 💾 Sauvegardé (PostgreSQL)
[16:45:13] 💓  68 BPM → 💾 Sauvegardé (PostgreSQL)
[16:45:14] 💓  69 BPM → 💾 Sauvegardé (PostgreSQL)
```

---

### **Consultation avec view_db_postgres.py :**

```
============================================================
📊 STATISTIQUES COMPLÈTES
============================================================

📈 Total d'enregistrements : 245

🌍 Statistiques globales :
   BPM moyen  : 68.5
   BPM minimum : 60
   BPM maximum : 78

📅 Aujourd'hui (2025-11-19) :
   Enregistrements : 245
   BPM moyen       : 68.5
   BPM minimum     : 60
   BPM maximum     : 78

📆 Statistiques par jour (7 derniers jours) :
Date         Enreg.   Moy.    Min    Max
--------------------------------------------------------------
2025-11-19   245      68.5    60     78
============================================================
```

---

## 🔧 Dépannage

### **Erreur : "ModuleNotFoundError: No module named 'dotenv'"**

```powershell
pip install python-dotenv
```

---

### **Erreur : "DB_PASSWORD non défini"**

Vous n'avez pas créé le fichier `.env` ou il est vide.

**Solution :**
```powershell
# Copiez le template
copy .env.example .env

# Modifiez .env avec vos valeurs
notepad .env
```

---

### **Erreur : "password authentication failed"**

Le mot de passe dans `.env` est incorrect.

**Solution :** Vérifiez `DB_PASSWORD` dans `.env`

---

### **Erreur : "table does not exist"**

La table n'est pas créée dans PostgreSQL.

**Solution :** Vous avez dit que c'était déjà fait dans pgAdmin ✅
Si ce n'est pas le cas, créez-la avec le SQL fourni précédemment.

---

## 📁 Structure du projet

```
heartbeat-iot-project/
│
├── .env                          ← Configuration locale (PRIVÉ)
├── .env.example                  ← Template (PUBLIC)
├── requirements.txt              ← Dépendances
│
└── server/
    ├── receiver_db_postgres.py   ← Collecte + Stockage
    ├── view_db_postgres.py       ← Consultation
    └── test_publish.py           ← Tests
```

---

## 🎯 Commandes essentielles

```powershell
# Installation (une fois)
pip install -r requirements.txt

# Configuration (une fois)
notepad .env

# Test
python view_db_postgres.py

# Collecte (laisser tourner)
python receiver_db_postgres.py

# Consultation (après collecte)
python view_db_postgres.py

# Test MQTT
python test_publish.py
```

---

## ✅ Checklist avant de commencer

- [ ] PostgreSQL installé et démarré
- [ ] pgAdmin configuré
- [ ] Table `heartbeat_records` créée ✅
- [ ] Python 3.8+ installé
- [ ] Dépendances installées (`pip install -r requirements.txt`)
- [ ] Fichier `.env` créé et configuré
- [ ] Mosquitto lancé
- [ ] ESP32 configuré et connecté

---

## 🎓 Pour le prof

**Ces 3 fichiers Python démontrent :**

1. **receiver_db_postgres.py** → Architecture IoT complète
   - Communication MQTT
   - Stockage base de données
   - Gestion des erreurs
   - Configuration sécurisée (.env)

2. **view_db_postgres.py** → Analyse de données
   - Requêtes SQL complexes
   - Agrégations statistiques
   - Export de données
   - Interface utilisateur

3. **test_publish.py** → Méthodologie de test
   - Tests unitaires
   - Débogage réseau
   - Validation du système

**Approche professionnelle complète !** 🎯

---


