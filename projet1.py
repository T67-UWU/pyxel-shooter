import pyxel
import random
pyxel.init(128, 128, title="Nuit du c0de", fps=30)
pyxel.load("image.pyxres")
# =====================================================
# == JEU PRINCIPAL
# =====================================================
class Jeu:
    def __init__(self, nom_joueur):
        
        
        # Temps
        self.start_time = pyxel.frame_count
        self.second = pyxel.frame_count
        self.time = pyxel.frame_count
        self.score_saved = False
        # Score et vitesse
        self.score = 0
        self.vitesse = 50
        self.vitesse_vaisseau = 1

        # Objets du jeu
        self.joueur = Joueur()
        self.tir = Tir()
        self.ennemis = Ennemi()
        self.coeurs = Coeur()
        self.munitions = Munition()
        self.boss = Boss()
        self.nom_joueur = nom_joueur
        # Effets
        self.explosions_liste = []

        pyxel.run(self.update, self.draw)
    

    # =====================================================
    # == RESET
    # =====================================================
    def reset(self):
        """Réinitialise toutes les variables du jeu."""
        Menu()

    # =====================================================
    # == TEMPS ET CHRONO
    # =====================================================
    def tir_chrono(self):
        if pyxel.frame_count - self.start_time >= 25 and self.tir.nb_tire < 15:
            self.tir.nb_tire += 2
            self.start_time = pyxel.frame_count

    def augmentation_vitesse(self):
        time2 = (pyxel.frame_count - self.time) // 30
        if self.vitesse > 5 and self.vitesse_vaisseau < 25 and time2 >= 5:
            self.vitesse -= 2
            self.vitesse_vaisseau += 0.5
            self.time = pyxel.frame_count

    def calculer_score(self):
        if pyxel.frame_count - self.second >= 30 and self.boss.boss_active == False:
            self.score += 15
            self.second = pyxel.frame_count

    # =====================================================
    # == EXPLOSIONS
    # =====================================================
    def explosions_creation(self, x, y):
        self.explosions_liste.append([x, y, 0])

    def explosions_animation(self):
        for explosion in self.explosions_liste[:]:
            explosion[2] += 1
            if explosion[2] >= 12:
                self.explosions_liste.remove(explosion)

    # =====================================================
    # == UPDATE
    # =====================================================
    def update(self):
        if self.joueur.vies > 0:
            # Déplacements et timers
            self.joueur.deplacement()
            self.augmentation_vitesse()
            self.calculer_score()
            self.tir_chrono()
            self.explosions_animation()

            # Cheat / reset clavier
            if pyxel.btnr(pyxel.KEY_Z):
                self.score += 1000
            if pyxel.btnr(pyxel.KEY_R):
                self.reset()

            # Ennemis normaux uniquement si boss inactif
            if not self.boss.boss_active:
                self.ennemis.ennemis_creation(self)
            self.ennemis.ennemis_deplacement(self)
            self.ennemis.ennemis_suppression(self)

            # Coeurs et munitions
            self.coeurs.coeur_creation(self)
            self.coeurs.coeur_deplacement(self)
            self.coeurs.coeur_suppression(self)
            self.munitions.mun_creation(self)
            self.munitions.mun_deplacement(self)
            self.munitions.num_suppression(self)

            # Tirs du joueur
            self.tir.tirs_creation(self.joueur.vaisseau_x, self.joueur.vaisseau_y)
            self.tir.tirs_deplacement()

            # Boss
            self.boss.boss_creation(self)
            self.boss.boss_comportement()
            self.boss.boss_deplacement()
            self.boss.boss_colision(self)

            # Déplacement des tirs du boss
            self.boss.tir_boss.tirs_deplacement()

            # Vérifier collision tirs du boss
            self.joueur.verifier_collision_tirs(self.boss.tir_boss.tirs_liste, self)

    # =====================================================
    # == DRAW
    # =====================================================
    def draw(self):
        pyxel.cls(0)
        
        if self.joueur.vies > 0:
            # HUD
            pyxel.text(5, 5, f"VIES: {self.joueur.vies}", 7)
            pyxel.text(40, 5, f"AMMO: {self.tir.nb_tire}", 7)
            pyxel.text(80, 5, f"SCORE: {self.score}", 7)

            # Calcul des coefficients d'animation
            coef_j = pyxel.frame_count // 6 % 4
            coef_e = pyxel.frame_count // 8 % 4


            # Joueur
            pyxel.blt(self.joueur.vaisseau_x, self.joueur.vaisseau_y, 0, 0, 16 + 8*coef_j, 8, 8)

            # Ennemis normaux
            for ennemi in self.ennemis.ennemis_liste:
                if 0 <= ennemi[0] <= 128 and 0 <= ennemi[1] <= 128:
                    pyxel.blt(ennemi[0], ennemi[1], 0, 8, 16 + 8*coef_e, 8, 8)

            # Boss
            for ennemi in self.boss.ennemis_boss:
                if 0 <= ennemi[0] <= 128 and 0 <= ennemi[1] <= 128:
                    # Partie animée
                    pyxel.blt(ennemi[0], ennemi[1]-16, 0, 32, 16, 8, 8)
                    # Partie statique
                    pyxel.blt(ennemi[0], ennemi[1]-8, 0, 32, 8, 8, 8)
                    pyxel.blt(ennemi[0], ennemi[1], 0, 40, 8, 8, 8) 
                    pyxel.blt(ennemi[0]-8, ennemi[1]-5, 0, 32, 0, 8, 8) 
                    pyxel.blt(ennemi[0]+8, ennemi[1]-5, 0, 40, 0, 8, 8)

            if self.boss.ennemis_boss:
                pyxel.text(50, 15, f"boss vie: {self.boss.boss_vie}", 7)

            # Coeurs et munitions
            for mun in self.munitions.num_liste:
                if 0 <= mun[0] <= 128 and 0 <= mun[1] <= 128:
                    pyxel.blt(mun[0], mun[1], 0, 24, 8, 8, 8)

            for coeur in self.coeurs.coeur_liste:
                if 0 <= coeur[0] <= 128 and 0 <= coeur[1] <= 128:
                    pyxel.blt(coeur[0], coeur[1], 0, 8, 8, 8, 6)

            # Tirs joueur
            for tir in self.tir.tirs_liste:
                if 0 <= tir[0] <= 128 and 0 <= tir[1] <= 128:
                    pyxel.blt(tir[0], tir[1], 0, 8, 0, 8, 8)

            # Tirs boss
            for tir in self.boss.tir_boss.tirs_liste:
                if 0 <= tir[0] <= 128 and 0 <= tir[1] <= 128:
                    pyxel.blt(int(tir[0]), int(tir[1]), 0, 57, 1, 8, 6)

            # Explosions
            for explosion in self.explosions_liste:
                if 0 <= explosion[0] <= 128 and 0 <= explosion[1] <= 128:
                    rayon = 2 * (explosion[2] // 4)
                    couleur = 8 + explosion[2] % 3
                    pyxel.circb(explosion[0] + 4, explosion[1] + 4, rayon, couleur)

        else:
            # GAME OVER
            pyxel.text(30, 40, "=== GAME OVER ===", pyxel.COLOR_RED)
            pyxel.text(40, 60, f"Joueur : {self.nom_joueur}", pyxel.COLOR_YELLOW)
            pyxel.text(40, 70, f"Score  : {self.score}", pyxel.COLOR_YELLOW)
            pyxel.text(5, 95, "Appuyez sur R pour recommencer", pyxel.COLOR_WHITE)
            if not self.score_saved:
                save_score(self.nom_joueur, self.score)
                self.score_saved = True
            if pyxel.btnr(pyxel.KEY_R):
                self.reset()


# =====================================================
# == JOUEUR
# =====================================================
class Joueur:
    def __init__(self):
        self.vaisseau_x = 60
        self.vaisseau_y = 60
        self.vies = 4

    def deplacement(self):
        if pyxel.btn(pyxel.KEY_RIGHT) and self.vaisseau_x < 120:
            self.vaisseau_x += 3
        if pyxel.btn(pyxel.KEY_LEFT) and self.vaisseau_x > 0:
            self.vaisseau_x -= 3
        if pyxel.btn(pyxel.KEY_DOWN) and self.vaisseau_y < 120:
            self.vaisseau_y += 3
        if pyxel.btn(pyxel.KEY_UP) and self.vaisseau_y > 0:
            self.vaisseau_y -= 3
        
        if pyxel.btnr(pyxel.KEY_A):
            self.vies += 10
        if pyxel.btnr(pyxel.KEY_T):
            self.vies -= 10
    def verifier_collision_tirs(self, tir_liste, jeu):
        for tir in tir_liste[:]:
            tx, ty = tir[0], tir[1]
            if (tx <= self.vaisseau_x + 8 and tx + 8 >= self.vaisseau_x and
                ty <= self.vaisseau_y + 8 and ty + 8 >= self.vaisseau_y):
                self.vies -= 1
                tir_liste.remove(tir)
                jeu.explosions_creation(tx, ty)


# =====================================================
# == TIR (JOUEUR)
# =====================================================
class Tir:
    def __init__(self):
        self.tirs_liste = []
        self.last_shot = pyxel.frame_count
        self.nb_tire = 10

    def tirs_creation(self, x, y):
        if pyxel.btn(pyxel.KEY_SPACE) and self.nb_tire > 0 and (pyxel.frame_count - self.last_shot) > 5:
            self.tirs_liste.append([x+1, y+2])
            self.nb_tire -= 1
            self.last_shot = pyxel.frame_count

    def tirs_deplacement(self):
        for tir in self.tirs_liste[:]:
            tir[1] -= 4
            if tir[1] < 0:
                self.tirs_liste.remove(tir)


# =====================================================
# == TIR DU BOSS
# =====================================================
class Tir_boss:
    def __init__(self):
        self.tirs_liste = []
        self.last_shot = pyxel.frame_count

    def tirs_creation(self, x, y, vx=0, vy=3):
        self.tirs_liste.append([(x)-8, (y)-8, (vx), (vy)])
        self.tirs_liste.append([(x)+4, (y)+4, (vx), (vy)])
        self.last_shot = pyxel.frame_count

    def tirs_deplacement(self):
        for tir in self.tirs_liste[:]:
            tir[0] += tir[2]
            tir[1] += tir[3]
            if tir[1] > 140 or tir[0] < -20 or tir[0] > 148:
                self.tirs_liste.remove(tir)


# =====================================================
# == ENNEMIS
# =====================================================
class Ennemi:
    def __init__(self):
        self.ennemis_liste = []

    def ennemis_creation(self, jeu):
        if pyxel.frame_count % jeu.vitesse == 0:
            self.ennemis_liste.append([random.randint(0, 120), 0])

    def ennemis_deplacement(self, jeu):
        for ennemi in self.ennemis_liste[:]:
            ennemi[1] += jeu.vitesse_vaisseau
            if ennemi[1] > 128:
                self.ennemis_liste.remove(ennemi)

    def ennemis_suppression(self, jeu):
        for ennemi in self.ennemis_liste[:]:
            for tir in jeu.tir.tirs_liste[:]:
                # Collision tir (8x7) avec ennemi (8x8)
                if (ennemi[0] <= tir[0] + 8 and ennemi[0] + 8 >= tir[0] and ennemi[1] <= tir[1] + 7 and ennemi[1] + 8 >= tir[1]):
                    self.ennemis_liste.remove(ennemi)
                    jeu.tir.tirs_liste.remove(tir)
                    jeu.score += 50
                    jeu.explosions_creation(ennemi[0], ennemi[1])
                    break

            # Collision joueur (8x8) avec ennemi (8x8)
            if (ennemi[0] <= jeu.joueur.vaisseau_x + 8 and ennemi[0] + 8 >= jeu.joueur.vaisseau_x and ennemi[1] <= jeu.joueur.vaisseau_y + 8 and ennemi[1] + 8 >= jeu.joueur.vaisseau_y):
                self.ennemis_liste.remove(ennemi)
                jeu.joueur.vies -= 1
                jeu.explosions_creation(ennemi[0], ennemi[1])
                break


# =====================================================
# == COEURS
# =====================================================
class Coeur:
    def __init__(self):
        self.coeur_liste = []

    def coeur_creation(self, jeu):
        if pyxel.frame_count % 100 == 0:
            self.coeur_liste.append([random.randint(0, 120), 0])

    def coeur_deplacement(self, jeu):
        for coeur in self.coeur_liste[:]:
            coeur[1] += 2
            if coeur[1] > 128:
                self.coeur_liste.remove(coeur)

    def coeur_suppression(self, jeu):
        for coeur in self.coeur_liste[:]:
            if (coeur[0] <= jeu.joueur.vaisseau_x+8 and coeur[0]+8 >= jeu.joueur.vaisseau_x and coeur[1] <= jeu.joueur.vaisseau_y+8 and coeur[1]+8 >= jeu.joueur.vaisseau_y):
                self.coeur_liste.remove(coeur)
                jeu.joueur.vies += 1

# =====================================================
# == MUNITIONS
# =====================================================
class Munition:
    def __init__(self):
        self.num_liste = []

    def mun_creation(self, jeu):
        if random.randint(1, 120) == 1:
            self.num_liste.append([random.randint(0, 120), 0])

    def mun_deplacement(self, jeu):
        for num in self.num_liste[:]:
            num[1] += 2
            if num[1] > 128:
                self.num_liste.remove(num)

    def num_suppression(self, jeu):
        for num in self.num_liste[:]:
            if (num[0] <= jeu.joueur.vaisseau_x+8 and num[0]+8 >= jeu.joueur.vaisseau_x and
                num[1] <= jeu.joueur.vaisseau_y+8 and num[1]+8 >= jeu.joueur.vaisseau_y):
                self.num_liste.remove(num)
                jeu.tir.nb_tire += 5

# =====================================================
# == BOSS
# =====================================================
class Boss(Ennemi):
    def __init__(self):
        super().__init__()
        self.boss_active = False 
        self.nb_pointrequis_boss1 = 1000
        self.boss_vie = 200
        self.ennemis_boss = [] 
        self.x = 1
        self.tir_boss = Tir_boss()
        self.facteur = 2
        self.w = True
        self.plonge_sens = 1
        self.plonge_actif = True

    def boss_creation(self, jeu):
        if jeu.score >= self.nb_pointrequis_boss1 and len(self.ennemis_boss) == 0:
            self.ennemis_boss.append([50, 20])
            self.boss_active = True 

    def boss_deplacement(self):
        self.boss_basic()

    def boss_comportement(self):
        if not self.ennemis_boss:
            return
        self.boss_etoile()
        self.boss_tire()
        self.boss_plonge()

    def boss_basic(self):
        for ennemi in self.ennemis_boss:
            ennemi[0] += 2 * self.x
            if ennemi[0] <= 8 or ennemi[0] >= 120:
                self.x = -self.x

    def boss_plonge(self):
        for ennemi in self.ennemis_boss:
            ennemi[1] += 2 * self.plonge_sens
            if ennemi[1] >= 80 and self.plonge_actif:
                self.plonge_sens = -1
                self.plonge_actif = False
            elif ennemi[1] <= 10:
                self.plonge_sens = 1
                self.plonge_actif = True

    def boss_tire(self):
        if (pyxel.frame_count - self.tir_boss.last_shot) > random.randint(15, 45):
            for ennemi in self.ennemis_boss:
                self.tir_boss.tirs_creation(ennemi[0] + 4, ennemi[1] + 8, vx=0, vy=3)

    def boss_etoile(self):
        if random.randint(0, 30) == 2 and self.w:
            self.w = False
            dirs = [(0, -3), (2, -2), (3, 0), (2, 2), (0, 3), (-2, 2), (-3, 0), (-2, -2)]
            for ennemi in self.ennemis_boss:
                cx, cy = ennemi[0] + 4, ennemi[1] + 4
                for vx, vy in dirs:
                    self.tir_boss.tirs_creation(cx, cy, vx=vx, vy=vy)
        self.w = True

    def boss_colision(self, jeu):
        for ennemi in self.ennemis_boss[:]:
            if self.boss_vie <= 0:
                self.ennemis_boss.remove(ennemi)
                self.boss_active = False  # ✅ boss mort → inactif
                self.boss_vie = 200 * self.facteur
                self.nb_pointrequis_boss1 = 1000 * self.facteur
                self.facteur += 0.5
                jeu.score += 500
                return
            if (ennemi[0] <= jeu.joueur.vaisseau_x+8 and ennemi[0]+8 >= jeu.joueur.vaisseau_x and
                ennemi[1] <= jeu.joueur.vaisseau_y+8 and ennemi[1]+8 >= jeu.joueur.vaisseau_y):
                jeu.joueur.vies -= 100
                jeu.explosions_creation(ennemi[0], ennemi[1])
                return
            for tir in jeu.tir.tirs_liste[:]:
                if (tir[0] >= ennemi[0]-8 and tir[0] <= ennemi[0]+16 and
                    tir[1] >= ennemi[1]-8 and tir[1] <= ennemi[1]+8):
                    self.boss_vie -= 20
                    jeu.tir.tirs_liste.remove(tir)
                    jeu.explosions_creation(ennemi[0], ennemi[1])
                    return




# =====================================================
# == lis et sauvegarde le score
# =====================================================

def save_score(name, score, filename="scores.txt"):
        with open(filename, "a", encoding="utf-8") as f:
            f.write(f"{name},{score}\n")



def load_scores(filename="scores.txt"):
    with open(filename, "r") as f:
        scores = [line.strip().split(",") for line in f.readlines()]
        scores = [(name, int(score)) for name, score in scores]
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:5]  # on garde les 5 meilleurs
    

# =====================================================
# == le menu
# =====================================================
class Menu:
    def __init__(self):
        self.player_name = ""  
        pyxel.run(self.update, self.draw)

    def update(self):
        # Lancer le jeu si espace et nom non vide
        if pyxel.btnp(pyxel.KEY_RETURN) and self.player_name != "":
            Jeu(self.player_name)  # ton jeu doit accepter le nom

        # Gestion clavier : lettres A-Z
        for key in range(pyxel.KEY_A, pyxel.KEY_Z + 1):
            if pyxel.btnp(key) and len(self.player_name) < 15:
                self.player_name += chr(key)

        # Espace
        if pyxel.btnp(pyxel.KEY_SPACE) and len(self.player_name) < 15:
            self.player_name += " "

        # Effacer avec backspace
        if pyxel.btn(pyxel.KEY_BACKSPACE):
            self.player_name = self.player_name[:-1]

    def draw(self):
        pyxel.cls(0)
        pyxel.text(20, 5, "Entrez votre nom :", 8)
        pyxel.text(20, 15, self.player_name + "_", 7)
        pyxel.text(20, 35, "Appuyez sur ENTREE\npour jouer", 8)

        pyxel.text(20, 65, "Les meilleurs scores :", 7)
        scores = load_scores()
        for i, (name, score) in enumerate(scores):
            pyxel.text(25, 80 + i * 10, f"{i+1}. {name} - {score}", 6)






Menu()