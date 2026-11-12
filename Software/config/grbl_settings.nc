; Reglages Grbl valides le 2026-10-03, mis a jour le 2026-11-11 (drivers TMC2209 en 1/8)
; Restauration : python ..\tools\grbl_send.py -f grbl_settings.nc
;           ou : .\grbl.ps1 settings   (depuis Software\firmware)
$0=10        ; duree impulsion step (us)
$1=255       ; moteurs toujours alimentes (indispensable pour Z, sinon il descend)
$2=0
$3=2         ; inversion direction : Y seul (TMC2209 depuis le 2026-11-11 ; 5 = X et Z avec A4988/DRV8825)
$4=0
$5=0
$6=0
$10=19       ; 3 + etat des fins de course dans le rapport d'etat (Lim:ZYX)
$11=0.010
$12=0.002
$13=0
$22=1        ; homing : ON (valide le 2026-10-06), $H demande a chaque demarrage. Avant $20 : Grbl refuse $20=1 sans homing
$20=1        ; limites logicielles : ON (valide le 2026-10-06, necessite un homing)
$21=1        ; limites materielles : ON (capteurs H206 partages sur PB4)
$23=1        ; homing vers X- (gauche), Y+ (arriere), Z+ (haut) - capteurs H206 sur PB4 (pastille 5)
$24=50.000   ; vitesse d'approche lente (locate)
$25=500.000  ; vitesse de recherche (seek)
$26=25
$27=1.000
$100=800.000 ; TR8x2 (2 mm/tour), 200 pas x 1/8 = 1600 pas/tour (TMC2209 en 1/8, mesure le 2026-11-11)
$101=800.000
$102=800.000
$110=2500.000 ; ~33 kpas/s, limite fiable de Grbl sur ATmega328P
$111=2500.000
$112=1500.000
$120=400.000  ; a revalider avec les TMC2209 (stealthChop)
$121=300.000  ; Y porte tout le portique
$122=200.000  ; Z porte X + broche contre la gravite
$130=300.000  ; X : course physique ~305 mm (capteur gauche -> 25 mm restants apres 280 mm), 5 mm de marge
$131=300.000  ; Y : course physique ~306 mm (capteur arriere -> vis contre moteur), 6 mm de marge
$132=200.000  ; Z : course physique ~205 mm (capteur haut -> vis contre moteur), 5 mm de marge
G10 L2 P1 X0 Y0 Z0 ; remet le decalage G54 a zero
