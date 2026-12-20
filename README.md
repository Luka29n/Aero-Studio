# Aéro Studio · OpenFOAM 14

![Aéro Studio — Soufflerie numérique / Virtual wind tunnel](docs/studio.png)

**FR** · Importe une pièce STL et explore les efforts aérodynamiques selon son orientation. Les calculs et les fichiers restent sur ton ordinateur.

**EN** · Import an STL and explore aerodynamic forces at different angles. Files and simulations stay on your computer.

[**↓ ZIP**](https://github.com/Luka29n/Aero-Studio/archive/refs/heads/main.zip)  ·  [**Exemple / Example**](#demo)  ·  [**Docker**](https://www.docker.com/products/docker-desktop/)

[Français](#français) · [English](#english)

## Français

### Démarrer

[Télécharger le ZIP / Download ZIP](https://github.com/Luka29n/Aero-Studio/archive/refs/heads/main.zip)

**Une seule dépendance** — installe et démarre [Docker Desktop](https://www.docker.com/products/docker-desktop/) en mode conteneurs Linux ou utilise Docker Engine avec Compose v2 sous Linux. Extrais le ZIP.

- **Windows** — double-clique sur **Lancer.cmd**. Pour arrêter, utilise **Arreter.cmd**.
- **Linux / macOS** — dans le dossier extrait, lance `sh start.sh`. Sur processeur ARM, l’émulation amd64 peut ralentir les calculs.
- **Terminal** — `docker compose up -d --build --wait` puis ouvre [Aéro Studio](http://127.0.0.1:8766/). Arrêt avec `docker compose down`.

Le premier lancement nécessite Internet et plusieurs Go disponibles pour Ubuntu, OpenFOAM et les calculs. Attends que Docker termine. Les lancements suivants réutilisent les dépendances. Aucun compte GitHub ni installation manuelle de Python ou d’OpenFOAM nécessaires.

**Essai sans STL** — clique sur **Essayer avec un cube de 100 mm**, puis **Lancer le calcul**. Le navigateur génère le cube localement. Les 100 itérations servent à tester l’installation. Une alerte de convergence est possible.

### Première simulation

1. Choisis l’unité utilisée à l’export du STL. Glisse un fichier fermé sur la zone centrale ou clique sur **Importer STL**. Formats ASCII et binaire, 200 000 triangles et 50 Mo maximum. Vérifie les dimensions en mm. Glisser sur la pièce change la vue, la molette règle le zoom.
2. Commence en **Angle fixe** à 0°. Règle la vitesse en m/s, la masse volumique en kg/m³ et l’orientation. À zéro, le vent vient de −X et se déplace vers +X. L’azimut positif l’oriente vers +Y et l’élévation positive vers +Z.
3. Choisis le repère des forces. Dans le repère du vent, Cx représente la traînée, Cy la force latérale et Cz la portance. Les repères fixe et pièce donnent les composantes suivant leurs propres axes.
4. Vérifie les surfaces Sx, Sy et Sz en m². L’import estime les silhouettes à 0°. Après avoir changé l’orientation ou l’angle initial, recalcule les projections si nécessaire. Pour comparer plusieurs calculs, garde les mêmes références. Chaque coefficient vaut Fi / (0,5 × ρ × V² × Si).
5. Lance le calcul. Une fois terminé, sélectionne **Vitesse** pour voir la coupe centrale XZ dans le repère du vent. Les flèches de la vue 3D indiquent la direction d’entrée.
6. Pour obtenir des courbes, passe en **Balayage**. Par exemple, choisis le vent autour de Z, début 0°, fin 90°, pas 10°, avec les autres rotations à zéro. Tu obtiens dix angles, du vent venant de −X au vent venant de −Y. Pour tourner la pièce, choisis une rotation de la pièce à la place. Une rotation parallèle au vent ne modifie pas sa direction.
7. Lance la série. Dans **Résultats**, coche Cx, Cy ou Cz et exporte le tableau **CSV** pour Excel. Le curseur permet de parcourir les angles dans la soufflerie.

**Réinitialiser** vide la scène sans supprimer les séries. **Historique** recharge un calcul local. Une série en cours peut se rouvrir au démarrage. Les données restent dans le volume Docker simulations, hors de l’archive. Chaque angle utilise de l’espace disque.

<a id="demo"></a>

### Exemple sur le cube · Cube example

![Coupe centrale XZ du champ de vitesse autour du cube / XZ velocity slice around the cube](docs/velocity.png)

**FR** · À 0°, le vent arrive de la gauche à 25 m/s. Le carré blanc représente le cube de 100 mm. Le bleu foncé à droite montre le sillage où l’air ralentit.

**EN** · At 0°, air flows from left to right at 25 m/s. The white square is the 100 mm cube. The dark blue wake shows slower air downstream.

![Cx, Cy et Cz en fonction de la rotation autour de Z / Force coefficients versus wind angle](docs/sweep.png)

**FR** · Pour reproduire ces courbes, charge le cube et sélectionne **Balayage → Vent autour de Z**. Utilise 0° à 90° par pas de **15°**, 25 m/s, 1,2 kg/m³, repère vent et trois surfaces de 0,01 m². Les points sont issus de sept calculs OpenFOAM 14. Chaque graphique a sa propre échelle. Les variations de Cz restent faibles par rapport à celles de Cx.

**EN** · To reproduce the plots, load the cube and select **Sweep → Wind around Z**. Use 0° to 90° in **15°** steps, 25 m/s, 1.2 kg/m³, wind axes and 0.01 m² for each reference area. Each chart uses its own scale. Cz varies much less than Cx.

> **FR** · Illustrations issues des données de calcul, maillage niveau 3 et 100 itérations par angle. La convergence n’est pas établie. Ces exemples servent à découvrir le logiciel.
>
> **EN** · Visualizations of solver data at mesh level 3 and 100 iterations per angle. Convergence is unconfirmed. These examples demonstrate the software.

### Fiabilité et dépannage

- Si le calcul est bloqué, vérifie les unités, les surfaces positives, la fermeture du maillage STL et les paramètres de la plage (361 angles maximum).
- Ajuste la viscosité, la turbulence, le raffinement et les itérations selon ton cas. Le modèle RANS stationnaire sans couches prismatiques a des limites pour les écoulements instationnaires.
- Les forces sont moyennées sur les 40 dernières itérations. Vérifie le résidu maximal (< 0,001) et la dérive (< 2 % entre deux fenêtres de 20 itérations). Compare aussi avec un maillage plus fin avant de conclure.
- Si le service ne répond plus, relance Lancer.cmd puis actualise la page.

## English

### Start

Install and start [Docker Desktop](https://www.docker.com/products/docker-desktop/) in Linux container mode or Docker Engine with Compose v2 on Linux. Extract the ZIP linked above. No separate OpenFOAM or Python installation is needed.

- **Windows** — double-click **Lancer.cmd**. Stop with **Arreter.cmd**.
- **Linux / macOS** — run `sh start.sh` inside the extracted folder. ARM devices need amd64 emulation.
- **Terminal** — run `docker compose up -d --build --wait` and open [Aéro Studio](http://127.0.0.1:8766/). Stop with `docker compose down`.

The first build needs internet and several GB of disk space. Choose **EN**, then **Try a 100 mm cube** and **Run simulation**. The browser generates the sample locally. This 100-iteration check may show a convergence warning.

[View velocity and coefficient plots](#demo)

### Run a case

1. Select the STL export unit, then drop a closed ASCII or binary STL onto the viewer or use **Import STL**. Maximum 200,000 triangles and 50 MB. Check dimensions in mm. Drag to orbit and scroll to zoom.
2. Start at a fixed angle of 0°. Set speed in m/s, density in kg/m³ and part orientation. Wind travels from −X towards +X by default. Positive azimuth turns towards +Y and positive elevation towards +Z.
3. Choose wind axes for drag (Cx), side force (Cy) and lift (Cz), or use world or body axes. Check the estimated projected areas in m². Recalculate after changing the initial orientation if necessary. Keep reference areas fixed for comparisons. Ci = Fi / (0.5 × ρ × V² × Si).
4. Run the simulation. **Velocity** displays a central XZ slice in wind coordinates. The 3D arrows indicate inlet direction.
5. For a sweep, choose wind rotation about Z, start 0°, end 90° and step 10°. With other rotations at zero, this gives ten cases from wind coming from −X to wind coming from −Y. Select a part rotation instead to rotate the geometry. Maximum 361 angles.
6. Run the sweep. Use the slider to inspect each angle. In **Results**, select the coefficients to plot and export the **CSV** for Excel.

**Reset** clears the scene. **History** reopens saved runs. An active run can reopen automatically. Local case files are stored in the simulations Docker volume, outside the ZIP. Allow disk space for each angle.

### Checks

Check STL closure, units and positive areas if a run fails. Adjust viscosity, turbulence, mesh refinement and iterations for your case. Steady RANS without prism layers has limitations for unsteady flow. Forces use the last 40 iterations. Check maximum residual (< 0.001), drift (< 2% between two 20-iteration windows) and sensitivity to mesh refinement. Restart Lancer.cmd and refresh the page if disconnected.
