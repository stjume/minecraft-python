"""
Slightly modified copy of spiderman.py that supports multiplayer via threading
The port was done using AI.
This is basically three minigames in one, designed for our little demo-world
"""

import st_minecraft.de as st
import st_minecraft.de.utils as utils
from st_minecraft.de import MaterialSammlung
from st_minecraft.de import RichtungSammlung
from st_minecraft.de import boss_leiste as boss  # noqa: F401

st.verbinden()

# präfix für den namen der bossleiste, die unten für countdowns genutzt wird (pro spieler:in eine eigene)
COUNTDOWN_LEISTE = "countdown"


def spiele(spieler: st.Spieler, spieler_index: int) -> None:
    """Führt die Spiellogik für eine einzelne Spieler:in aus."""
    spieler_name = spieler.name
    leisten_name = f"{COUNTDOWN_LEISTE}_{spieler_name}"

    # BOSSLEISTE deaktiviert, zum aktivieren einkommentieren:
    # zur sicherheit einmal löschen, bevor wir die wiederverwenden.
    # boss.lösche_leiste(
    #     boss.BossLeiste(
    #         name=leisten_name,
    #         anzeige_text="",
    #         wert=0,
    #         farbe=boss.BossLeisteFarben.GELB,
    #         stil=boss.BossLeisteStil.DURCHGEZOGEN,
    #     )
    # )

    # spiel mit dem wir starten...
    spiel = 1

    gewonnen = False  # wird auf True gesetzt, wenn Sieg kriterium erfüllt
    while True:
        print(spieler_name)

        s = st.hole_spieler(name=spieler_name)

        if s.schaut_auf_block == MaterialSammlung.Redstone_Block:
            print(f"[{spieler_name}] REDSTONE")
            spiel = 1
            st.spieler_geschwindigkeit_setzen(s, RichtungSammlung.Hoch, 8)
            st.warte(0.1)

        if s.schaut_auf_block == MaterialSammlung.Diamantblock:
            print(f"[{spieler_name}] DIAMANT")
            st.spieler_geschwindigkeit_setzen(s, RichtungSammlung.Hoch, 6)
            # BOSSLEISTE deaktiviert, zum aktivieren einkommentieren und st.warte entfernen:
            # b = boss.erzeuge_leiste(leisten_name, "Vorwärts Boost in...")
            # b = boss.setze_farbe(b, boss.BossLeisteFarben.GELB)
            # utils.countdown_boss_leiste(1.2, b, löschen_am_ende=True)
            st.warte(1.2)
            st.spieler_geschwindigkeit_setzen(s, RichtungSammlung.Vorwärts, 4)
            st.warte(0.1)

        if s.schaut_auf_block == MaterialSammlung.Goldblock:
            print(f"[{spieler_name}] GOLD")
            st.spieler_geschwindigkeit_setzen(s, RichtungSammlung.Vorwärts, 5)
            st.warte(0.1)

        # SPIEL 2

        if s.schaut_auf_block == MaterialSammlung.Orange_Wolle:
            spiel = 2
            print(f"[{spieler_name}] ORANGE WOLLE")
            st.spieler_geschwindigkeit_setzen(s, RichtungSammlung.Hoch, 0.5)
            st.warte(0.1)

        # SPIEL 3

        if s.schaut_auf_block == MaterialSammlung.Hellblaue_Wolle:
            spiel = 3
            print(f"[{spieler_name}] HELLBLAU")
            # BOSSLEISTE deaktiviert, zum aktivieren einkommentieren und st.warte entfernen:
            # b = boss.erzeuge_leiste(leisten_name, "Vorwärts Boost in...")
            # b = boss.setze_farbe(b, boss.BossLeisteFarben.GELB)
            # utils.countdown_boss_leiste(0.6, b, löschen_am_ende=True)
            st.warte(0.6)
            st.spieler_geschwindigkeit_setzen(s, RichtungSammlung.Vorwärts, 3)

        # Spiel 4
        if st.hole_block(s.x, s.y - 1, s.z, s.dimension) == MaterialSammlung.Hellgrüne_Wolle:
            st.spieler_geschwindigkeit_setzen(s, RichtungSammlung.Hoch, 5)

        block = st.hole_block(s.x, s.y - 1, s.z)
        # schauen ob spieler:in auf zielhöhe ist
        if s.y > 80:
            # schauen ob spieler:in auf obsidian steht
            if block == MaterialSammlung.Obsidian:
                # wenn noch nicht gewonnen, text zeigen und gewonnen setzen
                if gewonnen == False:
                    st.zeige_titel("GEWONNEN!", spieler_index=spieler_index, anzeige_zeit=1, ausblende_zeit=0.5)
                    gewonnen = True

                # continue sorgt dafür, dass gewonnen = False hier drunter
                #  erst wieder auf false geht, wenn die sieg bedingungen nicht mehr gelten
                #  so wird der sieg text nur einmal angezeigt.
                continue

        gewonnen = False

        if block == MaterialSammlung.Grasblock:
            st.sende_befehl(f"kill {s.name}")
            while True:
                try:
                    s = st.hole_spieler(name=spieler_name)
                    b = utils.hole_block_unter_spieler(s)
                    if b == MaterialSammlung.Grasblock:
                        st.warte(0.1)
                        continue
                    break
                except Exception:
                    continue
            st.warte(1)
            if spiel == 2:
                st.spieler_position_setzen(s, 54, -60, -53, rotation=-180)
            if spiel == 3:
                st.spieler_position_setzen(s, 28, -60, -53, rotation=-180)
            if spiel == 4:
                st.spieler_position_setzen(s, -42, -60, -17, rotation=-90)
            st.zeige_titel(
                "Start!", spieler_index=spieler_index, einblende_zeit=0.1, anzeige_zeit=2, ausblende_zeit=0.5
            )
            print(f"[{spieler_name}] START")
        # st.warte(0.03)


# ein thread pro spieler:in, die beim start online ist.
utils.starte_für_alle_spieler(spiele, bei_thread_tod="thread_neustarten")
